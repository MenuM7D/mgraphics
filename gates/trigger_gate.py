#!/usr/bin/env python3
"""Trigger gate: nothing moves before the thing that causes it.

He caught the waveform already riding the voice before the play button was pressed. The rule that
comes out of it: an element may only start moving when its trigger happens, and every trigger here
is a spoken word or a press. This gate samples each declared element from the beat's start to its
trigger and fails if a single sample differs.
"""
import os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project, _motion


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
            print("FAIL TRIGGER: the film animates %d elements and gates/motion.json declares none - "
                  "nothing was measured" % n)
            return 1
    film = d.get("film") or "film.html"
    bad = 0
    reqs, plan = [], []
    for dec in d["decls"]:
        start_t = dec["t0"] + 0.25
        end_t = dec["trigger"] - 0.05
        times = [start_t + (end_t - start_t) * k / 11.0 for k in range(12)] if end_t > start_t else []
        if not times:
            continue
        reqs.append((dec["selector"], times, dec.get("prop", "transform")))
        plan.append((dec, start_t, end_t, times))
    answers = _motion.sample_many(project, film, reqs) if reqs else []
    for (dec, start_t, end_t, times), vals in zip(plan, answers):
        if "missing" in vals:
            print("FAIL beat %s %s: element not in the film" % (dec["beat"], dec["selector"]))
            bad += 1
            continue
        if len(_motion.distinct(vals)) != 1:
            print("FAIL beat %s %s: %d different states between %.2fs and %.2fs, before its trigger (%s at %.2fs)"
                  % (dec["beat"], dec["selector"], len(_motion.distinct(vals)), start_t, end_t,
                     dec.get("trigger_name", "trigger"), dec["trigger"]))
            for t, v in list(zip(times, vals))[:6]:
                print("    %.2fs %s" % (t, v))
            bad += 1
        else:
            print("ok   beat %s %s: still from %.2fs to %.2fs, trigger %s at %.2fs"
                  % (dec["beat"], dec["selector"], start_t, end_t, dec.get("trigger_name", "?"), dec["trigger"]))
    if bad:
        print("\nTRIGGER GATE: FAIL (%d)" % bad)
        return 1
    print("\nTRIGGER GATE: PASS - %d declarations, nothing moves before its trigger" % len(d["decls"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
