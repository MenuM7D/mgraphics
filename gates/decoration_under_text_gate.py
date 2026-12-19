"""GATE decoration-under-text: no ring, glow, line or shape may be drawn under a word.

The pilot's concentric rings passed over the headline and over two of the labels. Decoration under type is not a taste
question: it eats the contrast the type is carrying and it reads as noise. Every decoration box is tested against every
text box grown by a 12 px halo, so a ring cannot so much as graze a letter.

    python3 gates/decoration_under_text_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"
HALO = 12
SAMPLES = 2
DECOR = ("arc", "emit", "ring", "rip", "field", "spoke", "scan", "glow", "sweep", "line", "orb", "wave", "dots",
         "loop", "grid", "shade")
# A ground is what the words sit on, not a shape passing over them. It exists to raise the contrast the type needs, and
# the gate that owns legibility is contrast_gate, which measures the result on the real frame. Named on 20 Dec 2026,
# when a full-frame film's cream field and grain made this gate measure nothing at all: it had no concept of a ground.
GROUND = ("scrim", "tint", "grain", "lift")


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL decoration-under-text: no build/timeline.json - the gate does not know where the beats are")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked, grounds, seen = [], 0, 0, 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = s + d * (0.15 + 0.70 * k / max(1, SAMPLES - 1))
            boxes = [b for b in _layout.measure(PROJECT, FILM, t) if b["op"] > 0.12]
            seen += len(boxes)
            texts = [dict(b, **(b.get("ink") or {})) for b in boxes if b.get("text")]
            for b in boxes:
                cls = (b.get("cls") or "").lower()
                if any(w in cls for w in GROUND):
                    grounds += 1
                    continue
                if b.get("text") or not any(w in cls for w in DECOR):
                    continue
                if b["w"] < 3 or b["h"] < 3:
                    continue
                checked += 1
                for tx in texts:
                    ox = min(b["x"] + b["w"], tx["x"] + tx["w"] + HALO) - max(b["x"], tx["x"] - HALO)
                    oy = min(b["y"] + b["h"], tx["y"] + tx["h"] + HALO) - max(b["y"], tx["y"] - HALO)
                    if ox > 0 and oy > 0:
                        fails.append("beat %d %.2fs: .%s (%d,%d %dx%d) is drawn under «%s» (%d,%d %dx%d)"
                                     % (i, t, cls[:18], b["x"], b["y"], b["w"], b["h"],
                                        tx["text"][:24], tx["x"], tx["y"], tx["w"], tx["h"]))
    if grounds:
        print("NOTE decoration-under-text: %d ground box(es) skipped (scrim, tint, grain, lift) - a ground is measured by "
              "contrast_gate on the real frame, not here" % grounds)
    if checked == 0:
        # "Measured nothing" and "there is nothing to measure" are different claims, and only the second is a pass. On
        # 20 Dec 2026 the first version of this gate could not tell them apart: a film whose only underlay is a cream
        # ground has no decoration, and the gate called that a failure. Now it passes only when it has actually seen the
        # frame (text and grounds in it) and found no decoration shape in it.
        if seen:
            print("PASS decoration-under-text: no decoration shape in this film (%d boxes seen: text and grounds only)"
                  % seen)
            return 0
        print("FAIL decoration-under-text: measured nothing at all - the gate cannot see this film, so it cannot pass it")
        return 1
    for m in fails:
        print("FAIL decoration-under-text: " + m)
    if fails:
        return 1
    print("PASS decoration-under-text: %d decoration boxes, none inside a text box plus %d px" % (checked, HALO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
