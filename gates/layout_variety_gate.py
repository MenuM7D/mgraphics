#!/usr/bin/env python3
"""GATE layout variety: two beats in a row may not be the same picture.

The build the owner rejected was one flat template repeated fourteen times: every gate measured motion, sync, bounds and
crop, and nothing measured whether the frames were the same composition over and over. This reads the delivered frames
and compares each beat's settled composition with the one before it.

A signature is a coarse ink map: the frame is divided into 6 rows by 8 columns and each cell says whether that part of
the frame carries ink, so it records where the picture is, not what it says. The bar is the reference film's own closest
pair of consecutive beats, measured with this same reader.

    python3 gates/layout_variety_gate.py --video film.mp4 --acts content/acts.json
"""
import glob
import json
import os
import subprocess
import sys

W, H = 48, 86
GRID = (6, 8)
# the reference film (gpt63_astra-f85a393e): the closest two consecutive beats differ in this many cells of the 48-cell
# map. Measured with this reader over its own 14 beats at the settled moment of each.
REF_MIN_DISTANCE = 4
SETTLE = 0.60        # how far into the beat the composition has arrived


def beats_of(video, acts):
    if acts and os.path.exists(acts):
        d = json.load(open(acts, encoding="utf-8"))
        rows = d.get("acts") if isinstance(d, dict) else d
        if rows:
            return [(float(a["start"]), float(a["end"])) for a in rows]
    tl = os.path.join(os.path.dirname(video), "build", "timeline.json")
    if os.path.exists(tl):
        d = json.load(open(tl, encoding="utf-8"))
        return [(s, s + du) for s, du in zip(d.get("starts", []), d.get("durs", []))]
    return []


def frame_gray(video, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", video, "-frames:v", "1",
                        "-vf", "scale=%d:%d,format=gray" % (W, H), "-f", "rawvideo", "-"], capture_output=True)
    return r.stdout


def signature(buf):
    import statistics
    if len(buf) < W * H:
        return None
    vals = list(buf)
    med = statistics.median(vals)
    rows, cols = GRID
    sig = []
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * H // rows, (r + 1) * H // rows
            x0, x1 = c * W // cols, (c + 1) * W // cols
            ink = sum(1 for y in range(y0, y1) for x in range(x0, x1) if abs(vals[y * W + x] - med) > 26)
            sig.append(1 if ink >= 0.06 * (y1 - y0) * (x1 - x0) else 0)
    return sig


def main():
    argv = sys.argv[1:]
    video = argv[argv.index("--video") + 1] if "--video" in argv else None
    if not video:
        proj = argv[argv.index("--project") + 1] if "--project" in argv else "."
        mp4s = sorted(glob.glob(os.path.join(proj, "*.mp4"))) + sorted(glob.glob(os.path.join(proj, "out", "*.mp4")))
        if not mp4s:
            print("SKIP layout-variety: no delivered film to measure")
            return 77
        video = max(mp4s, key=os.path.getmtime)
    acts = argv[argv.index("--acts") + 1] if "--acts" in argv else None
    beats = beats_of(video, acts)
    if not beats:
        print("FAIL layout-variety: no beats to compare - pass --acts or a project with build/timeline.json")
        return 1
    sigs = []
    for i, (t0, t1) in enumerate(beats):
        sig = signature(frame_gray(video, t0 + SETTLE * (t1 - t0)))
        if sig is None:
            print("FAIL layout-variety: beat %d could not be read" % (i + 1))
            return 1
        sigs.append(sig)
    bad = []
    print("measured on %s: %d beats, %d-cell layout map, the reference's closest pair differs in %d cells"
          % (os.path.basename(video), len(beats), GRID[0] * GRID[1], REF_MIN_DISTANCE))
    for i in range(1, len(sigs)):
        dist = sum(1 for a, b in zip(sigs[i - 1], sigs[i]) if a != b)
        flag = "" if dist >= REF_MIN_DISTANCE else "  <-- the same layout twice"
        print("  beat %2d -> %2d  %2d cells differ%s" % (i, i + 1, dist, flag))
        if dist < REF_MIN_DISTANCE:
            bad.append("beat %d and beat %d are the same layout (%d of %d cells differ, the reference's closest pair "
                       "differs in %d)" % (i, i + 1, dist, GRID[0] * GRID[1], REF_MIN_DISTANCE))
    if bad:
        print("\nGATE layout-variety: FAIL - %d consecutive pair(s) repeat a composition" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("\nGATE layout-variety: PASS - no two consecutive beats share a composition")
    return 0


if __name__ == "__main__":
    sys.exit(main())
