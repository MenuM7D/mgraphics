"""GATE clip: nothing is cut by a box that actually clips it, unless the film declares it as a bleed.

The owner, 2026-12-12: the third row of the category grid was sliced by the card's own edge. A cut element is the
difference between a design and a bug, and it is a number: the element's box against the nearest ancestor that really
clips (a computed overflow of anything but `visible`), with the overhang measured in pixels. A deliberate bleed is
allowed, but it has to be declared in <project>/gates/bleed.json with the selector and the reason, so a cut is always
a decision someone made.

Two things this gate got wrong on 2026-12-12, both fixed here and both worth stating, because a gate that is wrong is
worse than no gate:

  * It named elements with `element.className`, which on an SVG element is an SVGAnimatedString, so the CI report said
    «[object SVGAnimatedString] is cut 185 px». It now reads `getAttribute('class')` and always carries a tree path
    (`div.panel:nth-child(2)>svg:nth-child(1)`) so the message names something a person can find.
  * It treated an SVG's own children as elements that the page could cut. They are drawn inside the SVG's viewBox; the
    page cannot clip them, and Chromium 131 clips them by the SVG's default overflow while another build may not, so
    the same film passed on one machine and failed on the other. SVG internals are no longer measured; each SVG is one
    element, and it can still be cut by the card it sits in.

And a pass over nothing is not a pass: a run that compared zero elements against a clipping box fails.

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
MIN_OPACITY = 0.12


def declared():
    p = os.path.join(PROJECT, "gates", "bleed.json")
    if not os.path.exists(p):
        return []
    return json.load(open(p, encoding="utf-8")).get("bleed", [])


def name(b):
    """What a person can find in the source: the class when there is one, always the tree path."""
    cls = (b.get("cls") or "").strip()
    path = b.get("path") or b.get("tag", "?")
    return ".%s (%s)" % (cls, path) if cls else path


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL clip: no build/timeline.json")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    allow = declared()
    fails, compared, boxes = [], 0, 0
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        t = s + 0.7 * d
        measured = _layout.measure(PROJECT, FILM, t)
        boxes += len(measured)
        for b in measured:
            if b["op"] < MIN_OPACITY or not b.get("clip"):
                continue
            c = b["clip"]
            over = max(c["x"] - b["x"], b["x"] + b["w"] - (c["x"] + c["w"]),
                       c["y"] - b["y"], b["y"] + b["h"] - (c["y"] + c["h"]))
            compared += 1
            if over <= TOL:
                continue
            if any(a.get("selector") and (a["selector"] in (b.get("cls") or "")
                                          or a["selector"] in (b.get("path") or "")) for a in allow):
                continue
            fails.append("beat %d %.2fs: %s (%dx%d at %d,%d) is cut %d px by %s"
                         % (i, t, name(b), b["w"], b["h"], b["x"], b["y"], over, name(c)))
    for m in fails[:12]:
        print("FAIL clip: " + m)
    if fails:
        print("clip: %d cut element(s), %d compared, %d declared bleed(s)" % (len(fails), compared, len(allow)))
        return 1
    if boxes == 0:
        print("FAIL clip: the page answered with no elements at all - nothing was measured")
        return 1
    if compared == 0:
        print("FAIL clip: %d elements on the page and not one of them sits in a clipping box - the measurement "
              "did not happen (an SVG's own children are no longer measured, so a film whose only boxes are inside "
              "SVGs must declare a bleed or lose the container)" % boxes)
        return 1
    print("PASS clip: %d elements, %d compared against a clipping box, none cut beyond %d px (declared bleeds: %d)"
          % (boxes, compared, TOL, len(allow)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
