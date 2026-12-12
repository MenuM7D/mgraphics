"""GATE no-state: the film is a pure function of time.

Static scan of every scene for anything that carries state between frames or makes a render non-repeatable:
Math.random, Date.now, setTimeout, setInterval, requestAnimationFrame, onComplete, .call(, and CSS transitions.

A hit fails unless the same line carries an allowlist comment with a reason:

    Math.random()  // ALLOW: seeded below, value fixed per frame
"""
import os
import re
import sys

import _project

PROJECT = _project.path()
SCENES = os.path.join(PROJECT, "scenes")
BANNED = [
    (r"\bMath\.random\b", "Math.random"),
    (r"\bDate\.now\b", "Date.now"),
    (r"\bsetTimeout\b", "setTimeout"),
    (r"\bsetInterval\b", "setInterval"),
    (r"\brequestAnimationFrame\b", "requestAnimationFrame"),
    (r"\bonComplete\b", "onComplete"),
    (r"\.call\s*\(", ".call("),
    (r"transition\s*:", "CSS transition"),
    (r"\bgsap\.utils\.random\b", "gsap.utils.random"),
]


def main():
    files = sorted(n for n in os.listdir(SCENES) if re.match(r"(?:scene-\d+|beat_\d+)\.html$", n)) if os.path.isdir(SCENES) else []
    if not files:
        print("GATE no-state: FAIL - no scenes in %s" % SCENES)
        return 1
    fails = []
    hits = 0
    for n in files:
        for i, line in enumerate(open(os.path.join(SCENES, n), encoding="utf-8").read().splitlines(), 1):
            for pat, name in BANNED:
                if re.search(pat, line):
                    hits += 1
                    if "ALLOW:" in line:
                        continue
                    fails.append("%s:%d %s - %s" % (n, i, name, line.strip()[:90]))
    print("scenes: %d, banned-API hits: %d" % (len(files), hits))
    if fails:
        print("\nGATE no-state: FAIL - %d unallowlisted hit(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE no-state: PASS - no state, no timers, no CSS transitions in any scene")
    return 0


if __name__ == "__main__":
    sys.exit(main())
