"""GATE shot-enter: no shot may hold an empty middle.

The Plus/Pro/Business shot held a bare headline on an empty background for 3.5 s: its card was anchored to a word
deep inside the beat, so it entered at 35.58 s while the shot opened at 31.68 s. A headline with a delayed body
reads as a dead frame, and the density measurement catches it as one long dead run rather than as many small ones.

The rule: every beat's stage object enters within SHOT_ENTER of the beat's own start. The check reads the film's own
BEATS table - the same list the renderer draws from - so a shot cannot pass here and enter late on the frames.
"""
import json
import os
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
SHOT_ENTER = 0.35       # seconds after the shot opens that its object has to be on screen


def _film():
    p = os.path.join(ROOT, PROJECT, "gates", "motion.json")
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8")).get("film") or "film.html"
        except Exception:
            pass
    return "film.html"


def main():
    src = open(os.path.join(ROOT, PROJECT, _film()), encoding="utf-8").read()
    i = src.index("const BEATS = ")
    beats = json.loads(src[i + len("const BEATS = "):src.index(";\nconst WORDS", i)])
    print("beat  shot      enters    empty middle")
    fails = []
    for k, b in enumerate(beats, 1):
        t0, t1 = float(b["t0"]), float(b["t1"])
        roles = [float(t) for t in (b.get("roles") or {}).values()]
        if not roles:
            print("%3d  %6.2f    -         the whole shot (no stage object declared)" % (k, t0))
            fails.append("beat %d: no stage object - the shot is a headline on an empty background" % k)
            continue
        enter = min(roles)
        empty = enter - t0
        print("%3d  %6.2f  %8.2f    %+.2f s%s" % (k, t0, enter, empty, "" if empty <= SHOT_ENTER + 1e-6 else "   <-- FAIL"))
        if empty > SHOT_ENTER + 1e-6:
            fails.append("beat %d: the object enters %.2f s after the shot opens (enter %.2f s, shot %.2f s, "
                         "limit %.2f s) - the middle is empty" % (k, empty, enter, t0, t0 + SHOT_ENTER))
    if fails:
        print("\nGATE shot-enter: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE shot-enter: PASS - %d shots, every object on screen within %.2f s of its shot opening"
          % (len(beats), SHOT_ENTER))
    return 0


if __name__ == "__main__":
    sys.exit(main())
