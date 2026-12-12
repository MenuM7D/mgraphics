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
# library voiced it from. This is the file docs/SOUND.md and the variety rule call "the mix that ships".
events = json.loads((build / "sfx_events.json").read_text(encoding="utf-8"))
cues = [{"t": round(float(t), 3), "kind": k, "cat": sfxmod.KIND_CAT.get(k, k), "gain": round(float(g), 2)}
        for t, k, g, _p in events]
(HERE / "sound" / "cues.json").write_text(
    json.dumps({"film": "shopping3", "music": None, "source": "engine planner, voiced from assets/sfx/library",
                "cues": sorted(cues, key=lambda c: c["t"])}, ensure_ascii=False, indent=1), encoding="utf-8")
print("sound/cues.json: %d events, %d families" % (len(cues), len({c["cat"] for c in cues})))
