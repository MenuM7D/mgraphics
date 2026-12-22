"""GATE motion rate: the film moves at 60 frames per second, not at 24 held inside a 60 fps file.

ffprobe cannot tell the difference: a clip whose motion was authored at 24 and saved into a 60 fps container reports
60/1 and looks correct to every metadata check. A viewer sees it immediately - the movement stutters. The test is
arithmetic on the frames themselves: in a region that is genuinely moving, consecutive frames must differ from each
other. If the same picture is repeated for two or three frames before it changes, the motion is being held at 24.

The region is the film's own moving element, declared in <project>/gates/motion_rate.json:

    {"region": {"x": 72, "y": 1180, "w": 936, "h": 40}, "why": "the accent sweep crosses every object"}

    python3 gates/motion_rate_gate.py --project projects/shopping3
"""
import json
import os
import sys

import _frames
import _project

PROJECT = _project.path()
MIN_RATE = 50.0      # of 60 frames a second, at least 50 must show a new picture in the moving region
EPS = 8              # a pixel that moved by more than this counts as changed
MIN_PIXELS = 6       # a 4 px rule moving 3 px changes about a dozen pixels: that is still a new picture


def main():
    decl = os.path.join(PROJECT, "gates", "motion_rate.json")
    if not os.path.exists(decl):
        print("FAIL motion-rate: no gates/motion_rate.json - the gate does not know where this film moves")
        return 1
    d = json.load(open(decl, encoding="utf-8"))
    r = d["region"]
    # the delivered file is the thing the viewer sees, so it is the thing measured: decode it at its own frame rate
    import glob
    import subprocess
    import numpy as np
    mp4s = sorted(glob.glob(os.path.join(PROJECT, "*.mp4")) + glob.glob(os.path.join(PROJECT, "out", "*.mp4")))
    if not mp4s:
        print("FAIL motion-rate: no mp4 in the project - nothing has been delivered to measure")
        return 1
    # the file that ships: a project that keeps its master in out/ is measured there, and the review encode that
    # sits next to it is not the film
    master = os.path.join(PROJECT, "out", "master.mp4")
    mp4 = master if os.path.exists(master) else mp4s[-1]
    # full resolution, streamed: a 3 px move of a 4 px rule is a real change at 1080 wide and invisible at 270.
    # Only the previous frame is kept in memory, so the whole film costs two frames of RAM.
    w, h = 1080, 1920
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mp4, "-vf", "crop=%d:%d:%d:%d,format=gray"
                             % (r["w"], r["h"], r["x"], r["y"]), "-f", "rawvideo", "-"],
                            stdout=subprocess.PIPE)
    size = r["w"] * r["h"]
    prev, changes, total = None, 0, 0
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        cur = np.frombuffer(buf, dtype=np.uint8).astype(np.int16)
        if prev is not None:
            total += 1
            if (np.abs(cur - prev) > EPS).sum() >= MIN_PIXELS:
                changes += 1
        prev = cur
    proc.wait()
    n = total + 1
    if n < 30:
        print("FAIL motion-rate: %d frames decoded from %s" % (n, os.path.basename(mp4)))
        return 1
    print("measured on %s: %d frames" % (os.path.basename(mp4), n))
    if total == 0:
        print("FAIL motion-rate: no frame pairs")
        return 1
    rate = changes / total * 60.0
    print("region %dx%d at %d,%d (%s)" % (r["w"], r["h"], r["x"], r["y"], d.get("why", "")))
    print("frame pairs %d, changed %d -> %.1f distinct pictures per second" % (total, changes, rate))
    if rate < MIN_RATE:
        print("FAIL motion-rate: %.1f/60 - the motion is held, not 60 fps (a 24 fps hold reads as %.0f)" % (rate, rate))
        return 1
    print("PASS motion-rate: the film changes picture %.1f times a second in its moving region" % rate)
    return 0


if __name__ == "__main__":
    sys.exit(main())
