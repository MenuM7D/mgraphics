#!/usr/bin/env python3
"""Empty-region check for rendered frames.

    python3 tools/empty_region_check.py <png|jpg|dir> [...] [--max-share 0.08] [--max-strip 72] [--json]

A frame can look fine and still be dead: a column band with nothing in it reads as a layout that failed
to fill, and a strip of dead pixels at an edge reads as a crop that missed. This turns that into a number
instead of an argument.

Method (from the Dec 7 test that caught a 26.5% empty-column frame with 99 px dead strips on both sides,
which looked fine to the eye, and measured 0.0% after the fix):
  content pixel  = luminance Sobel magnitude over 20
  empty column   = fewer than 10 content pixels in that column
  report         = empty column share, plus the widest empty strip at the left and right edge

Limits are opt-in: with no --max-share / --max-strip the tool only reports, because a typographic beat on
a bare ground is legitimately mostly empty. make_video.py passes the project's own limits from style.json
(checks.empty_region) when the film has them.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SOBEL_MIN = 20.0      # content threshold on the Sobel magnitude (0-255 luminance)
MIN_CONTENT = 10      # a column with fewer content pixels than this is empty


def sobel(gray):
    p = np.pad(gray, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[1:-1, :-2] + p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]) - (p[:-2, :-2] + 2 * p[:-2, 1:-1] + p[:-2, 2:])
    return np.hypot(gx, gy)


def measure(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im, dtype=np.float32)
    gray = 0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]
    mask = sobel(gray) > SOBEL_MIN
    cols = mask.sum(axis=0)
    empty = cols < MIN_CONTENT
    w = len(cols)
    share = float(empty.mean())
    left = int(np.argmax(~empty)) if (~empty).any() else w
    right = int(w - 1 - np.argmax((~empty)[::-1])) if (~empty).any() else -1
    return {"file": Path(path).name, "w": w, "h": int(mask.shape[0]), "empty_share": round(share, 4),
            "left_strip": left, "right_strip": int(w - 1 - right), "content_cols": int((~empty).sum())}


def collect(args):
    files = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            files += sorted(x for x in p.iterdir() if x.suffix.lower() in (".png", ".jpg", ".jpeg")
                            and "contact-sheet" not in x.name)
        elif p.exists():
            files.append(p)
    return files


def main():
    argv = sys.argv[1:]
    limits = {"max_share": None, "max_strip": None}
    for k in ("max-share", "max-strip"):
        if f"--{k}" in argv:
            i = argv.index(f"--{k}")
            limits[k.replace("-", "_")] = float(argv[i + 1])
            del argv[i:i + 2]
    as_json = "--json" in argv
    if as_json:
        argv.remove("--json")
    files = collect(argv)
    if not files:
        sys.exit("empty_region_check: no frames given (pass PNG/JPG files or a snapshot directory)")
    rows = [measure(f) for f in files]
    bad = []
    for r in rows:
        why = []
        if limits["max_share"] is not None and r["empty_share"] > limits["max_share"]:
            why.append(f"empty columns {100 * r['empty_share']:.1f}% > {100 * limits['max_share']:.1f}%")
        if limits["max_strip"] is not None:
            if r["left_strip"] > limits["max_strip"]:
                why.append(f"left strip {r['left_strip']}px > {limits['max_strip']:.0f}px")
            if r["right_strip"] > limits["max_strip"]:
                why.append(f"right strip {r['right_strip']}px > {limits['max_strip']:.0f}px")
        r["why"] = why
        if why:
            bad.append(r)
    if as_json:
        print(json.dumps({"frames": rows, "fail": [r["file"] for r in bad],
                          "limits": limits}, ensure_ascii=False, indent=1))
    else:
        print(f"{'frame':34s} {'empty cols':>11s} {'left strip':>10s} {'right strip':>11s}")
        for r in rows:
            print(f"{r['file']:34s} {100 * r['empty_share']:10.1f}% {r['left_strip']:9d}px {r['right_strip']:10d}px"
                  + (("   <- " + "; ".join(r["why"])) if r["why"] else ""))
        worst = max(rows, key=lambda r: r["empty_share"])
        print(f"worst: {worst['file']} at {100 * worst['empty_share']:.1f}% empty columns, "
              f"strips {worst['left_strip']}px / {worst['right_strip']}px")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
