"""GATE seek-purity: a frame is a pure function of time.

Renders sampled frames of every scene twice - once ascending, once descending - and compares the pixel hashes. If the
timeline carries state, the same time reached from a different direction gives a different frame, and every later fix
becomes unreliable. Cheapest gate in the set, and it catches the most.

    python3 gates/seek_gate.py [--project DIR] [--samples N]
"""
import json
import os
import subprocess
import sys

from PIL import Image, ImageChops

import _project

PROJECT = _project.path()
COMP = os.path.join(PROJECT, "build", "hf", "compositions")


def main(argv):
    samples = 5
    if "--samples" in argv:
        samples = int(argv[argv.index("--samples") + 1])
    if not os.path.isdir(COMP):
        print("GATE seek-purity: FAIL - no compositions at %s (build the project first)" % _project.rel(COMP))
        return 1
    r = subprocess.run(["node", os.path.join(_project.ROOT, "gates", "seek_measure.mjs"), COMP, str(samples)],
                       capture_output=True, text=True, timeout=600, cwd=_project.ROOT)
    if r.returncode != 0:
        print("GATE seek-purity: FAIL - the measure failed:\n%s" % (r.stderr or r.stdout)[-800:])
        return 1
    data = json.loads(r.stdout)
    # A frame reached twice is compared as pixels, not as a hash: sub-pixel anti-aliasing can move one pixel by one
    # level and that is not a state bug. Anything above TOL pixels of difference is.
    TOL = int(os.environ.get("SEEK_TOL_PX", "60"))
    fails = []
    total = 0
    print("scene         samples  worst pixel diff  verdict")
    for scene, rows in sorted(data.items()):
        worst = 0
        for x in rows:
            total += 1
            a = Image.open(x["asc"]).convert("RGB")
            b = Image.open(x["desc"]).convert("RGB")
            d = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 8 else 0)
            n = sum(1 for px in d.getdata() if px)
            worst = max(worst, n)
            if n > TOL:
                fails.append("%s at t=%.2fs: %d pixels differ by direction (tolerance %d)"
                             % (scene, x["t"], n, TOL))
        print("%-13s %-8d %-17d %s" % (scene, len(rows), worst, "ok" if worst <= TOL else "FAIL"))
    if fails:
        print("\nGATE seek-purity: FAIL - %d of %d frame(s) depend on the order they were reached in" % (len(fails), total))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE seek-purity: PASS - %d frames measured, every one the same in both directions "
          "(within %d px of anti-aliasing)" % (total, TOL))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
