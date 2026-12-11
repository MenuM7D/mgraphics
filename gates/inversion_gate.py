"""GATE inversion: a chapter change is marked by a full-scene inversion, and every declared inversion happens.

`content/inversions.json` declares which beats invert (`{"invert": [8, 16]}`). Each declared beat's page must set a dark
root background; each beat not declared must not. A film with no inversions declared prints that as a named state
instead of pretending to pass silently.

    python3 gates/inversion_gate.py
"""
import json
import os
import re
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
SCENES = os.path.join(ROOT, PROJECT, "scenes")
DECL = os.path.join(ROOT, PROJECT, "content", "inversions.json")


def is_dark(src):
    m = re.search(r"#root\s*\{[^}]*background:\s*([^;\"]+)", src)
    if not m:
        return False
    bg = m.group(1).strip().lower()
    dark = {"#1a2240", "#000000", "black", "#0b0f1f"}
    return bg in dark


def main():
    if not os.path.exists(DECL):
        print("GATE inversion: SKIP (named) - no content/inversions.json, so the film declares no chapter inversions")
        return 0
    declared = set(json.load(open(DECL, encoding="utf-8")).get("invert", []))
    fails = []
    print("declared inversions: %s" % (sorted(declared) or "none"))
    for name in sorted(os.listdir(SCENES)):
        if not re.match(r"scene-\d+\.html$", name):
            continue
        beat = int(re.search(r"(\d+)", name).group(1))
        dark = is_dark(open(os.path.join(SCENES, name), encoding="utf-8").read())
        if beat in declared and not dark:
            fails.append("beat %d: declared as an inversion but its ground is light" % beat)
        if beat not in declared and dark:
            fails.append("beat %d: inverts its ground without being declared - undeclared chapter change" % beat)
    if fails:
        print("\nGATE inversion: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE inversion: PASS - %d declared inversion(s), all of them on a dark ground" % len(declared))
    return 0


if __name__ == "__main__":
    sys.exit(main())
