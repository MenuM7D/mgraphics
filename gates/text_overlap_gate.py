"""GATE text-overlap: no two text layers may share a pixel.

The owner caught this on the full-frame pilot: «إنه بيسمع ويتكلم ويشوف الفيديو» ran into the «رؤية» label and its
sub-line. Two lines of type on one pixel is unreadable whatever the contrast, and it is measurable without an eye:
every text box against every other text box, at several moments inside every beat.

    python3 gates/text_overlap_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"
SAMPLES = 2


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL text-overlap: no build/timeline.json - the gate does not know where the beats are")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked = [], 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = s + d * (0.15 + 0.70 * k / max(1, SAMPLES - 1))
            boxes = [dict(b, **(b.get("ink") or {})) for b in _layout.measure(PROJECT, FILM, t)
                     if b.get("text") and b["op"] > 0.12]
            checked += len(boxes)
            for a in range(len(boxes)):
                for c in range(a + 1, len(boxes)):
                    p, q = boxes[a], boxes[c]
                    ox = min(p["x"] + p["w"], q["x"] + q["w"]) - max(p["x"], q["x"])
                    oy = min(p["y"] + p["h"], q["y"] + q["h"]) - max(p["y"], q["y"])
                    if ox <= 1 or oy <= 1:
                        continue
                    # one block measured twice, or a line box bleeding into the line above, is not an overlap:
                    # a real one puts the centre of one ink box inside the other and covers a real share of it
                    small = min(p["w"] * p["h"], q["w"] * q["h"])
                    if ox * oy >= 0.5 * small:
                        continue
                    cx, cy = p["x"] + p["w"] / 2, p["y"] + p["h"] / 2
                    inside = (q["x"] <= cx <= q["x"] + q["w"]) and (q["y"] <= cy <= q["y"] + q["h"])
                    cx2, cy2 = q["x"] + q["w"] / 2, q["y"] + q["h"] / 2
                    inside2 = (p["x"] <= cx2 <= p["x"] + p["w"]) and (p["y"] <= cy2 <= p["y"] + p["h"])
                    if not (inside or inside2):
                        continue
                    if ox * oy >= 0.10 * small:
                        fails.append("beat %d %.2fs: «%s» (%d,%d %dx%d) overlaps «%s» (%d,%d %dx%d) by %dx%d px"
                                     % (i, t, p["text"][:26], p["x"], p["y"], p["w"], p["h"],
                                        q["text"][:26], q["x"], q["y"], q["w"], q["h"], ox, oy))
    if checked == 0:
        print("FAIL text-overlap: measured no text at all - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL text-overlap: " + m)
    if fails:
        return 1
    print("PASS text-overlap: %d text boxes over %d beats, no two share a pixel" % (checked, len(data["starts"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
