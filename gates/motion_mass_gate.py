#!/usr/bin/env python3
"""motion_mass_gate - how much of the screen actually moves, and how hard.

This is the gate that separates "many small animations" from "a few big ones".
Baseline: 0.318% of the frame changes on an average frame; 79% of beats average
>= 0.20% change; the median visual event peaks at 0.61% of the frame; 13 events
peak above 2.5%. A film made of 16 ms single-element pops has a high event count
and still fails every one of these.

Note on the measure: frame-to-frame change is a proxy for animation mass, not an
object count. A big soft gradient can drift and score, which is why the beat and
event checks are here next to the film-level average.

usage: python3 gates/motion_mass_gate.py <film.mp4>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    fps = float(m["fps"][0])
    ch = m["changed"]
    b = P.beats(m)
    per_beat = [100 * float(ch[int(x * fps):int(y * fps)].mean()) for x, y in b]
    ev = P.events(m)
    peaks = sorted((e[1] for e in ev), reverse=True)
    med = float(np.median(peaks)) if peaks else 0.0
    g = P.Gate("motion_mass_gate", path)
    g.check("mean_changed_pct", round(100 * float(ch.mean()), 3),
            100 * float(ch.mean()) >= 0.25, ">= 0.25% of frame per frame")
    mass_beats = 100 * float(np.mean(np.array(per_beat) >= 0.20))
    g.check("beats_with_mass_pct", round(mass_beats, 1), mass_beats >= 60.0,
            ">= 60% of beats average 0.20% change")
    g.check("median_event_peak_pct", round(100 * med, 3), 100 * med >= 0.35,
            ">= 0.35%")
    big = sum(1 for p in peaks if p >= 0.025)
    g.check("events_over_2.5pct", big, big >= 3, ">= 3 events peaking over 2.5%")
    g.note("per-beat mean change%%: %s" % [round(x, 2) for x in per_beat])
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
