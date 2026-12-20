#!/usr/bin/env python3
"""GATE cut-overlap: no cut lands on a frozen frame, and every cut actually changes the picture.

The owner named the defect on the object test: a delay between the speech and the picture, and cuts that do not read
as smooth. Part of that is timing (a cut that lands late in its line), and part of it is the frame itself: a shot that
has already stopped moving when the next one arrives reads as a pop, because the eye is given a still, then a jump.
This gate measures the two frames either side of every cut.

    python3 gates/cut_overlap_gate.py --frames /tmp/f60 --fps 60 --cuts 2.58,7.05,10.15
    python3 gates/cut_overlap_gate.py --project projects/wa_tg_full --frames build/frames --fps 60

What it measures, on 135x240 grey (a frame reduced to what the eye integrates, so a 1 px shimmer cannot pass as motion):

  * motion on the outgoing side: the largest frame-to-frame change over the 3 frames that end at the cut,
    not counting the cut frame itself (the cut is supposed to change the picture; the shot before it is not);
  * motion on the incoming side: the same over the 3 frames that start at the cut;
  * the cut itself: the change across the cut frame, against the film's own p90 frame-to-frame change.

FAIL  a side is frozen: its largest change over those 3 frames is under FROZEN (0.02 grey levels) - a duplicate frame
      at the cut. That is the pop, measured.
FAIL  the cut does not change the picture: the change across the cut is below the film's p90 change.
WARN  a side is quiet: its mean change is under half the film's median change. Not a failure - a slow shot is legal -
      but it is printed with its number, because a quiet side next to a cut is what the eye reads as the delay.

Every line says how many frames and cuts it looked at. A pass over no cuts is a failure, not a pass.
"""
import argparse, glob, json, os, subprocess, sys
import numpy as np

FROZEN = 0.02
WINDOW = 3
SIZE = (135, 240)


def frames_from_dir(d):
    fs = sorted(glob.glob(os.path.join(d, "*.png")))
    if not fs:
        raise SystemExit("cut_overlap: no PNG frames in %s" % d)
    from PIL import Image
    return [np.asarray(Image.open(f).convert("L").resize(SIZE), dtype=np.int16) for f in fs]


def frames_from_video(path):
    w, h = SIZE
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=%d:%d,format=gray" % (w, h),
                          "-f", "rawvideo", "-"], check=True, capture_output=True).stdout
    n = len(raw) // (w * h)
    return [np.frombuffer(raw[i * w * h:(i + 1) * w * h], dtype=np.uint8).reshape(h, w).astype(np.int16) for i in range(n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames")
    ap.add_argument("--video")
    ap.add_argument("--fps", type=float, default=60.0)
    ap.add_argument("--cuts", help="comma separated seconds; else read from the project's declaration")
    ap.add_argument("--project")
    a = ap.parse_args()
    fr = frames_from_dir(a.frames) if a.frames else frames_from_video(a.video) if a.video else None
    if fr is None:
        raise SystemExit("cut_overlap: give --frames DIR or --video FILE")
    if len(fr) < WINDOW * 2 + 2:
        raise SystemExit("cut_overlap: %d frames is not enough to measure a cut" % len(fr))
    d = np.array([float(np.abs(fr[i] - fr[i - 1]).mean()) for i in range(1, len(fr))])
    cuts = []
    if a.cuts:
        cuts = [float(x) for x in a.cuts.split(",") if x.strip()]
    elif a.project:
        decl = json.load(open(os.path.join(a.project, "gates", "declaration.json"), encoding="utf-8"))
        cuts = [float(s["t0"]) for s in decl["shots"][1:]]
    if not cuts:
        print("FAIL cut-overlap: no cuts to measure (a pass over nothing is not a pass)")
        return 1
    idx = [i for i in (int(round(c * a.fps)) for c in cuts) if WINDOW <= i <= len(fr) - WINDOW - 1]
    if not idx:
        print("FAIL cut-overlap: none of the %d cuts lands inside the %d frames" % (len(cuts), len(fr)))
        return 1
    cuts = [c for c in cuts if WINDOW <= int(round(c * a.fps)) <= len(fr) - WINDOW - 1]
    body = d.copy()
    for i in idx:
        body[max(0, i - WINDOW):i + WINDOW] = np.nan
    med = float(np.nanmedian(body))
    p90 = float(np.nanpercentile(body, 90))
    quiet = med / 2.0
    fails, warns = [], []
    for c, i in zip(cuts, idx):
        out_side = d[i - WINDOW:i - 1]   # changes into frames i-2 and i-1: the shot before the cut, not the cut
        in_side = d[i:i + WINDOW]
        cut_delta = d[i - 1] if i >= 1 else 0.0
        if float(np.max(out_side)) < FROZEN:
            fails.append("cut %.2f s (frame %d): the outgoing side is FROZEN - max change %.3f over %d frames"
                         % (c, i, float(np.max(out_side)), WINDOW))
        if float(np.max(in_side)) < FROZEN:
            fails.append("cut %.2f s (frame %d): the incoming side is FROZEN - max change %.3f over %d frames"
                         % (c, i, float(np.max(in_side)), WINDOW))
        if cut_delta < p90:
            fails.append("cut %.2f s (frame %d): the cut barely changes the picture - %.3f across it, the film's own p90 is %.3f"
                         % (c, i, cut_delta, p90))
        if float(np.mean(out_side)) < quiet:
            warns.append("cut %.2f s: outgoing side quiet (mean %.3f, half the film median is %.3f)"
                         % (c, float(np.mean(out_side)), quiet))
        if float(np.mean(in_side)) < quiet:
            warns.append("cut %.2f s: incoming side quiet (mean %.3f, half the film median is %.3f)"
                         % (c, float(np.mean(in_side)), quiet))
    for w in warns:
        print("WARN cut-overlap: " + w)
    for f in fails:
        print("FAIL cut-overlap: " + f)
    print("cut-overlap: %d cuts checked, %d frames compared (%d per side), film median change %.3f, p90 %.3f"
          % (len(idx), len(fr), WINDOW, med, p90))
    if fails:
        return 1
    print("PASS cut-overlap: no frozen side, every cut changes the picture")
    return 0


if __name__ == "__main__":
    sys.exit(main())
