#!/usr/bin/env python3
"""Trigger gate: nothing moves before the thing that causes it.

He caught the waveform already riding the voice before the play button was pressed. The rule that
comes out of it: an element may only start moving when its trigger happens, and every trigger here
is a spoken word or a press. This gate samples each declared element from the beat's start to its
trigger and fails if a single sample differs.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project, _motion


def main():
    project = _project.path()
    d = _motion.decls(project)
    if not d:
        print("no gates/motion.json in %s - nothing declared, nothing to check" % _project.rel(project))
        return 0
    film = d["film"]
    bad = 0
    for dec in d["decls"]:
        start = dec["t0"] + 0.25
        end = dec["trigger"] - 0.05
        times = [start + (end - start) * k / 11.0 for k in range(12)] if end > start else []
        if not times:
            continue
        vals = _motion.sample(project, film, dec["selector"], times)
        if "missing" in vals:
            print("FAIL beat %s %s: element not in the film" % (dec["beat"], dec["selector"]))
            bad += 1
            continue
        if len(_motion.distinct(vals)) != 1:
            print("FAIL beat %s %s: %d different states between %.2fs and %.2fs, before its trigger (%s at %.2fs)"
                  % (dec["beat"], dec["selector"], len(_motion.distinct(vals)), start, end,
                     dec.get("trigger_name", "trigger"), dec["trigger"]))
            for t, v in list(zip(times, vals))[:6]:
                print("    %.2fs %s" % (t, v))
            bad += 1
        else:
            print("ok   beat %s %s: still from %.2fs to %.2fs, trigger %s at %.2fs"
                  % (dec["beat"], dec["selector"], start, end, dec.get("trigger_name", "?"), dec["trigger"]))
    if bad:
        print("\nTRIGGER GATE: FAIL (%d)" % bad)
        return 1
    print("\nTRIGGER GATE: PASS - %d declarations, nothing moves before its trigger" % len(d["decls"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
