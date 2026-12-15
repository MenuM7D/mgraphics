#!/usr/bin/env python3
"""GATE static tint: an element that does not move may not change colour.

The build the owner rejected swept a sheen across every card, so a card that stood still shifted tint frame after frame
and the picture read as cheap. A gate that watches motion cannot see this: nothing moves, only the light on it changes.
So this measures, inside each beat, the blocks whose structure stays the same and asks whether their brightness drifts.

A block counts as structurally still when its pattern correlates with its own first sample at 0.98 or better; among
those, a brightness range wider than the reference's own widest still-block is a tint change. The bar is the reference
film's own number, measured with this reader.

    python3 gates/static_tint_gate.py --video film.mp4 --acts content/acts.json
"""
import glob
import json
import os
import subprocess
import sys

W, H, FPS = 108, 192, 5
GX, GY = 6, 6
STILL_CORR = 0.98
# The measurement is a RAMP, not a range: a fade-in lifts a block once and then leaves it alone, while a sheen sweeps a
# card for seconds and the brightness climbs (or falls) on most of the samples. So a block's number is its excursion in
# levels times the share of its steps that move in the dominant direction. The reference film (gpt63_astra-f85a393e)
# reads 12.4 at its widest with this reader; the flat build's sheen reads far above it.
REF_MAX_RAMP = 2.4
# A ramp is SUSTAINED drift, not one sample crossing a step: what the gate exists for is a sweep that moves most of a
# block's samples one way. Measured with this reader on the reference film and on the build it exists to refuse (both
# with excursion >= 3 levels, which is where a tint is visible at all):
#     reference, 96 still blocks: the highest share of one-way steps is 0.12 (its own title arrival, beat 2)
#     the flat build, 79 still blocks: its sheen blocks read 0.38, 0.41, 0.44, 0.48 and 0.52
# 0.25 sits between them with room on both sides: twice the reference's highest, and under the sheen's quietest.
SUSTAINED_SHARE = 0.25


def beats_of(video, acts):
    """the beats to measure: a film's own acts, or the timeline the build wrote beside it.

    A fixture has no acts file - the pilot is nine seconds and three captions - so a gate that only accepted --acts
    could never run on a subject in the coverage table, and a gate that cannot run is not a gate."""
    if not acts:
        tl = os.path.join(os.path.dirname(video), "build", "timeline.json")
        if os.path.exists(tl):
            d = json.load(open(tl, encoding="utf-8"))
            if d.get("starts") and d.get("durs"):
                return [(s, s + du) for s, du in zip(d["starts"], d["durs"])]
    if acts and os.path.exists(acts):
        d = json.load(open(acts, encoding="utf-8"))
        rows = d.get("acts") if isinstance(d, dict) else d
        if rows:
            return [(float(a["start"]), float(a["end"])) for a in rows]
    return []


def beat_frames(video, t0, t1):
    cmd = ["ffmpeg", "-v", "error", "-ss", "%.3f" % t0, "-to", "%.3f" % t1, "-i", video,
           "-vf", "fps=%d,scale=%d:%d,format=gray" % (FPS, W, H), "-f", "rawvideo", "-"]
    r = subprocess.run(cmd, capture_output=True)
    n = W * H
    data = r.stdout
    return [data[i:i + n] for i in range(0, len(data) - n + 1, n)]


def corr(a, b):
    import statistics
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    va = [x - ma for x in a]
    vb = [x - mb for x in b]
    num = sum(x * y for x, y in zip(va, vb))
    da = sum(x * x for x in va) ** 0.5
    db = sum(y * y for y in vb) ** 0.5
    return num / (da * db) if da and db else 0.0


def main():
    argv = sys.argv[1:]
    video = argv[argv.index("--video") + 1] if "--video" in argv else None
    if not video:
        proj = argv[argv.index("--project") + 1] if "--project" in argv else "."
        mp4s = sorted(glob.glob(os.path.join(proj, "*.mp4"))) + sorted(glob.glob(os.path.join(proj, "out", "*.mp4")))
        if not mp4s:
            print("SKIP static-tint: no delivered film to measure")
            return 77
        video = max(mp4s, key=os.path.getmtime)
    acts = argv[argv.index("--acts") + 1] if "--acts" in argv else None
    beats = beats_of(video, acts)
    if not beats:
        print("FAIL static-tint: no beats to measure - pass --acts")
        return 1
    bad = []
    print("measured on %s: a monotone brightness ramp inside blocks that keep their shape (the reference's widest is "
          "%.1f)" % (os.path.basename(video), REF_MAX_RAMP))
    for i, (t0, t1) in enumerate(beats):
        fr = beat_frames(video, t0, t1)
        if len(fr) < 3:
            continue
        worst, at = 0.0, None
        for gy in range(GY):
            for gx in range(GX):
                y0, y1 = gy * H // GY, (gy + 1) * H // GY
                x0, x1 = gx * W // GX, (gx + 1) * W // GX
                idx = [y * W + x for y in range(y0, y1) for x in range(x0, x1)]
                first = [fr[0][k] for k in idx]
                if corr(first, [fr[-1][k] for k in idx]) < STILL_CORR:
                    continue
                means = [sum(f[k] for k in idx) / float(len(idx)) for f in fr]
                steps = [b - a for a, b in zip(means, means[1:])]
                up = sum(1 for d in steps if d > 0.15)
                dn = sum(1 for d in steps if d < -0.15)
                share = max(up, dn) / float(len(steps)) if steps else 0.0
                excursion = max(means) - min(means)
                ramp = excursion * share if share >= SUSTAINED_SHARE else 0.0
                if ramp > worst:
                    worst, at = ramp, (gx, gy)
        flag = ""
        if worst > REF_MAX_RAMP:
            flag = "  <-- a still block is being swept"
            bad.append("beat %d (%.1f-%.1fs): a still block ramps %.1f levels of brightness, the reference's widest "
                       "ramp is %.1f" % (i + 1, t0, t1, worst, REF_MAX_RAMP))
        print("  beat %2d  %6.2f-%6.2fs  widest still ramp %5.1f%s" % (i + 1, t0, t1, worst, flag))
    if bad:
        print("\nGATE static-tint: FAIL - %d beat(s) light a still element" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("\nGATE static-tint: PASS - nothing that keeps its shape changes its colour")
    return 0


if __name__ == "__main__":
    sys.exit(main())
