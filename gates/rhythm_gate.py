#!/usr/bin/env python3
"""rhythm_gate - is the film cut into beats at the right tempo?

Baseline (reference film, 53.5 s): 15.7 beats per 60 s, mean 3.82 s, shortest
1.30 s, longest 6.97 s. The gate asks for the same shape, not the same count:
enough beats, a mean inside the window, at least one short beat (the tempo
spike), and no beat long enough to lose the room.

usage: python3 gates/rhythm_gate.py <film.mp4>
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film_probe as P


def main(path):
    m = P.measure(path)
    dur = P.M(m)["duration"]
    b = P.beats(m)
    d = [y - x for x, y in b]
    per60 = len(b) / dur * 60.0
    g = P.Gate("rhythm_gate", path)
    g.check("beats_per_60s", round(per60, 1), 12.0 <= per60 <= 17.0, "12..17")
    g.check("mean_beat_s", round(sum(d) / len(d), 2), 3.2 <= sum(d) / len(d) <= 4.2, "3.2..4.2")
    g.check("shortest_beat_s", round(min(d), 2), min(d) <= 1.7, "<= 1.7 (needs one tempo spike)")
    g.check("longest_beat_s", round(max(d), 2), max(d) <= 7.1, "<= 7.1")
    g.note("beats: %s" % [round(x, 2) for x in d])
    g.finish()


if __name__ == "__main__":
    main(P.resolve(sys.argv[1:]))
