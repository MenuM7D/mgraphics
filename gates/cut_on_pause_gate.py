#!/usr/bin/env python3
"""cut_on_pause_gate - do the cuts land in the voice's pauses?

Baseline: 9 of 13 cuts (69%) land within 0.35 s of a silence gap of >= 0.13 s;
the 4 that do not are deliberate interruptions inside a sentence. A film whose
voiceover never pauses cannot pass this, which is the point: the cut has to have
somewhere to breathe.

usage: python3 gates/cut_on_pause_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P

WINDOW = 0.35
MIN_GAP = 0.13
NEED = 0.60


def main(path):
    m = P.measure(path)
    cuts = list(m["bounds"])
    gaps = m["gaps"]
    g = P.Gate("cut_on_pause_gate", path)
    if not len(cuts):
        g.check("cuts", 0, False, ">= 6")
        g.finish()
    long_gaps = [i for i in range(len(gaps)) if gaps[i][1] - gaps[i][0] >= MIN_GAP]
    starts = np.array([gaps[i][0] for i in long_gaps]) if long_gaps else np.zeros(0)
    g.check("pauses_found", len(long_gaps), len(long_gaps) >= 6, ">= 6 gaps of >= %.2fs" % MIN_GAP)
    if len(starts):
        offs = [float(np.min(np.abs(starts - c))) for c in cuts]
        hit = sum(1 for o in offs if o <= WINDOW)
        g.note("cut offsets (s): %s" % [round(c - starts[int(np.argmin(np.abs(starts - c)))], 2) for c in cuts])
    else:
        hit = 0
    share = hit / float(len(cuts))
    g.check("cuts_on_a_pause", round(share * 100, 1), share >= NEED,
            ">= %.0f%% within %.2fs of a pause" % (NEED * 100, WINDOW))
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
