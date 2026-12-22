"""GATE flash: no more than three luminance reversals of ten percent in any second.

Photosensitivity is a safety rule, not a taste one. Measured on the rendered frames at 8 samples a second: a reversal
is a change in mean luminance of at least ten percent that turns direction.

    python3 gates/flash_gate.py --project projects/wa_tg_v2
"""
import json
import os
import subprocess
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()
SAMPLES = 8


def mean_luma(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=54:96,format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    import numpy as np
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    return float(a.mean()) if len(a) else 0.0


def main():
    limit = tokens()["limits"]["flashesPerSecond"]
    frames = os.path.join(PROJECT, "frames")
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.isdir(frames) or not os.path.exists(tl):
        print("SKIP flash: this subject has no rendered frames or no timeline, so there is nothing to measure - "
              "not measured rather than passed")
        return 77
    data = json.load(open(tl, encoding="utf-8"))
    total = data.get("total") or sum(data["durs"])
    step = 1.0 / SAMPLES
    series = []
    t = 0.0
    while t < total:
        f = os.path.join(frames, "f%05d.png" % int(round(t * 60)))
        if os.path.exists(f):
            series.append((t, mean_luma(f)))
        t += step
    if len(series) < 8:
        print("FAIL flash: only %d samples measured" % len(series))
        return 1
    fails = []
    dirn = 0
    prev = series[0][1]
    reversals = []
    for t, v in series[1:]:
        d = v - prev
        if abs(d) >= 0.10 * max(prev, 1.0):
            nd = 1 if d > 0 else -1
            if dirn and nd != dirn:
                reversals.append(t)
            dirn = nd
        prev = v
    for i, t in enumerate(reversals):
        n = sum(1 for u in reversals if t <= u < t + 1.0)
        if n > limit:
            fails.append("%d luminance reversals in the second from %.2f s (max %d)" % (n, t, limit))
            break
    for m in fails:
        print("FAIL flash: " + m)
    if fails:
        return 1
    print("PASS flash: %d samples, %d reversals, never over %d in a second" % (len(series), len(reversals), limit))
    return 0


if __name__ == "__main__":
    sys.exit(main())
