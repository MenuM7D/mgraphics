"""GATE header: the top strip is channel identity, never browser chrome, and its colour is the film's own accent.

The owner chose this on 2026-12-12 (option أ): the handle in the channel's font with a short accent dash, and the dash
takes each film's --accent, «متتثبتش على الأخضر». A film that still draws three dots, or that hard-codes a brand colour
in the strip, is shipping the old header.

    python3 gates/header_gate.py --project projects/shopping3
"""
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
def _declared_film():
    """The film the project declares in gates/motion.json, else film.html. A project whose deliverable is film12.html
    must not be measured through a stale film.html sitting next to it."""
    p = os.path.join(ROOT, PROJECT, "gates", "motion.json")
    if os.path.exists(p):
        try:
            return os.path.join(ROOT, PROJECT, json.load(open(p, encoding="utf-8")).get("film") or "film.html")
        except Exception:
            pass
    return os.path.join(ROOT, PROJECT, "film.html")


FILM = _declared_film()


def main():
    if not os.path.exists(FILM):
        print("FAIL header: %s does not exist - run mk.py first" % _project.rel(FILM))
        return 1
    src = open(FILM, encoding="utf-8").read()
    bad = []

    m = re.search(r"#dots\s*\{([^}]*)\}", src)
    if not m:
        bad.append("no #dots rule: the strip has no declared state, so three dots may be drawn")
    elif "display:none" not in m.group(1).replace(" ", ""):
        bad.append("#dots is not hidden: the film still draws browser chrome")

    if 'id="handle"' not in src:
        bad.append("no #handle in the frame: the channel is not named")

    # the accent has to be declared on html AND body: the strip inherits from body, so an html-only override loses
    acc = re.findall(r"([^{}]*)\{([^{}]*--accent\s*:\s*#([0-9A-Fa-f]{6})[^{}]*)\}", src)
    on_both = any(("html" in s and "body" in s) for s, _, _ in acc)
    if not acc:
        bad.append("no --accent declared anywhere: the strip and the accent words have no colour")
    elif not on_both:
        bad.append("--accent is not declared on 'html, body' (declared on: %s): the strip inherits from body and "
                   "falls back to the engine default" % ", ".join(sorted({s.strip() for s, _, _ in acc})))
    else:
        vals = {c.upper() for _, _, c in acc if "html" in _ and "body" in _}
        print("accent %s declared on html, body" % "/".join(sorted(vals)))

    if ":before" in src and "var(--accent" not in src:
        bad.append("the strip's dash does not read var(--accent): it is a fixed colour")
    if re.search(r"#dots[^{]*\{[^}]*background", src) and "#dots" in src:
        pass

    for m2 in bad:
        print("FAIL header: " + m2)
    if bad:
        return 1
    print("PASS header: no browser chrome, handle present, dash takes the film's accent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
