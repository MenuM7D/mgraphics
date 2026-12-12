"""GATE collision: a word may not sit on top of a box that is not its own container.

The owner, 2026-12-12: the headline «المتاجر» ran down into the dark card. Text that crosses into a card it does not
belong to is unreadable at best and looks broken at worst, and it is measurable: ask the page for every text box and
every box that paints a background, then fail any pair that intersects where one is not an ancestor of the other.

    python3 gates/collision_gate.py --project projects/shopping3
"""
import json
import os
import sys

import _layout
import _project

PROJECT = _project.path()
FILM = "film.html"
TOL = 4


def overlap(a, b):
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return ox, oy


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL collision: no build/timeline.json")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked = [], 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        t = s + 0.7 * d
        boxes = [b for b in _layout.measure(PROJECT, FILM, t) if b["op"] > 0.12]
        # only a box that paints its own background is a thing the text can collide with; an inherited background is
        # just the page showing through
        painted = [b for b in boxes if _layout.rgb(b.get("ownBg", "rgba(0,0,0,0)"))[3] > 0.5 and not b.get("text")]
        for b in boxes:
            if not b.get("text"):
                continue
            checked += 1
            for p in painted:
                if p.get("i") in b.get("anc", []):
                    continue                      # the text sits inside that box: that is the design
                ox, oy = overlap(b, p)
                if ox > TOL and oy > TOL:
                    fails.append("beat %d %.2fs: «%s» crosses into .%s by %dx%d px"
                                 % (i, t, b["text"][:24], p["cls"][:24] or p["tag"], ox, oy))
    if checked == 0:
        print("FAIL collision: measured no text - a pass over nothing is not a pass")
        return 1
    for m in fails[:12]:
        print("FAIL collision: " + m)
    if fails:
        print("collision: %d overlap(s)" % len(fails))
        return 1
    print("PASS collision: %d text boxes, none crossing into a box that is not its own" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
