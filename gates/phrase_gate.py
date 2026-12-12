#!/usr/bin/env python3
"""Phrase-coverage gate: a thing a line talks about has to be alive across that line.

He caught the record element sitting still through the start of the line that describes it and only
moving at the very end. The rule: if a beat's line describes something, that thing is in motion for
the phrase, not only at its last cue. This gate samples the declared element across its phrase and
fails if it holds still for the first part of it.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project, _motion

MIN_STATES_WHOLE = 8      # a real motion, not two keyframes
MIN_STATES_HEAD = 3       # and it is moving at the start of the phrase, not only at its end
HEAD = 0.40               # "the start" is the first 40% of the phrase


def main():
    project = _project.path()
    d = _motion.decls(project)
    if not d:
        print("no gates/motion.json in %s - nothing declared, nothing to check" % _project.rel(project))
        return 0
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if not d.get("decls"):
        # a film that animates elements and declares none is not passing, it is unmeasured
        html = os.path.join(project, "film.html")
        n = len(re.findall(r'class="el ', open(html, encoding="utf-8").read())) if os.path.exists(html) else 0
        if n:
            print("FAIL PHRASE: the film animates %d elements and gates/motion.json declares none - "
                  "nothing was measured" % n)
            return 1
    film = d.get("film") or "film.html"
    bad = 0
    FLOOR = 6 / 60.0     # six frames: the window has to open on the word, not later
    # one render for the whole film: every declaration is sampled in the same browser run
    reqs, plan = [], []
    for dec in d["decls"]:
        # the motion window: it opens on the trigger (checked below) and closes when the movement ends
        a = float(dec.get("motion_start", dec["trigger"]))
        b = float(dec.get("motion_end", dec["active_end"]))
        n = 24
        times = [a + (b - a) * k / float(n - 1) for k in range(n)]
        reqs.append((dec["selector"], times, dec.get("prop", "transform")))
        plan.append((dec, a, b, times, n))
    answers = _motion.sample_many(project, film, reqs) if reqs else []
    for (dec, a, b, times, n), vals in zip(plan, answers):
        if "missing" in vals:
            print("FAIL beat %s %s: element not in the film" % (dec["beat"], dec["selector"]))
            bad += 1
            continue
        whole = _motion.distinct(vals)
        head_n = max(3, int(round(n * HEAD)))
        head = _motion.distinct(vals[:head_n])
        # the window must open on the word that brings the element in
        off = abs(a - float(dec["trigger"]))
        if off > FLOOR:
            print("FAIL beat %s %s: the declared window opens %.3fs after its audio trigger (%.3fs at most, six "
                  "frames) - the motion is no longer tied to the word" % (dec["beat"], dec["selector"], off, FLOOR))
            bad += 1
            continue
        # a declaration wider than the motion it covers is a failure, not a pass over a still element
        moved = [i for i in range(1, len(vals)) if vals[i] != vals[i - 1]]
        if moved and moved[-1] < 0.85 * (len(vals) - 1):
            print("FAIL beat %s %s: the motion stops at sample %d of %d - the declaration is wider than the motion "
                  "(%.2fs declared, movement over %.2fs)"
                  % (dec["beat"], dec["selector"], moved[-1] + 1, len(vals), b - a, (moved[-1]) * (b - a) / (n - 1)))
            bad += 1
            continue
        if len(whole) < MIN_STATES_WHOLE or len(head) < MIN_STATES_HEAD:
            print("FAIL beat %s %s: %d states across %.2f-%.2fs, %d of them in the first %.0f%% "
                  "(needs %d and %d) - %s"
                  % (dec["beat"], dec["selector"], len(whole), a, b, len(head), HEAD * 100,
                     MIN_STATES_WHOLE, MIN_STATES_HEAD, dec.get("why", "")))
            bad += 1
        else:
            print("ok   beat %s %s: %d states across %.2f-%.2fs, %d in the first %.0f%%"
                  % (dec["beat"], dec["selector"], len(whole), a, b, len(head), HEAD * 100))
    if bad:
        print("\nPHRASE GATE: FAIL (%d)" % bad)
        return 1
    print("\nPHRASE GATE: PASS - %d declarations move across their phrase" % len(d["decls"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
