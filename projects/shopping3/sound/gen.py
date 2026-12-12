"""Sound for the shopping film, through the engine's own sound system: no music, no bed, no hand-rolled beeps.

The motion table chooses effects; the mixer places only those planned events. There is no music bed.
"""
import json
from collections import Counter
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from engine import sfx as sfxmod            # noqa: E402
from engine import motion_sound             # noqa: E402

tm = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
html = (HERE / "film.html").read_text(encoding="utf-8")
i = html.index("const BEATS = "); j = html.index(";\nconst WORDS", i)
beats = json.loads(html[i + len("const BEATS = "):j])
i = html.index("const CHUNKS_ALL = "); j = html.index(";\n", i)
chunks = json.loads(html[i + len("const CHUNKS_ALL = "):j])

# What each element of this film IS, in the table's terms: the motion type, nothing about the sound. The sound comes
# from sound/motion_sound.json through engine/motion_sound.py, so this file cannot pick a cue by hand any more.
# The reference gave no motion type a dominant family (docs/SFX_MATRIX.md), so the film names one per element. These
# are the film's choices from the measured families; the gates check each is a measured family and that its offset sits
# inside that family's measured window. Nothing here picks a sound file: the family still goes through the table.
FAMILY = {"prow": "tail", "brand": "tail", "shelf": "tail", "used": "tail", "new": "tail", "tiers": "impact",
          "cntw": "knock", "foot": "knock"}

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
# the engine trim is unity because the cues carry their own absolute level: a cue gain above 1 would
# break the mixer's declared 0..1 range and mean the plan was asking the bus to make up the difference
sfx_gain = 1.0
plan = motion_sound.plan(motions, film="shopping3", sfx_gain=sfx_gain)

cfg = {"name": "shopping3", "music": None, "scenes": [],
       "sfx_gain": sfx_gain, "motion_plan": plan, "absolute_levels": True}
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
def reset():
    sfxmod._CNT.clear(); sfxmod._PICKS.clear()


def mix_plan(cues, pins=None):
    """Mix one cue list through the engine, with the rotation reset so the picks are reproducible."""
    reset()
    sub = dict(plan); sub["sfx"] = cues
    c = dict(cfg); c["motion_plan"] = sub
    if pins:
        c["sfx_pin"] = pins
    sfxmod.mix(c, build, tl, str(voice44))
    return list(sfxmod._PICKS)


def whole_peak(path):
    """The peak of the whole stem file. The gate measures exactly this, so the generator must too: a window around the
    cue start and the file's own peak are different numbers whenever the sound runs past the window."""
    import math
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", "48000",
                        "-f", "f32le", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    return 20 * math.log10(max(float(np.abs(a).max()) if len(a) else 0.0, 1e-9))


# 1 the full mix, once: it tells us which library file and which seed each cue was actually voiced with, so a stem can
#   be the sound that was heard rather than the first sample of the same family
picks = mix_plan(plan["sfx"])
PIN = {}
for i, c in enumerate(plan["sfx"]):
    if i < len(picks):
        PIN[round(c["at"], 3)] = {"file": picks[i], "seed": i + 1}

# 2 each cue on its own, pinned, its own file peak read, its gain corrected by the difference
for c in plan["sfx"]:
    mix_plan([c], {round(c["at"], 3): PIN[round(c["at"], 3)]})
    c["g"] = round(c["g"] * 10 ** ((c["gain_db"] - whole_peak(build / "sfx.wav")) / 20.0), 6)

# 3 render each cue again with its corrected gain and keep that file as the cue's own stem
import shutil
stems = build / "stems"
stems.mkdir(exist_ok=True)
for f in stems.glob("*.wav"):
    f.unlink()
worst = 0.0
for i, c in enumerate(plan["sfx"]):
    mix_plan([c], {round(c["at"], 3): PIN[round(c["at"], 3)]})
    shutil.copyfile(build / "sfx.wav", stems / ("cue_%02d.wav" % i))
    worst = max(worst, abs(whole_peak(stems / ("cue_%02d.wav" % i)) - c["gain_db"]))
print("per-cue stems: %d cue(s), worst miss %.2f dB" % (len(plan["sfx"]), worst))

json.dump(plan, open(build / "motions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
(build / "cue_plan.json").write_text(json.dumps(plan["sfx"], ensure_ascii=False, indent=1), encoding="utf-8")
mix_plan(plan["sfx"], PIN)
print("motion plan: %d motions, %d cues, %d silent" % (len(plan["motions"]), len(plan["sfx"]), len(plan["silent"])))
expected = Counter((round(c["at"], 3), c["k"]) for c in plan["sfx"])
actual = Counter((round(c["at"], 3), c["kind"]) for c in json.loads((build / "mix-events.json").read_text()))
if actual != expected:
    sys.exit(f"FAIL motion mix: missing {dict(expected - actual)}; unexpected {dict(actual - expected)}")
print(f"PASS motion mix: {sum(actual.values())} actual events match the plan by time and kind")

# The mix that ships, declared where the lint reads it. build/sfx_events.json is what the mixer actually placed, so
# sound/cues.json is a record of the film's own mix and not a second plan: one row per event, with the family the
# library voiced it from, the event that earned it, and that family's source and licence taken from the library's own
# registry. This is the file docs/SOUND.md and the variety rule call "the mix that ships".
EVENT = {
    "pop": "an element arrives on the word that names it",
    "ding": "a state that lands: it is on",
    "sparkle": "the brand reveal",
    "whoosh": "a beat starts",
    "slide": "a beat starts",
    "slam": "an element lands hard",
    "tick": "a caption line changes",
    "impact": "an object lands: the contact",
    "confirm": "the state the contact changes",
    "card": "the force passing on after the contact",
    "riser": "the film ends",
}
registry = json.loads((ROOT / "assets" / "sfx" / "library" / "registry.json").read_text(encoding="utf-8"))
by_file = {row["file"]: row for row in registry["files"]}
by_family = {}
# The older example sounds (assets/sfx/<family>) are not in the library registry; their provenance is the INDEX.md
# table that ships beside them, so it is read rather than left blank.
index = (ROOT / "assets" / "sfx" / "INDEX.md").read_text(encoding="utf-8")
packs_by_author = {}
for line in index.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 6:
        continue
    family, pack, author, licence = cells[0].strip("` "), cells[3], cells[4], cells[5]
    page = re.search(r"https?://\S+", pack)
    if page:
        by_family[family] = {"source_page": page.group(0), "license": licence}
        packs_by_author[author] = page.group(0)
    elif pack == "same pack" and author in packs_by_author:
        by_family[family] = {"source_page": packs_by_author[author], "license": licence}

events = json.loads((build / "sfx_events.json").read_text(encoding="utf-8"))
cues = []
for t, k, g, meta in events:
    fam = sfxmod.KIND_CAT.get(k, k)
    rec = by_file.get(meta["sample"]) or by_family.get(fam)
    if not rec or not rec.get("source_page") or not rec.get("license"):
        sys.exit(f'FAIL source: no provenance for {meta["sample"]}')
    cues.append({"t": round(float(t), 3), "kind": k, "cat": fam, "gain": round(float(g), 2),
                 "id": meta["sample"], "family": meta["family"],
                 "event": plan["motions"][meta["motion"]]["label"] or EVENT.get(k, k),
                 "motion": meta["motion"],
                 "source": rec.get("source_page", ""),
                 "licence": rec.get("license", "")})
(HERE / "sound" / "cues.json").write_text(
    json.dumps({"film": "shopping3", "music": None, "scoring": "motion_table", "source": "engine planner, voiced from assets/sfx/library",
                "cues": sorted(cues, key=lambda c: c["t"])}, ensure_ascii=False, indent=1), encoding="utf-8")
print("sound/cues.json: %d events, %d families" % (len(cues), len({c["family"] for c in cues})))
