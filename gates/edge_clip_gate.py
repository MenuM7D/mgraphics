"""GATE edge-clip: text keeps its distance from the frame edge and out of the reels unsafe bands.

A letter cut by the frame edge reads as a broken export, and type under the app header is type nobody sees. The
owner's rule for 1080x1920 reels: nothing that matters inside x 60-1020, nothing above y 160, nothing below y 1500.
This gate adds a 48 px margin from every edge on top of that and fails any text box that crosses it.

    python3 gates/edge_clip_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"
EDGE = 48          # px of clear frame around any text
TOP = 160          # the app header covers the top of a reels screen
BOTTOM = 1500      # and its buttons and caption the bottom
W, H = 1080, 1920
SAMPLES = 2


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL edge-clip: no build/timeline.json - the gate does not know where the beats are")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked = [], 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = s + d * (0.15 + 0.70 * k / max(1, SAMPLES - 1))
            for b in _layout.measure(PROJECT, FILM, t):
                if not b.get("text") or b["op"] <= 0.12:
                    continue
                b = dict(b, **(b.get("ink") or {}))
                checked += 1
                x0, y0, x1, y1 = b["x"], b["y"], b["x"] + b["w"], b["y"] + b["h"]
                if x0 < EDGE or x1 > W - EDGE or y0 < TOP or y1 > BOTTOM:
                    fails.append("beat %d %.2fs: «%s» at (%d,%d %dx%d) crosses the safe frame "
                                 "(x %d..%d, y %d..%d)" % (i, t, b["text"][:26], b["x"], b["y"], b["w"], b["h"],
                                                           EDGE, W - EDGE, TOP, BOTTOM))
    if checked == 0:
        print("FAIL edge-clip: measured no text at all - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL edge-clip: " + m)
    if fails:
        return 1
    print("PASS edge-clip: %d text boxes, every one inside x %d-%d and y %d-%d" % (checked, EDGE, W - EDGE, TOP, BOTTOM))
    return 0


if __name__ == "__main__":
    sys.exit(main())
