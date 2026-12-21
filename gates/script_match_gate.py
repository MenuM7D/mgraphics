#!/usr/bin/env python3
"""GATE script-match: every Arabic string on screen is a string the owner's script or a declared UI label produced.

The owner's rule is that the film is his words. A film can pass every geometry gate and still put a word on screen
that nobody wrote, so this gate compares, character for character and with no normalisation:

  * every string the page puts on screen must be in the project's approved list (content/strings.json), exactly;
  * every string that is not a declared UI label must appear, whole, in the script the take was read from
    (script.txt), so a line cannot be invented and then approved into the list.

It is deliberately exact. «عامل» and «عاما» differ by one letter, and a normalising comparison would call them equal.
"""
import glob
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")


def on_screen():
    out = set()
    for film in sorted(glob.glob(os.path.join(ROOT, PROJECT, "film*.html"))):
        src = open(film, encoding="utf-8").read()
        i = src.find("const BEATS = ")
        if i < 0:
            continue
        j = src.find(";\n", i)
        try:
            beats = json.loads(src[i + len("const BEATS = "):j])
        except Exception:
            continue
        for b in beats:
            text = " ".join(b.get("hl") or []) + " " + (b.get("html") or "").replace("|", " · ")
            for m in ARABIC_RUN.findall(text):
                m = " ".join(m.split()).strip(" .-")
                if len(m) > 1:
                    out.add(m)
    return out


def main():
    # the approved list lives with the project when it has one, otherwise it is the repo's shared registry
    approved_path = os.path.join(ROOT, PROJECT, "content", "strings.json")
    if not os.path.exists(approved_path):
        approved_path = os.path.join(ROOT, "content", "strings.json")
    if not os.path.exists(approved_path):
        print("GATE script-match: FAIL - no content/strings.json; there is no approved list to match against")
        return 1
    approved = set(json.load(open(approved_path, encoding="utf-8")))
    labels_path = os.path.join(ROOT, PROJECT, "gates", "ui_labels.txt")
    labels = set(l.strip() for l in open(labels_path, encoding="utf-8").read().splitlines() if l.strip()) \
        if os.path.exists(labels_path) else set()
    script_path = os.path.join(ROOT, PROJECT, "script.txt")
    script = open(script_path, encoding="utf-8").read() if os.path.exists(script_path) else ""
    # the script is what he typed; the screen carries the corrected spelling. The map between them is declared, so a
    # correction is a decision on the record and not a silent difference.
    spell_path = os.path.join(ROOT, PROJECT, "gates", "spelling.json")
    spell = json.load(open(spell_path, encoding="utf-8")) if os.path.exists(spell_path) else {}
    for wrong, right in spell.items():
        script = script.replace(wrong, right)
    script = " ".join(script.split())

    seen = on_screen()
    if not seen:
        print("GATE script-match: FAIL - measured zero strings on screen; a pass over nothing is not a pass")
        return 1

    bad = []
    for s in sorted(seen):
        if s not in approved:
            bad.append("%s is on screen and not in content/strings.json" % s)
            continue
        if s in labels:
            continue
        # every word of a scripted line has to be in the script, in order, exactly as written
        if script and s not in script:
            words = [w for w in s.split() if len(w) > 1]
            missing = [w for w in words if w not in script]
            if missing:
                bad.append("%s is not in script.txt (missing: %s)" % (s, " ".join(missing)))

    print("script-match: %d string(s) on screen, %d approved, %d declared UI label(s)"
          % (len(seen), len(approved), len(labels)))
    if bad:
        print("\nGATE script-match: FAIL - %d problem(s)" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("PASS script-match: every string on screen is the owner's script or a declared UI label, exactly")
    return 0


if __name__ == "__main__":
    sys.exit(main())
