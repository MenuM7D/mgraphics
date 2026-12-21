#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Film 3's one clock: captions, shots and cues, from the measured take. DO NOT HAND-EDIT what this writes.

    python3 projects/brainrot/mk_plan.py

Reads   alignment.json (engine/alignment.py on the spliced take) and cut_table.json (32 shots)
Writes  caption_chunks.json, build/motions.json, build/plan_report.json

A cue sits on a motion. The motions here are: a shot cut (the object arrives or swaps), a caption advance, and the
three events the film's own idea produces - the seven resets of the bar in beat 8, the stamp that closes beat 6, and
the check that draws on at the end.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from engine import motion_sound  # noqa: E402

P = os.path.dirname(os.path.abspath(__file__))
al = json.load(open(os.path.join(P, "alignment.json"), encoding="utf-8"))
cuts = json.load(open(os.path.join(P, "cut_table.json"), encoding="utf-8"))
FILM_END = cuts["film_end"]
beats = cuts["beats"]

from PIL import ImageFont  # noqa: E402
BAND = 1080 - 2 * 34
FONT = ImageFont.truetype(os.path.join(P, "assets", "fonts", "NotoKufiArabic-Bold.ttf"), 38)


def width(t):
    return float(FONT.getlength(t))


caps = []
for i, b in enumerate(beats):
    caps.append({"beat": b["beat"], "spoken": b["text"], "text": b["text"], "start": round(b["t0"], 2),
                 "end": round(b["t1"], 2), "line_px": round(width(b["text"]), 1),
                 "tout": round(beats[i + 1]["t0"], 2) if i + 1 < len(beats) else FILM_END})
json.dump(caps, open(os.path.join(P, "caption_chunks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# the shots whose object carries over from the previous shot instead of arriving: a grid that keeps filling, a card
# that stays while the next line is spoken
CONTINUES = {10, 11, 12, 14, 15, 17, 18, 19, 20, 22, 23, 25, 26, 27, 28, 29, 31, 32, 34, 36, 39}
FAMILY = {"appears": "swish", "state_swap": "crack", "caption_advance": "tick"}
motions = []
for b in beats:
    typ = "state_swap" if b["beat"] in CONTINUES else "appears"
    motions.append({"t": b["t0"], "type": typ, "family": FAMILY[typ], "label": "shot %d" % b["beat"]})
for c in caps:
    motions.append({"t": c["start"], "type": "caption_advance", "family": "tick", "label": "caption %d" % c["beat"]})

# the bar returning to zero: the renderer resets it every 1/0.85 s inside the reset groups, so the cues are the same
# arithmetic the picture uses, not a second guess at the rhythm
R32 = next(b for b in beats if b["beat"] == 33)
R33 = next(b for b in beats if b["beat"] == 34)
R36 = next(b for b in beats if b["beat"] == 37)
for lo, hi in ((R32["t0"], R33["t1"]), (R36["t0"], R36["t1"])):
    k = 1
    while k / 0.85 < hi - lo:
        motions.append({"t": round(lo + k / 0.85, 3), "type": "state_swap", "family": "tick", "label": "reset"})
        k += 1
# the stamp that closes beat 6 and the check that draws on at the end
motions.append({"t": 38.12 + 0.35 * 2.50, "type": "state_swap", "family": "impact", "label": "stamp"})
motions.append({"t": 69.33 + 0.04 * 2.68, "type": "state_swap", "family": "tick", "label": "check"})
motions.sort(key=lambda m: m["t"])

plan = motion_sound.plan(motions, film="brainrot")
plan["declared_motions"] = motions
os.makedirs(os.path.join(P, "build"), exist_ok=True)
json.dump(plan, open(os.path.join(P, "build", "motions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

rep = {"captions": len(caps), "shots": len(beats), "motions": len(motions),
       "cues": len(plan.get("sfx") or []), "families": sorted({m["family"] for m in motions}),
       "film_end": FILM_END, "caption_band_px": BAND, "caption_widest": max(c["line_px"] for c in caps)}
json.dump(rep, open(os.path.join(P, "build", "plan_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("captions %d  shots %d  motions %d  cues %d  film %.2f s" %
      (rep["captions"], rep["shots"], rep["motions"], rep["cues"], FILM_END))
print("caption band %d px, widest %.1f px, families %s" % (BAND, rep["caption_widest"], ",".join(rep["families"])))
