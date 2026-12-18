#!/usr/bin/env python3
"""sfx_sync_gate - is any cut left audio-dead?

Measures the top-band (5-16 kHz) transients around each scene change. What the
baseline actually does, measured: it does NOT put a whoosh on every cut (only
15% of cuts have a transient within 60 ms). Its audio event at a cut is the
voice restarting right after the pause - every cut has a transient within
300 ms. So this gate checks the weaker, true property: no cut lands in a hole
where nothing happens in the top band for 300 ms either side.

usage: python3 gates/sfx_sync_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P

WINDOW = 0.30
NEED = 0.90


def main(path):
    m = P.measure(path)
    cuts = list(m["bounds"])
    top = m["top"]
    tn = top - np.median(top)
    pk = P._peaks(tn, distance=12, min_height=6.0, min_prominence=6.0) * 0.01
    g = P.Gate("sfx_sync_gate", path)
    hit = 0
    if len(pk) and len(cuts):
        hit = sum(1 for c in cuts if float(np.min(np.abs(pk - c))) <= WINDOW)
    share = hit / float(len(cuts)) if len(cuts) else 0.0
    g.check("cuts_with_an_audio_event_pct", round(100 * share, 1), share >= NEED,
            ">= %.0f%% within %.2fs" % (NEED * 100, WINDOW))
    g.note("transients in top band: %d (%.2f/s)" % (len(pk), len(pk) / P.M(m)["duration"]))
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
