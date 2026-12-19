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


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL decoration-under-text: no build/timeline.json - the gate does not know where the beats are")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked = [], 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = s + d * (0.15 + 0.70 * k / max(1, SAMPLES - 1))
            boxes = [b for b in _layout.measure(PROJECT, FILM, t) if b["op"] > 0.12]
            texts = [dict(b, **(b.get("ink") or {})) for b in boxes if b.get("text")]
            for b in boxes:
                cls = (b.get("cls") or "").lower()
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
    if checked == 0:
        print("FAIL decoration-under-text: measured no decoration at all - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL decoration-under-text: " + m)
    if fails:
        return 1
    print("PASS decoration-under-text: %d decoration boxes, none inside a text box plus %d px" % (checked, HALO))
    return 0


if __name__ == "__main__":
    sys.exit(main())
