#!/usr/bin/env python3
"""GATE vertical balance: a beat uses the frame the way the reference does, bottom third included.

The owner rejected a build whose bottom quarter stood empty in every beat. The measurement has to come from the
reference film, not from a number that sounds reasonable: the reference itself keeps a quiet band under the caption
(its captions sit at 70-79% of the height), so an absolute "the bottom third must carry ink" rule would fail the film
the owner pointed at as the standard. What is measured here is how much of the frame's ink lands in the bottom third,
beat by beat, against the reference's own value for that beat.

    python3 gates/vertical_balance_gate.py --project projects/gpt63_astra
    python3 gates/vertical_balance_gate.py --video film.mp4 --beats 14
"""
import array
import glob
import json
import os
import subprocess
import sys

W, H, FPS = 108, 192, 5
BOTTOM = (0.66, 1.0)
# the reference film (gpt63_astra-f85a393e, 103.4 s, 1080x1920) measured with this same reader: the share of the frame's
# ink that lands in the bottom third, per beat, at 5 samples a second over the beat
REF_BOTTOM = [0.1691, 0.1608, 0.2503, 0.1962, 0.1556, 0.2522, 0.3177, 0.2744,
              0.2264, 0.1465, 0.4583, 0.1475, 0.1178, 0.2598]
# The reference's own within-beat spread of this number is a standard deviation of 0.082 at the median of its 14 beats,
# so the tolerance is half of that: a beat may read a little emptier than the reference because the samples moved, and
# no more. The empty-bottom build this gate exists for reads 0.00-0.05 where the reference reads 0.12-0.46.
TOL = 0.040


def beats_of(mp4, count, acts=None):
    """the film's own beats: a delivered film carries them in its acts, a project in build/timeline.json.

    Equal windows are not beats: the reference's beats run 2.7 s to 11.5 s, and measuring one beat's window across two
    of them would compare the reference with itself and call it a failure."""
    if acts and os.path.exists(acts):
        d = json.load(open(acts, encoding="utf-8"))
        rows = d.get("acts") if isinstance(d, dict) else d
        if rows:
            return [(float(a["start"]), float(a["end"])) for a in rows]
    p = os.path.join(os.path.dirname(mp4), "build", "timeline.json")
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        out = [(s, s + du) for s, du in zip(d.get("starts", []), d.get("durs", []))]
        if out:
            return out
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                       capture_output=True, text=True)
    total = float(r.stdout.strip() or 0)
    if count and total:
        step = total / count
        return [(i * step, (i + 1) * step) for i in range(count)]
    return [(0.0, total)]


def frames(mp4, t0, t1):
    cmd = ["ffmpeg", "-v", "error", "-ss", "%.3f" % t0, "-to", "%.3f" % t1, "-i", mp4,
           "-vf", "fps=%d,scale=%d:%d,format=gray" % (FPS, W, H), "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        yield buf
    p.wait()


def bottom_share(buf):
    """ink is anything that stands away from the frame's own background, so a cream ground is not ink"""
    import statistics
    vals = list(buf)
    med = statistics.median(vals)
    y0 = int(BOTTOM[0] * H)
    ink_all = ink_bot = 0
    for y in range(H):
        row = vals[y * W:(y + 1) * W]
        c = sum(1 for v in row if abs(v - med) > 26)
        ink_all += c
        if y >= y0:
            ink_bot += c
    return (ink_bot / float(ink_all)) if ink_all else 0.0


def main():
    argv = sys.argv[1:]
    video = None
    if "--video" in argv:
        video = argv[argv.index("--video") + 1]
    else:
        proj = argv[argv.index("--project") + 1] if "--project" in argv else "."
        mp4s = sorted(glob.glob(os.path.join(proj, "*.mp4"))) + sorted(glob.glob(os.path.join(proj, "out", "*.mp4")))
        if not mp4s:
            print("SKIP vertical-balance: no delivered film to measure")
            return 77
        video = max(mp4s, key=os.path.getmtime)
    count = len(REF_BOTTOM)
    acts = argv[argv.index("--acts") + 1] if "--acts" in argv else None
    # no default acts file: a gate that reaches into projects/ for its beats measures whatever film that project
    # happens to be, on whatever subject it was handed. The beats come from the film under test, or from --acts.
    bad = []
    print("measured on %s: the bottom third's share of the frame's ink, against the reference's own" % os.path.basename(video))
    for i, (t0, t1) in enumerate(beats_of(video, count, acts)[:count]):
        shares = [bottom_share(b) for b in frames(video, t0, t1)]
        if not shares:
            bad.append("beat %d: no frames decoded" % (i + 1))
            continue
        got = sum(shares) / len(shares)
        ref = REF_BOTTOM[i]
        flag = ""
        if got < ref - TOL:
            flag = "  <-- emptier than the reference"
            bad.append("beat %d (%.1f-%.1fs): %.3f of the ink in the bottom third, the reference has %.3f (allowed "
                       "%.3f below)" % (i + 1, t0, t1, got, ref, TOL))
        print("  beat %2d  %6.2f-%6.2fs  %.3f  reference %.3f%s" % (i + 1, t0, t1, got, ref, flag))
    if bad:
        print("\nGATE vertical-balance: FAIL - %d beat(s) leave the bottom of the frame emptier than the reference"
              % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("\nGATE vertical-balance: PASS - every beat fills the frame the way the reference fills it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
