#!/usr/bin/env python3
"""audio_breath_gate - does the mix leave room between phrases?

Baseline: 17 gaps >= 0.12 s below -45 dBFS, 6.8% of the runtime, longest 0.32 s.
The gaps are counted inside the speech span only, so a silent tail after the
last word is not scored as a breath.

usage: python3 gates/audio_breath_gate.py <film.mp4>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    dur = P.M(m)["duration"]
    gaps = m["gaps"]
    lens = [b - a for a, b in gaps]
    total = sum(lens)
    g = P.Gate("audio_breath_gate", path)
    g.check("pauses", len(lens), len(lens) >= 10, ">= 10")
    g.check("pauses_of_0.13s_or_more", sum(1 for x in lens if x >= 0.13),
            sum(1 for x in lens if x >= 0.13) >= 8, ">= 8")
    g.check("silent_share_of_film_pct", round(100 * total / dur, 1),
            100 * total / dur >= 5.0, ">= 5.0%")
    longest = max(lens) if lens else 0.0
    g.check("longest_pause_s", round(longest, 2), longest <= 0.45, "<= 0.45 (a pause, not a hole)")
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
