#!/usr/bin/env python3
"""entrance_choreography_gate - is an entrance an animation or a pop?

Measures how long each visual event stays active (the window around its peak
where change stays above 20% of that peak). Baseline: median 0.200 s, 92% of
events active for >= 0.08 s. A one-frame pop reads as 0.03-0.07 s at 30 fps.

Limit: a compressed mp4 gives change per frame, not the easing curve. The
active-window length is the honest stand-in for "does this move or does it
appear". Easing shape itself cannot be recovered from the encode; a project that
renders from a timeline should also assert the curve (cubic-bezier, no linear)
against the timeline JSON in the source stage.

usage: python3 gates/entrance_choreography_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    ev = P.events(m)
    act = np.array([P.event_profile(m, t)[0] for t, _, _ in ev])
    g = P.Gate("entrance_choreography_gate", path)
    med = float(np.median(act)) if len(act) else 0.0
    g.check("median_event_active_s", round(med, 3), med >= 0.13, ">= 0.13")
    share = 100 * float(np.mean(act >= 0.08)) if len(act) else 0.0
    g.check("events_active_over_80ms_pct", round(share, 1), share >= 75.0, ">= 75%")
    g.note("active seconds per event: %s" % [round(x, 2) for x in act[:20]])
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
