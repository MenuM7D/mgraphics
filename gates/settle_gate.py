#!/usr/bin/env python3
"""settle_gate - does every move come to rest?

Baseline: median settle 0.167 s, 97% of events at rest within 0.60 s. The gate
is here to catch the other failure: a film that never stops drifting, so nothing
ever lands and the eye has no beat to rest on.

usage: python3 gates/settle_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    ev = P.events(m)
    st = np.array([P.event_profile(m, t)[1] for t, _, _ in ev])
    g = P.Gate("settle_gate", path)
    med = float(np.median(st)) if len(st) else 0.0
    g.check("median_settle_s", round(med, 3), med <= 0.45, "<= 0.45")
    share = 100 * float(np.mean(st <= 0.60)) if len(st) else 0.0
    g.check("events_settled_within_0.6s_pct", round(share, 1), share >= 80.0, ">= 80%")
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
