"""GATE asset-ink: an asset's drawn ink may not touch or pass its own box.

The OpenAI mark shipped with width="180" height="180" and no viewBox. An svg without a viewBox does not scale: drawn
at 128 px, its artwork stayed in 180 px coordinates and the element box cut the right edge off flat - the mark lost a
slice of itself while every element-bounds check passed, because the missing ink was never drawn.

Two checks, one class:
  * every vendored svg declares a box, and the ink its paths draw sits inside that box;
  * every inlined svg in the film that is drawn at a size other than its own coordinates carries a viewBox, or it is
    being clipped by its element.
"""
import glob
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
ICONS = os.path.join(ROOT, PROJECT, "assets", "icons")
TOL = 0.6          # a path may sit a fraction of a unit outside its box before it counts as clipped


ARITY = {"M": 2, "L": 2, "T": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "A": 7, "Z": 0}


def _ink_bounds(src):
    """The bounds of the points a path draws through: absolute and relative commands both resolved."""
    xs, ys = [], []
    for d in re.findall(r'\bd="([^"]+)"', src):
        toks = re.findall(r'[MmLlHhVvCcSsQqTtAaZz]|-?\d*\.?\d+(?:[eE][-+]?\d+)?', d)
        i, cx, cy, cmd = 0, 0.0, 0.0, None
        while i < len(toks):
            t = toks[i]
            if re.match(r'[A-Za-z]', t):
                cmd = t
                i += 1
                if cmd.upper() == "Z":
                    continue
            if cmd is None:
                i += 1
                continue
            n = ARITY[cmd.upper()]
            if n == 0:
                continue
            vals = [float(v) for v in toks[i:i + n]]
            if len(vals) < n:
                break
            i += n
            rel = cmd.islower()
            u = cmd.upper()
            if u in ("M", "L", "T"):
                cx, cy = (cx + vals[0], cy + vals[1]) if rel else (vals[0], vals[1])
                xs.append(cx); ys.append(cy)
                if u == "M":
                    cmd = "l" if rel else "L"      # the rest of an M pair run are line-tos
            elif u == "H":
                cx = cx + vals[0] if rel else vals[0]
                xs.append(cx); ys.append(cy)
            elif u == "V":
                cy = cy + vals[0] if rel else vals[0]
                xs.append(cx); ys.append(cy)
            elif u == "C":
                pts = [(vals[0], vals[1]), (vals[2], vals[3]), (vals[4], vals[5])]
                for px, py in pts:
                    xs.append(cx + px if rel else px); ys.append(cy + py if rel else py)
                cx, cy = (cx + vals[4], cy + vals[5]) if rel else (vals[4], vals[5])
            elif u in ("S", "Q"):
                pts = [(vals[0], vals[1]), (vals[2], vals[3])]
                for px, py in pts:
                    xs.append(cx + px if rel else px); ys.append(cy + py if rel else py)
                cx, cy = (cx + vals[2], cy + vals[3]) if rel else (vals[2], vals[3])
            elif u == "A":
                cx, cy = (cx + vals[5], cy + vals[6]) if rel else (vals[5], vals[6])
                xs.append(cx); ys.append(cy)
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def main():
    fails = []
    checked = 0
    print("asset                        box                 ink                     ")
    for p in sorted(glob.glob(os.path.join(ICONS, "*.svg"))):
        src = open(p, encoding="utf-8").read()
        name = os.path.basename(p)
        vb = re.search(r'viewBox="(-?[\d.]+) (-?[\d.]+) ([\d.]+) ([\d.]+)"', src)
        if vb:
            bx, by, bw, bh = (float(v) for v in vb.groups())
        else:
            wh = re.search(r'<svg[^>]*\bwidth="([\d.]+)"[^>]*\bheight="([\d.]+)"', src)
            if not wh:
                fails.append("%s: no box at all - it has neither viewBox nor width/height" % name)
                continue
            bx, by, bw, bh = 0.0, 0.0, float(wh.group(1)), float(wh.group(2))
            if "viewBox" not in src:
                fails.append("%s: width/height but no viewBox - an svg like this cannot scale, it is clipped by "
                             "whatever box it is drawn in" % name)
        ink = _ink_bounds(src)
        checked += 1
        if ink is None:
            print("%-28s %-19s %s" % (name, "%.0f,%.0f %.0fx%.0f" % (bx, by, bw, bh), "no path ink"))
            continue
        ix0, iy0, ix1, iy1 = ink
        print("%-28s %-19s %6.1f..%-6.1f %6.1f..%-6.1f" % (name, "%.0f,%.0f %.0fx%.0f" % (bx, by, bw, bh),
                                                          ix0, ix1, iy0, iy1))
        for label, v, lo, hi in (("left", ix0, bx, bx + bw), ("right", ix1, bx, bx + bw),
                                 ("top", iy0, by, by + bh), ("bottom", iy1, by, by + bh)):
            if v < lo - TOL or v > hi + TOL:
                fails.append("%s: the ink passes the %s edge of its box (ink %.1f, box %.1f..%.1f) - it is drawn "
                             "clipped" % (name, label, v, lo, hi))
    # the inlined copies in the film
    film = os.path.join(ROOT, PROJECT, "film.html")
    if os.path.exists(film):
        h = open(film, encoding="utf-8").read()
        for tag in re.findall(r"<svg[^>]*>", h):
            w = re.search(r'style="[^"]*width:([\d.]+)px', tag)
            own = re.search(r'\bwidth="([\d.]+)"', tag)
            if w and own and abs(float(w.group(1)) - float(own.group(1))) > 0.5 and "viewBox" not in tag:
                fails.append("film.html: an svg is drawn at %s px from %s px coordinates with no viewBox - "
                             "it is clipped by its element" % (w.group(1), own.group(1)))
    if fails:
        print("\nGATE asset-ink: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    if checked == 0:
        print("\nSKIP asset-ink: the film draws no asset this gate can measure, so it is not measured rather than "
              "passed")
        return 77
        return 1
    print("\nGATE asset-ink: PASS - %d assets, every mark's ink inside its own box" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
