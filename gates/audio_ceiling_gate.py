#!/usr/bin/env python3
"""audio_ceiling_gate - loudness, true peak and dynamic range of the master.

Baseline: -14.1 LUFS integrated, true peak -0.5 dBFS, LRA 2.1 LU. The peak is
the check that matters: a film that lands at -3.3 dBFS has 2.8 dB less transient
than everything around it in a feed, even at the same integrated loudness.

usage: python3 gates/audio_ceiling_gate.py <film.mp4>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    l = P.loud(m)
    g = P.Gate("audio_ceiling_gate", path)
    i = l.get("integrated_lufs")
    pk = l.get("true_peak_dbfs")
    lra = l.get("lra_lu")
    g.check("integrated_lufs", i, i is not None and abs(i + 14.0) <= 0.8, "-14.0 +/- 0.8")
    g.check("true_peak_dbfs", pk, pk is not None and -1.5 <= pk <= -0.3, "-1.5 .. -0.3")
    g.check("lra_lu", lra, lra is not None and lra >= 1.8, ">= 1.8")
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
