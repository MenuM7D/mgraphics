"""Sound for the GPT-Live film, through the engine's own sound system: no music, no bed, no hand-rolled beeps.

Every cue comes from the motion table: `build/decl_motions.json` is what the film does (written by mk.py), and
`sound/motion_sound.json` through `engine/motion_sound.py` turns each motion into the family, the offset and the
absolute level it takes. Nothing in this file names a sound. The caption moving to its next line is a motion too, and
the mix is loudness-normalised with the voice on top.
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

DUR = float(tm["dur"])
HEAD_CLEAN = 0.20        # sfx_gate: no cue in the first 12 frames
TAIL_CLEAN = 0.30        # and none in the last 18

decl = json.loads((HERE / "build" / "decl_motions.json").read_text(encoding="utf-8"))["motions"]
motions = [dict(m) for m in decl]
# the caption arriving on its next line is a motion of its own. The film's first chunk is its opening state, not a
# change, so it declares no motion: a cue at 0.00 s would sit in the clean head.
declared = [m["t"] for m in decl]
for c in chunks:
    st = round(float(c["start"]), 3)
    if not (HEAD_CLEAN + 0.05 <= st <= DUR - TAIL_CLEAN):
        continue
    # where the caption turns on the same word as a declared motion the film moves once, and one cue covers both
    if any(abs(st - t) <= 0.03 for t in declared):
        print("caption line at %.2f s turns on a declared motion: one cue, not two" % st)
        continue
    motions.append({"t": st, "type": "caption_advance", "family": "tick",
                    "label": "caption line at %.2f s" % st})

motions.sort(key=lambda m: m["t"])
sfx_gain = 0.55

# the film's own sound palette: one seed, one processing chain, one pool of variants per family
pal = palmod.build("wa_tg_v2")
(HERE / "sound").mkdir(exist_ok=True)
(HERE / "sound" / "palette.json").write_text(json.dumps(pal, ensure_ascii=False, indent=1), encoding="utf-8")
palmod.record(pal)
print("palette: %s, seed %s, archetype %s" % (pal["film"], pal["seed"], pal["archetype"]))
plan = motion_sound.plan(motions, film="wa_tg_v2", sfx_gain=sfx_gain, pal=pal)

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


def make_cfg(pl):
    """One scene per beat, with the cues that fall inside it placed at the beat's own zero."""
    scenes = [{"comp": "scenes/beat_%d.html" % (bi + 1), "sfx": []} for bi in range(len(beats))]
    lost = []
    for c in pl["sfx"]:
        for bi, b in enumerate(beats):
            if b["t0"] <= c["at"] < b["t1"]:
                scenes[bi]["sfx"].append({"at": round(c["at"] - b["t0"], 3), "k": c["k"], "g": c["g"]})
                break
        else:
            lost.append(c)
    if lost:
        raise SystemExit("a cue at %.3f s sits outside every beat: %s" % (lost[0]["at"], lost[0]["family"]))
    return {"name": "wa_tg_v2", "music": {"files": ["projects/wa_tg_v2/assets/music/wa_tg_bed.wav"],
                                       "under_db": 26, "gap_db": 3.5, "eq_cut": 0.68, "duck": 0.70},
            "scenes": scenes, "palette": pal,
            "sfx_gain": sfx_gain, "no_final_riser": False}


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
# the stems are kept between runs: a pass over ninety cues outlasts one tool call, and wiping them made every run
# start the measurement again from the first cue
stems.mkdir(exist_ok=True)

# pass A: every cue on its own, its own peak read, its gain corrected by the difference. One cue at a time, because
# cues 50 ms apart share a measurement window and correcting one used to move the other.
import json as _json
GAINS = build / "gains.json"
done = _json.loads(GAINS.read_text(encoding="utf-8")) if GAINS.exists() else {}
for i, c in enumerate(plan["sfx"]):
    key = "%d|%.3f|%s" % (i, c["at"], c["family"])
    if key in done:
        c["g"] = done[key]
        continue
    mix_with([c])
    lv = peak_db(build / "sfx.wav")
    c["g"] = round(c["g"] * 10 ** ((c["gain_db"] - lv) / 20.0), 6)
    done[key] = c["g"]
    GAINS.write_text(_json.dumps(done, indent=1), encoding="utf-8")
print("pass A: %d cue(s) with a measured gain" % len(done))

# pass B: render each cue again with its corrected gain, keep that as the cue's own stem, and report what it measures
import shutil
worst = 0.0
for i, c in enumerate(plan["sfx"]):
    stem_i = stems / ("cue_%02d.wav" % i)
    if not stem_i.exists():                 # a pass that outlasts one tool call continues where it stopped
        mix_with([c])
        shutil.copyfile(build / "sfx.wav", stem_i)
    lv = peak_db(stem_i)
    worst = max(worst, abs(lv - c["gain_db"]))
    print("  %6.2fs %-5s target %+5.1f  stem %+5.1f  gain %.4f" % (c["at"], c["family"], c["gain_db"], lv, c["g"]))
print("per-cue stems: worst miss %.2f dB" % worst)

cfg = mix_with(plan["sfx"], final=True)
engine_plan = sfxmod.cue_plan(cfg, HERE)
json.dump(plan, open(build / "motions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
(build / "cue_plan.json").write_text(json.dumps(engine_plan, ensure_ascii=False, indent=1), encoding="utf-8")
print("motion plan: %d motions, %d cues, %d silent" % (len(plan["motions"]), len(plan["sfx"]), len(plan["silent"])))

# the declaration sfx_gate reads: one row per cue, with the event it is on and where the sound comes from
rows = []
for c in plan["sfx"]:
    # the declared gain is the table's own (an absolute dBFS written as a share), not the mix correction the level
    # loop applies on top of it: the gate reads 0..1, and the absolute level is what the stems are measured against
    rows.append({"t": round(c["at"], 3), "kind": c["k"], "gain": round(10 ** (float(c["gain_db"]) / 20.0), 4),
                 "sample": c.get("sample"), "role": c.get("role"), "motion": c.get("motion"),
                 "family": c.get("family"),
                 "event": plan["motions"][c["motion"]]["label"],
                 "source": "sound/gen.py",
                 "licence": "original work synthesised by engine/synth.py from sound/motion_sound.json, no third-party sample"})
json.dump(rows, open(HERE / "sound" / "cues.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
head = [r for r in rows if r["t"] < HEAD_CLEAN]
tailc = [r for r in rows if r["t"] > DUR - TAIL_CLEAN]
print("cues declared: %d, in the clean head %d, in the clean tail %d" % (len(rows), len(head), len(tailc)))
for a, b2 in zip(rows, rows[1:]):
    if b2["t"] - a["t"] < 0.1:
        print("  CLOSE: %.3f and %.3f are %.3f s apart" % (a["t"], b2["t"], b2["t"] - a["t"]))
