"""Sound for the shopping film, through the engine's own sound system: no music, no bed, no hand-rolled beeps.

The engine's planner (`engine/sfx.py` + `engine/synth.py`) is the curated one: it places a slide as a beat starts, a
contact triple (impact, confirm, the force passing on) when an object lands, a tick when a caption line changes, and a
riser at the end; every sound is synthesised from the engine's ten voiced kinds with its own parameters, and the mix is
loudness-normalised. This film turns the music off by config, as the owner asked: the voice and the effects only.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from engine import sfx as sfxmod            # noqa: E402
from engine import motion_sound             # noqa: E402
from engine import palette as palmod        # noqa: E402

tm = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
html = (HERE / "film.html").read_text(encoding="utf-8")
i = html.index("const BEATS = "); j = html.index(";\nconst WORDS", i)
beats = json.loads(html[i + len("const BEATS = "):j])
i = html.index("const CHUNKS_ALL = "); j = html.index(";\n", i)
chunks = json.loads(html[i + len("const CHUNKS_ALL = "):j])

# What each element of this film IS, in the table's terms: the motion type, nothing about the sound. The sound comes
# from sound/motion_sound.json through engine/motion_sound.py, so this file cannot pick a cue by hand any more.
# The reference gave no motion type a dominant family, so the film names one per type here. These are the film's
# choices from the measured families; the gate checks each is a measured family and that its offset is in that
# family's window. Nothing here picks a sound file: the family still goes through the table.
FAMILY = {"appears": "tail", "prow": "swish", "brand": "whoosh", "shelf": "tail", "used": "tail", "new": "knock",
          "tiers": "impact", "cntw": "knock", "foot": "tick", "caption_advance": "tick"}

motions = []
for bi, b in enumerate(beats):
    for m in re.finditer(r'<div class="el ([a-z0-9]+)" data-t="([0-9.]+)"', b.get("html", "")):
        role = re.sub(r"\d+$", "", m.group(1))
        motions.append({"t": round(float(m.group(2)), 3), "type": "appears",
                        "family": FAMILY.get(role, "tail"), "label": "beat %d %s" % (bi + 1, role)})
    # the caption moving to its next line is its own motion, and it is scored like one
    for c in chunks:
        st = float(c["start"])
        if b["t0"] <= st < b["t1"]:
            motions.append({"t": round(st, 3), "type": "caption_advance", "family": "tick",
                            "label": "beat %d caption" % (bi + 1)})
    # the object's push inside its own beat: declared silent on purpose, so the report can count it
    motions.append({"t": round(b["t0"], 3), "type": "camera_push", "label": "beat %d push" % (bi + 1)})

motions.sort(key=lambda m: m["t"])
sfx_gain = 0.55

# the film's own sound palette: one seed, one processing chain, one pool of variants per family
pal = palmod.build("shopping3")
(HERE / "sound").mkdir(exist_ok=True)
(HERE / "sound" / "palette.json").write_text(json.dumps(pal, ensure_ascii=False, indent=1), encoding="utf-8")
palmod.record(pal)
print("palette: %s, seed %s, archetype %s" % (pal["film"], pal["seed"], pal["archetype"]))
plan = motion_sound.plan(motions, film="shopping3", sfx_gain=sfx_gain, pal=pal)

# a cue cannot sit inside the clean head: the head is clean so the voice starts on silence, and the table's first
# motions land at 0.000 s. Those motions are declared silent by rule instead of being voiced late.
HEAD_CLEAN = 0.2
if any(c["at"] < HEAD_CLEAN for c in plan["sfx"]):
    kept = [c for c in plan["sfx"] if c["at"] >= HEAD_CLEAN]
    dropped = {c["motion"] for c in plan["sfx"] if c["at"] < HEAD_CLEAN}
    for m in plan["motions"]:
        if m["i"] in dropped and not any(c["motion"] == m["i"] for c in kept):
            m["silent"] = True
            m["label"] = (m.get("label") or "") + " - inside the clean head, silent by rule"
    plan["sfx"] = kept
    plan["silent"] = [m for m in plan["motions"] if m.get("silent")]
    print("clean head: %d cue(s) dropped, %d motion(s) declared silent" % (len(dropped), len(plan["silent"])))

# the declared plan, committed: the same file the gates read when a build artifact is not in the repo. The family is
# on every row, so a film can be checked against the table without rebuilding its mix.

scenes = []
def make_cfg(pl):
    scenes = []
    for bi, b in enumerate(beats):
        caps = [[round(float(c["start"]) - b["t0"], 3), ""] for c in chunks
                if b["t0"] <= float(c["start"]) < b["t1"]]
        # no caption list and no anim: the engine would add its own cues from them, and then the film would
        # make sounds that are not on a declared motion (33 events for a plan of 27, which is the +6 dB the
        # level loop kept chasing)
        scenes.append({"comp": "scenes/beat_%d.html" % (bi + 1), "sfx": []})
    for c in pl["sfx"]:
        for bi, b in enumerate(beats):
            if b["t0"] <= c["at"] < b["t1"]:
                scenes[bi]["sfx"].append({"at": round(c["at"] - b["t0"], 3), "k": c["k"], "g": c["g"]})
                break
    return {"name": "shopping3", "music": None, "scenes": scenes, "palette": pal,
            "sfx_gain": sfx_gain, "no_final_riser": False}


def stem_levels(path, pl):
    """The peak of each cue on the film's own effects stem, which is what the table's dBFS means."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    out = []
    for c in pl["sfx"]:
        i0 = max(0, int((c["at"] - 0.06) * 48000)); i1 = min(len(a), int((c["at"] + 0.06) * 48000))
        peak = float(np.abs(a[i0:i1]).max()) if i1 > i0 else 0.0
        out.append(20 * __import__("math").log10(max(peak, 1e-9)))
    return out


tl = {"starts": [round(b["t0"], 3) for b in beats],
      "durs": [round(b["t1"] - b["t0"], 3) for b in beats],
      "lead": [0.0] * len(beats), "total": round(tm["dur"], 3)}

build = HERE / "build"
build.mkdir(exist_ok=True)
for n in range(len(beats)):
    (build / ("beat_%d.html" % (n + 1))).write_text(beats[n]["html"], encoding="utf-8")

voice44 = build / "voice44.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(HERE / "voice.wav"), "-ar", "44100", "-ac", "1", str(voice44)],
               check=True)

# The level is a property of the delivered stem, not of the gain we typed. Each cue is mixed on its own first, its own
# peak read off that stem, and its gain corrected by the difference - one cue at a time, because cues 50 ms apart share a
# measurement window and correcting one used to move the other. With the mix no longer rescaled the correction is
# linear, so one isolated pass settles it; the full mix is then verified and corrected again if anything is left.
def peak_db(path, at=None):
    import numpy as np, math
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    # a single cue is rendered alone, so the peak of that render IS the cue's peak: a whoosh peaks in the middle of
    # its swoosh and a riser at its end, and a window at the cue's start would measure the wrong moment
    if at is None:
        i0, i1 = 0, len(a)
    else:
        i0 = max(0, int((at - 0.06) * 48000)); i1 = min(len(a), int((at + 0.06) * 48000))
    pk = float(np.abs(a[i0:i1]).max()) if i1 > i0 else 0.0
    return 20 * math.log10(max(pk, 1e-9))


def mix_with(cues, final=False):
    # the engine reads build/cues.json first if it exists, and that file was derived from the scene tweens - i.e. from
    # a plan that is not ours. The motion plan is written there in the engine's own format, so what is mixed is exactly
    # what the gates read, gains included.
    (build / "cues.json").write_text(json.dumps({"cues": [{"t": c["at"], "kind": c["k"], "gain": c["g"],
                                                           "p": c.get("p") or {}, "seed": c.get("seed"),
                                                           "sample": c.get("sample"), "family": c.get("family"), "motion": c.get("motion")} for c in cues]}, indent=1),
                                     encoding="utf-8")
    sfxmod._CNT.clear(); sfxmod._PICKS.clear()
    cfg = make_cfg({"sfx": cues})
    cfg["absolute_levels"] = True
    cfg["skip_master"] = not final
    sfxmod.mix(cfg, build, tl, str(voice44))
    return cfg


stems = build / "stems"
if stems.exists():
    for f in stems.glob("*.wav"):
        f.unlink()
stems.mkdir(exist_ok=True)

# pass A: every cue on its own, its own peak read, its gain corrected by the difference. One cue at a time, because
# cues 50 ms apart share a measurement window and correcting one used to move the other.
for i, c in enumerate(plan["sfx"]):
    mix_with([c])
    lv = peak_db(build / "sfx.wav")
    c["g"] = round(c["g"] * 10 ** ((c["gain_db"] - lv) / 20.0), 6)

# pass B: render each cue again with its corrected gain, keep that as the cue's own stem, and report what it measures
import shutil
worst = 0.0
for i, c in enumerate(plan["sfx"]):
    mix_with([c])
    shutil.copyfile(build / "sfx.wav", stems / ("cue_%02d.wav" % i))
    lv = peak_db(stems / ("cue_%02d.wav" % i))
    worst = max(worst, abs(lv - c["gain_db"]))
    print("  %6.2fs %-5s target %+5.1f  stem %+5.1f  gain %.4f" % (c["at"], c["family"], c["gain_db"], lv, c["g"]))
print("per-cue stems: worst miss %.2f dB" % worst)

cfg = mix_with(plan["sfx"], final=True)
engine_plan = sfxmod.cue_plan(cfg, HERE)
json.dump(plan, open(build / "motions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
(build / "cue_plan.json").write_text(json.dumps(engine_plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("motion plan: %d motions, %d cues, %d silent" % (len(plan["motions"]), len(plan["sfx"]), len(plan["silent"])))

rows = [{"t": round(c["at"], 3), "kind": c["k"], "gain": round(10 ** (float(c["gain_db"]) / 20.0), 4),
         "sample": c.get("sample"), "role": c.get("role"), "motion": c.get("motion"),
         "family": c.get("family"), "event": plan["motions"][c["motion"]]["label"],
         "source": "sound/gen.py",
         "licence": "original work synthesised by engine/synth.py from sound/motion_sound.json, no third-party sample"}
        for c in plan["sfx"]]
json.dump(rows, open(HERE / "sound" / "cues.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
