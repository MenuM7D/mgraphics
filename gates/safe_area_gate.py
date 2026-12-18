#!/usr/bin/env python3
"""safe_area_gate - is the bottom of the frame kept clear?

Baseline: the lowest text in the reference never goes below 57.5% of frame
height; the bottom ~38% is empty for platform UI. The gate allows text down to
70% of height and nothing below 72% - a caption parked at 73-75% sits where a
feed's own caption and buttons land.

usage: python3 gates/safe_area_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    h = float(m["text_wh"][1])
    bot = m["text_bot"][:, 0]
    bot = bot[bot >= 0] / h
    g = P.Gate("safe_area_gate", path)
    if not len(bot):
        g.check("text_found", 0, False, "text must be measurable")
        g.finish()
    share = 100 * float(np.mean(bot <= 0.70))
    g.check("frames_with_text_above_70pct", round(share, 1), share >= 99.0, ">= 99%")
    g.check("lowest_text_pct_of_height", round(100 * float(bot.max()), 1),
            100 * float(bot.max()) <= 72.0, "<= 72%")
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
