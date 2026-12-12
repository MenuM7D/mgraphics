"""GATE clip: nothing is cut by the box that contains it, unless the film declares it as a bleed.

The owner, 2026-12-12: the third row of the category grid was sliced by the card's own edge. A cut element is the
difference between a design and a bug, and it is a number: the element's box against its nearest clipping ancestor.
A deliberate bleed is allowed, but it has to be declared in <project>/gates/bleed.json with the selector and the reason,
so a cut is always a decision someone made.

    python3 gates/clip_gate.py --project projects/shopping3
"""
import json
import os
import sys

import _layout
import _project

PROJECT = _project.path()
FILM = "film.html"
TOL = 2


def declared():
    p = os.path.join(PROJECT, "gates", "bleed.json")
    if not os.path.exists(p):
        return []
    return json.load(open(p, encoding="utf-8")).get("bleed", [])


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL clip: no build/timeline.json")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    allow = declared()
    fails, checked = [], 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        t = s + 0.7 * d
        for b in _layout.measure(PROJECT, FILM, t):
            if b["op"] < 0.12 or not b.get("clip"):
                continue
            c = b["clip"]
            over = max(c["x"] - b["x"], b["x"] + b["w"] - (c["x"] + c["w"]),
                       c["y"] - b["y"], b["y"] + b["h"] - (c["y"] + c["h"]))
            if over <= TOL:
                continue
            checked += 1
            if any(a.get("selector") and a["selector"] in (b["cls"] or "") for a in allow):
                continue
            fails.append("beat %d %.2fs: .%s (%dx%d at %d,%d) is cut %d px by .%s"
                         % (i, t, b["cls"][:24] or b["tag"], b["w"], b["h"], b["x"], b["y"], over, c["cls"][:24]))
    for m in fails[:12]:
        print("FAIL clip: " + m)
    if fails:
        print("clip: %d cut element(s), %d declared bleed(s)" % (len(fails), len(allow)))
        return 1
    print("PASS clip: %d clipped element(s) checked, none cut beyond %d px (declared bleeds: %d)"
          % (checked, TOL, len(allow)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
