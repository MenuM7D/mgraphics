"""GATE subject: every beat must put the real thing on screen.

The reference films show the subject - an app window, a phone with real UI, a photo, a captured frame - and our film
shows type on paper. This gate makes "the subject is on screen" measurable: in every beat's page there must be at least
one raster asset (an <img>, a <video>, or a CSS background-image), it must be visible at the beat's midpoint, and it must
cover at least 15% of the frame.

    python3 gates/subject_gate.py
"""
import json
import os
import re
import subprocess
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
COMP = os.path.join(ROOT, PROJECT, "build", "hf", "compositions")
MIN_COVER = 0.15
NODE = os.path.join(ROOT, "gates", "subject_measure.mjs")


def main():
    out = subprocess.run(["node", NODE, COMP], capture_output=True, text=True, timeout=600, cwd=ROOT)
    if out.returncode != 0:
        raise SystemExit("subject: the measurement failed\n" + out.stderr[-1500:])
    data = json.loads(out.stdout)
    fails = []
    print("beat  raster assets  largest coverage  largest asset")
    for name in sorted(data):
        beat = int(re.search(r"(\d+)", name).group(1))
        rows = data[name]
        if not rows:
            fails.append("beat %d: no raster asset on screen - the beat is type only" % beat)
            print("%3d   %d" % (beat, 0))
            continue
        best = max(rows, key=lambda r: r["cover"])
        print("%3d   %d              %5.1f%%            %s"
              % (beat, len(rows), best["cover"] * 100, best["src"].split("/")[-1][:40]))
        if best["cover"] < MIN_COVER:
            fails.append("beat %d: its largest real asset covers %.1f%% of the frame, needs %.0f%%"
                         % (beat, best["cover"] * 100, MIN_COVER * 100))
    if fails:
        print("\nGATE subject: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE subject: PASS - every beat shows a real asset that carries it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
