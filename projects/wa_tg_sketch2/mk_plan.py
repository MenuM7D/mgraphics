#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Film two's one clock: captions, shots, motions and cues, from the measured take.

DO NOT HAND-EDIT ANY FILE THIS SCRIPT WRITES.

    python3 projects/wa_tg_sketch2/mk_plan.py

Reads   alignment.json (engine/alignment.py on the take) and cut_table.json (the nine beats, each on the first word of
        its clause, written by mk_cuts2.py from the same alignment)
Writes  caption_chunks.json, gates/declaration.json, build/motions.json, build/plan_report.json

The rule this script exists for: the voice is the clock. A caption starts on the measured start of its first word and
holds until the next caption's first word; a shot starts on the measured start of the word it serves; a cue sits on a
motion, and every motion here is a cut or a caption advance, both of which come from the same word times.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from engine import captions as capmod
from engine import motion_sound
from engine.style_tokens import tokens

P = os.path.dirname(os.path.abspath(__file__))
al = json.load(open(os.path.join(P, "alignment.json"), encoding="utf-8"))
cuts = json.load(open(os.path.join(P, "cut_table.json"), encoding="utf-8"))
words = [(w["w"], w["s"], w["e"]) for ln in al["lines"] for w in ln["words"]]
FILM_END = cuts["film_end"]

# The headline is the drawn line at the top of the frame; the caption is what is spoken, one wide line at the bottom.
# Both are authored here, from the beat's own words, and both are measured below - not judged by eye.
HEADLINES = {
    1: "محمد وصاحبه محمد",
    2: "أهلا",
    3: "عامل إيه",
    4: "قفل وفتح",
    5: "ساعتين",
    6: "رجع",
    7: "الحمدلله",
    8: "قفل",
    9: "سيلفي",
}

from PIL import ImageFont  # noqa: E402

BAND = 1080 - 2 * 34
FONT = ImageFont.truetype(os.path.join(P, "assets", "fonts", "NotoKufiArabic-Bold.ttf"), 38)


def width(t):
    return float(FONT.getlength(t))


# The caption is on screen longest, so it carries the correct spelling where his fast typing dropped a hamza.
# The spoken form stays as it was transcribed: that is the audio, and the audio is the clock.
SPELLING = {"عامل اي": "عامل إيه", "اهلا": "أهلا"}

beats = cuts["beats"]
caps = []
for b in beats:
    spoken = " ".join(b["words"])
    text = spoken
    for wrong, right in SPELLING.items():
        text = text.replace(wrong, right)
    dropped = []
    while width(text) > BAND and len(text.split()) > 1:
        w = text.split()
        dropped = [w[-1]] + dropped
        text = " ".join(w[:-1])
    # the caption starts on its first spoken word, which is where the shot cuts too - both come from the same measured
    # word time in cut_table.json, so there is one number and not two lookups that can disagree
    start = round(b["t0"], 2)
    caps.append({"beat": b["beat"], "spoken": spoken, "text": text, "dropped": dropped,
                 "start": start, "end": round(b["t1"], 2), "line_px": round(width(text), 1),
                 "headline": HEADLINES[b["beat"]]})

for i, c in enumerate(caps):
    c["tout"] = round(caps[i + 1]["start"], 2) if i + 1 < len(caps) else FILM_END
json.dump(caps, open(os.path.join(P, "caption_chunks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# A shot that keeps the same object across a cut is declared as continuing: beats 4 and 5 are one wall behind the phone,
# so the light runs through the cut rather than restarting at it.
CONTINUES = {5}
decl = {"generated_by": "projects/wa_tg_sketch2/mk_plan.py", "voice": al["voice"], "voice_dur": al["voice_dur"],
        "shots": []}
for b in beats:
    decl["shots"].append({"shot": b["beat"], "t0": b["t0"], "t1": b["t1"], "kind": "scene",
                          "sentence": b["text"], "subject": HEADLINES[b["beat"]], "answers_to": b["text"],
                          "headline": HEADLINES[b["beat"]],
                          "object": {"continues": b["beat"] in CONTINUES}})
decl["film_end"] = FILM_END
json.dump(decl, open(os.path.join(P, "gates", "declaration.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

FAMILY = {"appears": "swish", "state_swap": "crack", "caption_advance": "tick"}
# Eight of eighteen cues in one family is a loop, not a soundtrack. Two arrivals are not the same kind of arrival:
# the camera is a body being set down in front of him (a card), and WhatsApp coming back after the two hours is a
# screen sliding in (a slide). The rest keep the swish.
FAMILY_BY_BEAT = {6: "whoosh", 9: "impact"}
motions = []
for b in beats:
    typ = "state_swap" if b["beat"] in CONTINUES else "appears"
    motions.append({"t": b["t0"], "type": typ,
                    "family": FAMILY_BY_BEAT.get(b["beat"], FAMILY[typ]) if typ == "appears" else FAMILY[typ],
                    "label": "shot %d" % b["beat"]})
for i, c in enumerate(caps):
    motions.append({"t": c["start"], "type": "caption_advance", "family": FAMILY["caption_advance"],
                    "label": "caption %d" % (i + 1)})
# The press is an event: the finger goes down on the send button and the film hears it. Two presses in this film -
# beat 2 sends «أهلا», beat 7 sends «الحمدلله» - and both are a knock, not a tick: a button is pressed, it is not a
# caption changing.
for b, off in ((2, 1.06), (7, 1.52)):
    beat = next(x for x in beats if x["beat"] == b)
    motions.append({"t": round(beat["t0"] + off, 3), "type": "state_swap", "family": "knock",
                    "label": "send beat %d" % b})
motions.sort(key=lambda m: m["t"])
plan = motion_sound.plan(motions, film="wa_tg_sketch2")
plan["declared_motions"] = motions
os.makedirs(os.path.join(P, "build"), exist_ok=True)
json.dump(plan, open(os.path.join(P, "build", "motions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

tx = tokens()["text"]
fails = []
for i, c in enumerate(caps):
    n = len(c["text"].split())
    need = max(tx["holdMin"], tx["holdBase"] + tx["holdPerWord"] * n)
    got = c["tout"] - c["start"]
    if got < need - 0.02:
        fails.append({"caption": i + 1, "text": c["text"], "words": n, "on_screen": round(got, 2), "needs": round(need, 2)})
rep = {"captions": len(caps), "shots": len(beats), "motions": len(motions), "cues": len(plan.get("sfx") or []),
       "families": sorted({m["family"] for m in motions}), "hold_fails": fails,
       "film_end": FILM_END, "tail": round(FILM_END - words[-1][2], 2),
       "caption_band_px": BAND, "caption_widest": max(c["line_px"] for c in caps),
       "caption_trimmed": [{"caption": i + 1, "spoken": c["spoken"], "on_screen": c["text"], "dropped": c["dropped"],
                            "line_px": c["line_px"]} for i, c in enumerate(caps) if c["dropped"]]}
json.dump(rep, open(os.path.join(P, "build", "plan_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("captions %d  shots %d  motions %d  cues %d  film %.2f s" %
      (rep["captions"], rep["shots"], rep["motions"], rep["cues"], FILM_END))
print("caption band %d px, widest line %.1f px" % (BAND, rep["caption_widest"]))
print("hold fails: %d of %d" % (len(fails), len(caps)))
for f in fails:
    print("  caption %2d  %-40s %d w  %.2f s on screen, needs %.2f" % (f["caption"], f["text"][:40], f["words"],
                                                                      f["on_screen"], f["needs"]))
for t in rep["caption_trimmed"]:
    print("  trimmed %2d: spoken %r -> %r (dropped %r)" % (t["caption"], t["spoken"], t["on_screen"], t["dropped"]))
