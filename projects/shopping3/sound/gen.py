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

tm = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
html = (HERE / "film.html").read_text(encoding="utf-8")
i = html.index("const BEATS = "); j = html.index(";\nconst WORDS", i)
beats = json.loads(html[i + len("const BEATS = "):j])
i = html.index("const CHUNKS_ALL = "); j = html.index(";\n", i)
chunks = json.loads(html[i + len("const CHUNKS_ALL = "):j])

# how an element of this film sounds: the engine's own kinds, chosen by what the element is
KIND = {"prow": ("pop", 0.55), "cntw": ("ding", 0.55), "brand": ("sparkle", 0.60),
        "shelf": ("whoosh", 0.45), "used": ("pop", 0.55), "new": ("ding", 0.55),
        "tiers": ("slam", 0.80), "foot": ("tick", 0.30)}

scenes = []
for bi, b in enumerate(beats):
    els = []
    for m in re.finditer(r'<div class="el ([a-z0-9]+)" data-t="([0-9.]+)"', b.get("html", "")):
        role = re.sub(r"\d+$", "", m.group(1))
        k, g = KIND.get(role, ("pop", 0.5))
        els.append({"at": round(float(m.group(2)) - b["t0"], 3), "type": "html", "anim": "pop", "k": k, "g": g})
    caps = [[round(float(c["start"]) - b["t0"], 3), ""] for c in chunks
            if b["t0"] <= float(c["start"]) < b["t1"]]
    sc = {"comp": "scenes/beat_%d.html" % (bi + 1), "caption": caps}
    # the element list goes in as explicit sfx so the engine plays the exact voice each element earned
    sfx_list = [{"at": e["at"], "k": e["k"], "g": e["g"]} for e in els]
    # the object landing: the engine's contact triple, exactly as cue_plan places it when a scene has an
    # interaction - the impact, the state it changes, and the force passing on, 50 and 160 ms behind it
    if els:
        c0 = els[0]["at"]
        # the contact triple is one gesture: contact, the state it changes, the force passing on, 0 / 50 / 160 ms.
        # The layers are allowed inside the 6-frame floor because they are declared as one event (sfx gate).
        # the landing is voiced by the triple, not twice: the first element's own sound would stack on the impact
        sfx_list = [x for x in sfx_list if x["at"] != c0]
        sfx_list += [{"at": round(c0, 3), "k": "impact", "g": 0.85},
                     {"at": round(c0 + 0.05, 3), "k": "confirm", "g": 0.50},
                     {"at": round(c0 + 0.16, 3), "k": "card", "g": 0.45}]
    sc["sfx"] = sfx_list
    scenes.append(sc)

cfg = {"name": "shopping3", "music": None, "scenes": scenes,
       "sfx_gain": 0.55, "no_final_riser": False}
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
plan = sfxmod.cue_plan(cfg, HERE)
(build / "cue_plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
sfxmod.mix(cfg, build, tl, str(voice44))
print("cue plan: %d structural cues %s" % (len(plan), sorted({c["kind"] for c in plan})))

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
by_family = {}
for row in registry["files"]:
    by_family.setdefault(row["family"], row)
# The older example sounds (assets/sfx/<family>) are not in the library registry; their provenance is the INDEX.md
# table that ships beside them, so it is read rather than left blank.
index = (ROOT / "assets" / "sfx" / "INDEX.md").read_text(encoding="utf-8")
rows = []
for line in index.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 6 or cells[0] in ("Category", "") or cells[0].startswith("---"):
        continue
    rows.append((cells[0].strip("` "), cells[3], cells[5]))
for fam, pack, lic in rows:
    page = re.search(r"https?://\S+", pack)
    if page:
        by_family.setdefault(fam, {"source_page": page.group(0), "license": lic})
# a row that says "same <something> pack" points at the row that names that pack, so the source page comes from there
for fam, pack, lic in rows:
    if fam in by_family:
        continue
    words = [w for w in pack.replace("same", " ").replace("pack", " ").split() if len(w) > 3]
    for fam2, pack2, lic2 in rows:
        page2 = re.search(r"https?://\S+", pack2)
        if page2 and words and words[0].lower() in pack2.lower():
            by_family[fam] = {"source_page": page2.group(0), "license": lic2}
            break

events = json.loads((build / "sfx_events.json").read_text(encoding="utf-8"))
cues = []
for t, k, g, _p in events:
    fam = sfxmod.KIND_CAT.get(k, k)
    rec = by_family.get(fam, {})
    cues.append({"t": round(float(t), 3), "kind": k, "cat": fam, "gain": round(float(g), 2),
                 "event": EVENT.get(k, k),
                 "source": rec.get("source_page", ""),
                 "licence": rec.get("license", "")})
(HERE / "sound" / "cues.json").write_text(
    json.dumps({"film": "shopping3", "music": None, "source": "engine planner, voiced from assets/sfx/library",
                "cues": sorted(cues, key=lambda c: c["t"])}, ensure_ascii=False, indent=1), encoding="utf-8")
print("sound/cues.json: %d events, %d families" % (len(cues), len({c["cat"] for c in cues})))
