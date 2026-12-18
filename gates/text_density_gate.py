#!/usr/bin/env python3
"""text_density_gate - how much type is on screen at once.

Baseline: 4.10 text bands per frame on average, widest band 3 words median (6
max), never more than 8. A frame carrying a headline, a caption and six card
labels at the same time reads as a document, not a film.

Note: the accent-word check is reported as a NOTE, not a pass/fail. Saturation
inside a text band depends on the brand palette (our warm background tints the
band), so a fixed threshold here would measure the palette, not the design.

usage: python3 gates/text_density_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    n_all = m["text_n_all"]
    words = m["text_words"][:, 0]
    g = P.Gate("text_density_gate", path)
    mean_bands = float(n_all.mean())
    g.check("mean_text_bands_per_frame", round(mean_bands, 2), mean_bands <= 4.5, "<= 4.5")
    share = 100 * float(np.mean(words <= 8))
    g.check("frames_with_widest_band_under_9_words_pct", round(share, 1), share >= 90.0, ">= 90%")
    g.check("max_words_in_one_band", int(words.max()), int(words.max()) <= 12, "<= 12")
    g.note("accent share inside text bands: mean %.1f%%" % (100 * float(m["accent_text"].mean())))
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
