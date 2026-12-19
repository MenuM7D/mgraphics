"""GATE movers: never more than two things moving at once, never more than four motion events in a second.

The eye can follow two movers; a third turns the frame into noise. The film declares its motions in
build/motions.json, so the count is read, not guessed.

    python3 gates/movers_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()


def main():
    lim = tokens()["limits"]
    p = os.path.join(PROJECT, "build", "motions.json")
    if not os.path.exists(p):
        print("FAIL movers: no build/motions.json - the film declares no motions")
        return 1
    m = json.load(open(p, encoding="utf-8"))
    motions = m.get("motions") or m if isinstance(m, list) else m.get("motions", [])
    times = sorted(float(x["t"]) for x in motions)
    if not times:
        print("FAIL movers: the motion table is empty")
        return 1
    fails = []
    # how many motions overlap at any moment: a motion is assumed to run for its own duration, or 0.4 s if none is given
    spans = []
    for x in motions:
        t = float(x["t"])
        dur = float(x.get("dur") or 0.4)
        spans.append((t, t + dur))
    peak, at = 0, 0.0
    for t, _ in spans:
        n = sum(1 for a, b in spans if a <= t < b)
        if n > peak:
            peak, at = n, t
    if peak > lim["moversMax"]:
        fails.append("%d movers at once at %.2f s (max %d)" % (peak, at, lim["moversMax"]))
    # events in any one-second window
    for i, t in enumerate(times):
        n = sum(1 for u in times if t <= u < t + 1.0)
        if n > lim["eventsPerSecond"]:
            fails.append("%d motion events in the second from %.2f s (max %d)" % (n, t, lim["eventsPerSecond"]))
            break
    for f in fails:
        print("FAIL movers: " + f)
    if fails:
        return 1
    print("PASS movers: %d motions, at most %d at once, at most %d per second"
          % (len(times), peak, lim["eventsPerSecond"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
