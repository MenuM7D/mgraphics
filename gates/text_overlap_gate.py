#!/usr/bin/env python3
"""GATE text-overlap: no two visible texts occupy the same ink at the same instant, and no text sits on a surface.

The owner caught this on the film 3 density clip (2026-12-21) three times in twenty-six seconds: «−0.15» drawn on top
of another value, a citation lying across the grid it was describing, and a year chip alone in a card while the card
stack ran past the frame. Containment checks a text against its own container and says nothing about a text crossing
another text; every geometry gate we had passed that clip.

What this measures, on the running page:
  * every pair of text boxes that are both visible at the same sampled instant must not intersect, compared on the
    ink rect (the glyphs), not on the CSS box, and with the effective opacity of each, so a faded element on its way
    out is still counted while it is visible;
  * text must not cross a surface the page declares with data-surface: the grid block, a card that carries content of
    its own. A declared surface is a thing in the shot, and a citation printed over it is the same defect as a word
    over a word.

    python3 gates/text_overlap_gate.py --project projects/brainrot
"""
import json
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"
VISIBLE = 0.12
MIN_AREA = 24          # an intersection smaller than this is a rounding of two inks, not a collision
_sf = os.path.join(PROJECT, "gates", "text_surfaces.json") if PROJECT else ""
SURFACE_CLASSES = (json.load(open(_sf, encoding="utf-8")).get("classes", ["cell"])
                   if _sf and os.path.exists(_sf) else ["cell"])


def rects(t):
    """Text ink rects and surface rects at one instant, measured on the running page.

    A surface is declared by class in the project (gates/text_surfaces.json, default: the grid's cells). It is a thing
    in the shot, so text printed over it is the same defect as a word over a word.
    """
    boxes = _layout.measure(PROJECT, FILM, t)
    texts, surfaces = [], []
    for b in boxes:
        if b.get("op", 1) < VISIBLE:
            continue
        cls = (b.get("cls") or "")
        if any(name in cls for name in SURFACE_CLASSES):
            surfaces.append({"name": cls, "x": b["x"], "y": b["y"], "w": b["w"], "h": b["h"]})
            continue
        if not b.get("text") or not b.get("ink"):
            continue
        texts.append({"text": b["text"], "op": round(b["op"], 2), "ink": b["ink"], "path": b.get("path", "")})
    return texts, surfaces


def inter(a, b):
    x = max(a["x"], b["x"])
    y = max(a["y"], b["y"])
    r = min(a["x"] + a["w"], b["x"] + b["w"])
    bo = min(a["y"] + a["h"], b["y"] + b["h"])
    if r <= x or bo <= y:
        return 0
    return (r - x) * (bo - y)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=None)
    ap.add_argument("--times", default="", help="comma-separated times instead of the declared shots")
    a = ap.parse_args()
    decl = os.path.join(PROJECT, "gates", "declaration.json")
    if a.times:
        times = [float(x) for x in a.times.split(",") if x.strip()]
    elif os.path.exists(decl):
        shots = json.load(open(decl, encoding="utf-8")).get("shots") or []
        times = [float(s["t0"]) + 0.75 * (float(s["t1"]) - float(s["t0"])) for s in shots]
    else:
        print("FAIL text-overlap: no gates/declaration.json and no --times - the gate does not know where to look")
        return 1

    fails, checked = [], 0
    for t in times:
        texts, surfaces = rects(t)
        checked += len(texts)
        for i in range(len(texts)):
            for j in range(i + 1, len(texts)):
                area = inter(texts[i]["ink"], texts[j]["ink"])
                if area > MIN_AREA:
                    fails.append("%.2fs: «%s» and «%s» share %d px2 of ink"
                                 % (t, texts[i]["text"], texts[j]["text"], area))
        for s in surfaces:
            for x in texts:
                area = inter(x["ink"], s)
                if area > MIN_AREA:
                    fails.append("%.2fs: «%s» sits on the declared surface %r (%d px2)"
                                 % (t, x["text"], s["name"], area))
    if checked == 0:
        print("FAIL text-overlap: measured no text at all - a pass over nothing is not a pass")
        return 1
    if fails:
        print("FAIL text-overlap: %d collision(s) over %d text boxes at %d instant(s)"
              % (len(fails), checked, len(times)))
        for f in fails:
            print("  - " + f)
        return 1
    print("PASS text-overlap: %d text boxes over %d instant(s), no two texts share ink and none sits on a declared "
          "surface" % (checked, len(times)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
