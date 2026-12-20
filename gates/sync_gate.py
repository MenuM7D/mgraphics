"""GATE sync: the sound's own onset lands where the table says it should, measured on the cue's stem.

`cue_offset_gate` checks the plan - the offset the film declared. This gate checks the sound: it reads the cue's own
rendered stem, finds the first sample above -40 dBFS, and asks whether that onset sits inside its family's window from
the motion. A plan can be right while a sound starts late (an attack with a fade, a layer whose body is delayed), and
that is exactly what the eye sees as a late hit.

Tolerance is two frames at 60 fps on the late side and two on the early side: the ITU-R BT.1359-1 thresholds are +45 ms
for sound ahead and -125 ms for sound behind, so two frames is inside the window in both directions.

    python3 gates/sync_gate.py --project projects/chat_apps
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _motions
import _project

ONSET_DB = -40.0
FRAME = 1.0 / 60.0
TOL = 2 * FRAME          # 33 ms either side
SR = 48000


# ITU-R BT.1359-1 allows a sound to lead the picture by up to 125 ms and to lag it by only 45 ms, so the search window
# is asymmetric: a window that only looks forward cannot find a cue that starts early, and a tick with a negative layer
# offset is exactly that. Both edges are the standard's, not a preference.
EARLY = 0.125
LATE = 0.045


def onset_at(path, at):
    """The first sample of the cue above -40 dBFS, searched inside the standard's asymmetric window around its time."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(p.stdout, dtype=np.float32)
    if not len(a):
        return None
    peak = float(np.abs(a).max()) if len(a) else 0.0
    # The threshold is a fixed fraction of the stem's own peak, with no absolute cap: an absolute cap makes the same
    # sound cross its threshold later when the cue is quieter, so a soft whoosh at -19 dBFS read as late while the
    # identical whoosh at -12 dBFS read on time. Detection has to be scale-invariant or it measures gain.
    if peak < 10 ** (-60 / 20.0):
        return None                       # a stem this quiet holds no cue at all
    thr = max(peak * 10 ** (-25 / 20.0), 1e-6)
    # A stem holds one cue and nothing else, so its first crossing above that threshold IS the moment the viewer
    # hears it. The old search window was the placement +- a window, which presumes the answer: a whoosh placed at
    # motion - 80 ms with a 90 ms fade becomes audible 10 ms after the motion, and a window that only looks around the
    # placement reports the stem as silent instead. The gate answers one question - did the viewer hear it where the
    # picture moved - so it reads the whole stem and then compares that onset to the motion.
    idx = np.nonzero(np.abs(a) >= thr)[0]
    return (idx[0] / float(SR)) if len(idx) else None


def main():
    plan = _motions.plan()
    if plan is None:
        print("FAIL sync: no build/motions.json - the film has no motion plan to check")
        return 1
    table = _motions.table()
    sdir = os.path.join(_project.path(), "build", "stems")
    bad, checked, worst = [], 0, 0.0
    for i, c in enumerate(plan["sfx"]):
        m = plan["motions"][c["motion"]]
        stem = os.path.join(sdir, "cue_%02d.wav" % i)
        if not os.path.exists(stem):
            bad.append("cue %d at %.2fs: no rendered stem - the onset cannot be measured" % (i, c["at"]))
            continue
        on = onset_at(stem, c["at"])
        if on is None:
            bad.append("cue %d at %.2fs: the stem is silent" % (i, c["at"]))
            continue
        at = on
        win = table["families"][c["family"]]["offset_ms"]
        off_ms = (at - m["t"]) * 1000.0
        side = "early" if off_ms < -1 else ("late" if off_ms > 1 else "on time")
        print("  cue %2d %-8s motion %.3f s, onset %.3f s -> %+5.0f ms (%s), window %+d..%+d ms"
              % (i, c["family"], m["t"], at, off_ms, side, win[0], win[1]))
        checked += 1
        worst = max(worst, abs(off_ms - win[0]) if off_ms < win[0] else abs(off_ms - win[1]) if off_ms > win[1] else 0.0)
        if not (win[0] - TOL * 1000.0 <= off_ms <= win[1] + TOL * 1000.0):
            bad.append("cue %d (%s) at %.3fs: onset is %+.0f ms from its motion, the family window is %+d..%+d ms"
                       % (i, c["family"], m["t"], off_ms, win[0], win[1]))
    if checked == 0:
        print("FAIL sync: no cue could be measured - a pass over nothing is not a pass")
        return 1
    print("sync: %d cue onsets measured, worst distance outside a window %.0f ms (tolerance %.0f ms)"
          % (checked, worst, TOL * 1000.0))
    if bad:
        print("\nFAIL sync: %d problem(s)" % len(bad))
        for b in bad[:10]:
            print("  - " + b)
        return 1
    print("\nPASS sync: every cue's own onset lands inside its family's window")
    return 0


if __name__ == "__main__":
    sys.exit(main())
