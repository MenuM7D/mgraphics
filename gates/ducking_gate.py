#!/usr/bin/env python3
"""ducking_gate - does the bed get out of the way in the pauses?

Compares the 30-160 Hz band (where a music bed lives) inside the silence gaps
with its level during speech. Baseline: 37.4 dB drop (speech 16.0 dB, gaps
-21.3 dB). A film with no gaps at all cannot show a drop, so it fails: an
unducked bed is exactly what removes the pauses in the first place.

usage: python3 gates/ducking_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P

NEED_DROP_DB = 12.0


def main(path):
    m = P.measure(path)
    gaps = m["gaps"]
    db, low = m["db"], m["low"]
    g = P.Gate("ducking_gate", path)
    ingap = np.zeros(len(db), bool)
    for a, b in gaps:
        ingap[int(a * 100):int(b * 100)] = True
    speech = (~ingap) & (db > -35)
    if not ingap.any():
        g.check("pauses_to_duck_into", 0, False, ">= 1 pause")
        g.finish()
    drop = float(low[speech].mean() - low[ingap].mean())
    g.check("low_band_drop_in_pauses_db", round(drop, 1), drop >= NEED_DROP_DB,
            ">= %.0f dB" % NEED_DROP_DB)
    g.note("speech low %.1f dB, pause low %.1f dB" % (low[speech].mean(), low[ingap].mean()))
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
