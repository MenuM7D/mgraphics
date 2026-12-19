#!/usr/bin/env python3
"""Icon gate: every icon is a vendored one, and it carries the geometry it needs to draw.

He caught a broken copy icon in every frame. The cause was not the icon: the helper that inlined it
stripped every width and height attribute, including the one on the copy icon's own rect, so the
front sheet of the icon was never drawn. The rule that comes out of it: an icon is a file from a
vendored library, it is used as the library drew it, and every shape inside it has the numbers it
needs. No icon is ever assembled by hand.

Two things this gate does not own, named on 20 Dec 2026 after it failed honest frames: a texture
painted through a CSS data URI is a background, not an inline icon; and an svg that declares
data-plot with the measured source it draws is data on purpose, held to the plot rule (geometry on
every shape, enough shapes to be a plot, a named source) and never compared against a vendored
library, because no library can hold a waveform that does not exist yet.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

SHAPES = {
    "rect": ("x", "y", "width", "height"),
    "circle": ("cx", "cy", "r"),
    "ellipse": ("cx", "cy", "rx", "ry"),
    "line": ("x1", "y1", "x2", "y2"),
    "polygon": ("points",),
    "polyline": ("points",),
    "path": ("d",),
}
ICONS = os.path.join("assets", "icons")


def shapes(svg):
    """Every drawing element in the svg as (name, sorted geometry attributes)."""
    out = []
    for m in re.finditer(r"<(rect|circle|ellipse|line|polygon|polyline|path)\b([^>]*)>", svg):
        name, attrs = m.group(1), m.group(2)
        need = SHAPES[name]
        got = {}
        for a in need:
            am = re.search(r'\b%s="([^"]*)"' % a, attrs)
            if not am or not am.group(1).strip() or am.group(1).strip() in ("0", "0px"):
                got = None
                break
            got[a] = re.sub(r"\s+", " ", am.group(1).strip())
        if got is None:
            out.append((name, None))
        else:
            out.append((name, tuple(sorted(got.items()))))
    return out


def signature(svg):
    """A shape list that ignores colour, class and stroke, so a fill override still matches."""
    return tuple(sorted((n, g) for n, g in shapes(svg)))


def main():
    project = _project.path()
    film = None
    # the film a project declares is the one that gets gated; else the first non-template html
    decl = os.path.join(project, "gates", "motion.json")
    if os.path.isfile(decl):
        import json
        film = json.load(open(decl, encoding="utf-8")).get("film")
    if not film or not os.path.isfile(os.path.join(project, film)):
        film = None
        for name in sorted(os.listdir(project)):
            if name.endswith(".html") and "template" not in name:
                film = name
                break
    if not film:
        print("no film html in %s - nothing to measure" % _project.rel(project))
        print("ICON GATE: PASS - no film, no icons to check")
        return 0
    html = open(os.path.join(project, film), encoding="utf-8").read()
    html = html.replace('\\"', '"')  # beats are json strings inside the html

    lib = {}
    icon_dir = os.path.join(project, ICONS)
    if os.path.isdir(icon_dir):
        for f in sorted(os.listdir(icon_dir)):
            if f.endswith(".svg"):
                # sign the vendored file the way the film inlines it: the root <svg> loses class/width/height when
                # it is drawn, so signing the raw file would never match the shape that ships
                raw = open(os.path.join(icon_dir, f), encoding="utf-8").read()
                m = re.search(r"<svg\b[^>]*>", raw)
                if m:
                    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0))
                    raw = raw[:m.start()] + tag + raw[m.end():]
                lib[f[:-4]] = signature(raw)

    # A texture painted through a CSS data URI is a background, not an inline icon: it never was an icon and the rule
    # about vendored icons does not reach it. 20 Dec 2026, after the gate read the grain in a film's CSS as a hand-drawn
    # icon and failed an honest frame.
    svgs = [m.group(0) for m in re.finditer(r"<svg\b.*?</svg>", html, re.S)
            if "data:image/svg" not in html[max(0, m.start() - 60):m.start()]]
    print("%s: %d inline icons, %d vendored files in %s" % (film, len(svgs), len(lib), ICONS))
    bad = 0
    for i, s in enumerate(svgs):
        # A plot is data drawn on purpose, not an icon: the film declares it (data-plot) and names the measured source
        # it draws (data-source). It is held to the plot rule instead - every shape carries its geometry, and there are
        # enough shapes to be a plot rather than a logo - and it is not compared against the vendored library, because
        # no library can contain a waveform that does not exist yet. Added 20 Dec 2026 after the gate failed the take's
        # own loudness as a hand-drawn icon: a gate that fails honest work teaches us to stop doing honest work.
        plot = re.search(r'data-plot="([^"]+)"', s)
        if plot:
            broken = [n for n, g in shapes(s) if g is None]
            n_shapes = len(shapes(s))
            if broken:
                print("FAIL plot %d (%s): %s missing its geometry - it cannot draw" % (i, plot.group(1), ", ".join(sorted(set(broken)))))
                bad += 1
                continue
            src = re.search(r'data-source="([^"]+)"', s)
            if not src or not src.group(1).strip():
                print("FAIL plot %d (%s): a plot names the measured data it draws (data-source)" % (i, plot.group(1)))
                bad += 1
                continue
            if n_shapes < 8:
                print("FAIL plot %d (%s): %d shapes is not a plot - a plot draws measured data, a logo has a few shapes"
                      % (i, plot.group(1), n_shapes))
                bad += 1
                continue
            print("ok   plot %d (%s): %d shapes from %s" % (i, plot.group(1), n_shapes, src.group(1)))
            continue
        broken = [n for n, g in shapes(s) if g is None]
        if broken:
            print("FAIL icon %d: %s missing its geometry - it cannot draw" % (i, ", ".join(sorted(set(broken)))))
            bad += 1
            continue
        sig = signature(s)
        match = [k for k, v in lib.items() if v == sig]
        if not match:
            print("FAIL icon %d: no vendored icon matches these shapes - it was drawn by hand" % i)
            print("     %s" % (sig,))
            bad += 1
        else:
            print("ok   icon %d: %s" % (i, match[0]))
    if bad:
        print("\nICON GATE: FAIL (%d)" % bad)
        return 1
    plots = sum(1 for s in svgs if re.search(r'data-plot="', s))
    print("\nICON GATE: PASS - %d graphic(s): %d vendored icon(s), %d declared plot(s) from measured data"
          % (len(svgs), len(svgs) - plots, plots))
    return 0


if __name__ == "__main__":
    sys.exit(main())
