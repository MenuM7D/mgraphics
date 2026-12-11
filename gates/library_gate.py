#!/usr/bin/env python3
"""Library gate: a film starts from the library and adds to it, it does not start from scratch.

The library is what makes the work accumulate: every component that passed the identity gates on an approved film is
in library/registry.json, and a new film is expected to build with them. This gate reads the film's own BEATS and
checks that every component kind it uses is either

  * in the library, so the film is reusing a component that already passed, or
  * declared in the project's gates/motion.json under "new_components", with a one-line reason.

A kind that is neither is a new look invented in a corner: it fails here, and the fix is to build it properly, pass
the gates, and add it to the library with `python3 library/build.py --from <film>`.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "library", "registry.json")


def film_html(project):
    """The film this project is building: gates/motion.json names it, else the newest film*.html."""
    mp = os.path.join(project, "gates", "motion.json")
    if os.path.exists(mp):
        film = json.load(open(mp, encoding="utf-8")).get("film")
        if film and os.path.exists(os.path.join(project, film)):
            return os.path.join(project, film)
    cands = [n for n in os.listdir(project) if re.match(r"film\d*\.html$", n)]
    if not cands:
        return None
    cands.sort(key=lambda n: (len(n), n))
    return os.path.join(project, cands[-1])


def main():
    if not os.path.exists(REG):
        print("FAIL: library/registry.json is missing - the library is the starting set, not an option")
        return 1
    reg = json.load(open(REG, encoding="utf-8"))
    known = {c["kind"] for c in reg.get("components", [])}
    missing_files = []
    for c in reg.get("components", []):
        d = os.path.join(ROOT, "library", "components", c["slug"])
        for f in ("component.json", "markup.html", "style.css"):
            if not os.path.exists(os.path.join(d, f)):
                missing_files.append("library/components/%s/%s" % (c["slug"], f))

    project = os.path.abspath(_project.path())
    html = film_html(project)
    if not html:
        print("library: %d components registered, no film html in %s - nothing to measure"
              % (len(known), os.path.relpath(project, ROOT)))
        if missing_files:
            print("\nGATE library: FAIL - %d missing component file(s)" % len(missing_files))
            for f in missing_files:
                print("  - " + f)
            return 1
        print("GATE library: PASS - registry complete")
        return 0

    src = open(html, encoding="utf-8").read()
    m = re.search(r"const BEATS = (\[.*?\]);\nconst WORDS", src, re.S)
    if not m:
        print("library: %s carries no BEATS array - nothing to measure" % os.path.basename(html))
        print("GATE library: PASS - no beats to classify")
        return 0
    beats = json.loads(m.group(1))
    declared = {}
    mp = os.path.join(project, "gates", "motion.json")
    if os.path.exists(mp):
        for d in json.load(open(mp, encoding="utf-8")).get("new_components", []):
            declared[d.get("kind")] = d.get("why", "")

    used, reused, new = [], [], []
    fails = list(missing_files)
    for i, b in enumerate(beats):
        kind = b.get("kind")
        if not kind:
            fails.append("beat %d has no kind: a component with no name cannot be in the library" % (i + 1))
            continue
        used.append(kind)
        if kind in known:
            reused.append(kind)
        elif kind in declared:
            new.append(kind)
        else:
            fails.append("beat %d uses kind %r, which is not in the library and not declared in "
                         "gates/motion.json new_components" % (i + 1, kind))

    print("library: %d components, film %s uses %d kinds (%d reused, %d declared new)"
          % (len(known), os.path.basename(html), len(set(used)), len(set(reused)), len(set(new))))
    if fails:
        print("\nGATE library: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("GATE library: PASS - every component in the film is a library component or a declared addition")
    return 0


if __name__ == "__main__":
    sys.exit(main())
