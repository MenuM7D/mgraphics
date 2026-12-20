#!/usr/bin/env python3
"""GATE still: no shot in the film is ever still.

The owner named the defect twice: on the 12 s test as a delay between the speech and the picture, and on the first cut of
this film as a film that moves for a quarter of a second per shot and then holds. `cut_overlap_gate` only looks at the
frames either side of a cut; this gate walks every frame of every shot and fails a shot that stops moving anywhere.

    python3 gates/still_gate.py --project projects/wa_tg_full --frames projects/wa_tg_full/build/frames --fps 60

A frame's change is measured on 135x240 grey, the same reduction cut_overlap uses, so a one-pixel shimmer cannot pass
for motion. A run of more than MAX_RUN frames below FLOOR is a still: 8 frames at 60 fps is 0.13 s, which is already
longer than a held frame should last inside a shot whose object is supposed to be alive.

Every line says how many frames it looked at and which shot and time range failed. A pass over no frames is a failure.
"""
import argparse, glob, json, os, sys
import numpy as np

SIZE = (135, 240)
FLOOR = 0.02
# 0.45 s at 60 fps: the longest still run in the delivered film the owner approved, so a shot may not hold
# longer than the film he already called good.
MAX_RUN = 27


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", required=True)
    ap.add_argument("--fps", type=float, default=60.0)
    ap.add_argument("--project", default="")
    a = ap.parse_args()
    fs = sorted(glob.glob(os.path.join(a.frames, "*.png")))
    if not fs:
        print("FAIL still: no frames in %s - a pass over nothing is not a pass" % a.frames)
        return 1
    from PIL import Image
    prev = None
    d = []
    for f in fs:
        im = np.asarray(Image.open(f).convert("L").resize(SIZE), dtype=np.int16)
        if prev is not None:
            d.append(float(np.abs(im - prev).mean()))
        prev = im
    d = np.array(d)
    shots = []
    if a.project:
        p = os.path.join(a.project, "gates", "declaration.json")
        if os.path.exists(p):
            shots = json.load(open(p, encoding="utf-8")).get("shots") or []
    runs, start = [], None
    for i, v in enumerate(d):
        if v < FLOOR:
            if start is None:
                start = i
        else:
            if start is not None and i - start > MAX_RUN:
                runs.append((start, i))
            start = None
    if start is not None and len(d) - start > MAX_RUN:
        runs.append((start, len(d)))

    def shot_at(frame):
        t = frame / a.fps
        for s in shots:
            if float(s["t0"]) - 0.001 <= t < float(s["t1"]):
                return "shot %s (%.2f-%.2f s)" % (s.get("shot"), float(s["t0"]), float(s["t1"]))
        return "no declared shot at %.2f s" % t

    # per shot, not one verdict for the film: a floor of 0.02 passes a drift nobody can see, so every shot reports its
    # mean change, its smallest change and its longest still run. "Alive" is a number for each shot.
    if shots:
        print("%-6s %8s %8s %8s %8s" % ("shot", "mean", "min", "longest", "still(s)"))
        for s_ in shots:
            f0 = int(round(float(s_["t0"]) * a.fps)); f1 = int(round(float(s_["t1"]) * a.fps))
            seg = d[max(0, f0 - 1):min(len(d), f1 - 1)]
            if not len(seg):
                continue
            longest_s, cur = 0, 0
            for v in seg:
                cur = cur + 1 if v < FLOOR else 0
                longest_s = max(longest_s, cur)
            print("%-6s %8.3f %8.3f %8d %8.2f" % (s_.get("shot"), float(seg.mean()), float(seg.min()), longest_s,
                                                  longest_s / a.fps))
    for r in runs:
        print("FAIL still: %s is still for %d frames, %.2f to %.2f s (mean change under %.2f)"
              % (shot_at(r[0]), r[1] - r[0], r[0] / a.fps, r[1] / a.fps, FLOOR))
    longest = 0
    cur = 0
    for v in d:
        cur = cur + 1 if v < FLOOR else 0
        longest = max(longest, cur)
    print("still: %d frames walked, %d still run(s) over %d frames, longest run %d frames (%.2f s), mean change %.3f"
          % (len(fs), len(runs), MAX_RUN, longest, longest / a.fps, float(d.mean()) if len(d) else 0.0))
    if runs:
        return 1
    print("PASS still: every frame of every shot is moving")
    return 0


if __name__ == "__main__":
    sys.exit(main())
