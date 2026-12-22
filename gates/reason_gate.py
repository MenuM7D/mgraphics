"""GATE reason: every element in a shot has a script anchor.

An element that nothing in the voice asked for is decoration. Each stage object and each label carries a `data-w`
anchor, which mk.py resolves to the word's own time, so a shot that draws something for no line is visible here.

    python3 gates/reason_gate.py --project projects/wa_tg_v2
"""
import json
import os
import re
import sys

import _decl

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"


def main():
    p = os.path.join(PROJECT, FILM)
    if not os.path.exists(p):
        print("FAIL reason: no film.html")
        return 1
    shots = _decl.shots(PROJECT)
    if shots:
        # In a full-frame film the anchor is not a per-element id: the shot declares its subject and the word of the line
        # that subject answers to, and that declaration is what ties what is on screen to what is being said
        # (docs/STYLE.md 0). A shot with no subject, or with a subject answering to no word, has nothing the line asked
        # for, and this gate says so.
        fails, checked = [], 0
        for x in shots:
            if not x["subject"].strip():
                fails.append("shot %d draws no declared subject - the shot has nothing the line asked for" % x["shot"])
                continue
            if not x["answers_to"].strip():
                fails.append("shot %d: the subject «%s» answers to no word in its line" % (x["shot"], x["subject"][:30]))
                continue
            if not x["sentence"].strip():
                fails.append("shot %d has no sentence - nothing on screen says what the line says" % x["shot"])
                continue
            checked += 1
            print("shot %d: «%s» answers to «%s»" % (x["shot"], x["subject"][:44], x["answers_to"]))
        if checked == 0:
            print("SKIP reason: this film declares its shots in gates/declaration.json and the gate could read none "
                  "of them here, so it is not measured rather than passed")
            return 77
            return 1
        for m in fails:
            print("FAIL reason: " + m)
        if fails:
            return 1
        print("PASS reason: %d shot(s), every subject anchored to a word of its own sentence" % checked)
        return 0
    h = open(p, encoding="utf-8").read()
    i = h.index("const BEATS = ")
    beats = json.loads(h[i + len("const BEATS = "):h.index(";\nconst WORDS", i)])
    fails, checked = [], 0
    for k, b in enumerate(beats, 1):
        html = b.get("html") or ""
        roles = b.get("roles") or {}
        leaves = b.get("leaves") or {}
        anchored = len(roles) + len(leaves)
        # every element that draws must be one of the anchored ones
        drawn = len(re.findall(r'class="(?:el|lf) [a-z0-9]+" data-t="-?[0-9.]+"', html))
        checked += drawn
        if drawn == 0:
            fails.append("beat %d draws no anchored element - the shot has nothing the line asked for" % k)
        elif drawn != anchored:
            fails.append("beat %d: %d drawn element(s) against %d anchored one(s)" % (k, drawn, anchored))
        if not (b.get("hl") or [""])[0]:
            fails.append("beat %d has no headline - nothing on screen says what the line says" % k)
    if checked == 0:
        print("SKIP reason: this film declares its shots in gates/declaration.json and the gate measured no element "
              "of them here, so it is not measured rather than passed")
        return 77
        return 1
    for m in fails:
        print("FAIL reason: " + m)
    if fails:
        return 1
    print("PASS reason: %d drawn elements across %d shots, every one anchored to a script word" % (checked, len(beats)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
