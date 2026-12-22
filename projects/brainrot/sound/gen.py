#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""brainrot's declared mix: the cue table the film that shipped was mixed from.

The mix itself is projects/brainrot/mix.py, which runs the engine's own mixer over the cue plan the engine
planned (engine/motion_sound.py writing build/motions.json). This file does not voice anything: it reads that
plan back out of the build and writes the declaration the repo measures, so the film's sound is legible on a
checkout where build/ does not exist.

    python3 projects/brainrot/sound/gen.py      -> sound/cues.json

It is declared in sources.json as needing build/motions.json, so a checkout without the build says
"skipped: missing source" rather than inventing a table.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
ROOT = PROJECT.parents[1]
sys.path.insert(0, str(ROOT))

from engine import sfx  # noqa: E402  the same table and the same engine the mix went through

PLAN = PROJECT / "build" / "motions.json"

plan = json.load(open(PLAN, encoding="utf-8"))
table = json.load(open(ROOT / "sound" / "motion_sound.json", encoding="utf-8"))
families = set(table["families"])

motions = plan["motions"]
rows = []
for c in plan["sfx"]:
    if c.get("family") not in families:
        raise SystemExit("cue at %.3fs names family %r, which sound/motion_sound.json does not hold"
                         % (c["at"], c.get("family")))
    rows.append({
        "t": round(float(c["at"]), 3),
        "kind": c["k"],
        "gain": round(10 ** (float(c["gain_db"]) / 20.0), 4),
        "sample": c.get("sample"),
        "role": c.get("role"),
        "motion": c.get("motion"),
        "family": c.get("family"),
        "event": motions[c["motion"]].get("label") if c.get("motion") is not None else None,
        "source": "sound/gen.py",   # the file that declares this table, as every other project names it
        "licence": "original work synthesised by engine/synth.py from sound/motion_sound.json, no third-party sample",
    })

json.dump(rows, open(HERE / "cues.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("sound/cues.json: %d cues over %d motions, families %s"
      % (len(rows), len(motions), sorted({r["family"] for r in rows})))
