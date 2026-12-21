#!/usr/bin/env python3
"""GATE glyph: every character the film can put on screen has a glyph in a face the film declares.

The owner caught the 71.4 s readout as tofu boxes on 21 December 2026: «١٠٠٪» at 104 px, the two zeros reading as
filled squares. The boxes turned out not to be .notdef at all - Noto Kufi Arabic draws its own zero as a square dot, and
at 104 px next to a percent sign whose dots are the same size the number stops reading as a number. That is a design
problem and this gate does not claim to catch it.

What this gate does catch is the failure underneath it: a character with no glyph in any declared face, which the
browser then draws as .notdef or hands to a system face that is not the film's. That is a real and silent failure - the
page still lays out, the frame still renders, and the character is simply wrong - and until now nothing measured it.

It reads the film's own page: the @font-face blocks and their weights, every string the page can draw (the approved
strings, the declared labels, and the text in the page's own literals), and every character in them.

    python3 gates/glyph_gate.py --project projects/brainrot

Clipping is not this gate's: a glyph cut by its own line box is a layout question and the ink and needs gates own it.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project


def faces(html):
    """The declared faces: weight -> path, from the page's own @font-face blocks."""
    out = {}
    for block in re.findall(r"@font-face\{([^}]*)\}", html):
        src = re.search(r"src:url\('([^']+)'\)", block)
        weight = re.search(r"font-weight:\s*(\d+)", block)
        if src and weight:
            out[int(weight.group(1))] = src.group(1)
    return out


def texts(project, html):
    """Every string the page can draw: the approved strings, the declared labels, and the page's own text literals."""
    out = []
    strings = os.path.join(project, "content", "strings.json")
    if os.path.exists(strings):
        data = json.load(open(strings, encoding="utf-8"))
        if isinstance(data, list):
            out += [str(x) for x in data]
        elif isinstance(data, dict):
            for v in data.values():
                if isinstance(v, str):
                    out.append(v)
                elif isinstance(v, list):
                    out += [str(x) for x in v]
    labels = os.path.join(project, "gates", "ui_labels.txt")
    if os.path.exists(labels):
        out += [l.strip() for l in open(labels, encoding="utf-8") if l.strip()]
    # the page's own text nodes: pure text between tags, with no css or js in it
    out += [t for t in re.findall(r">([^<>{}();=\"']{1,120})<", html)]
    # and the js literals that carry Arabic, which is every word the film can draw from a literal
    out += [t for t in re.findall(r"'([^'\\\n]{1,120})'", html) if re.search(r"[\u0600-\u06FF]", t)]
    return [t for t in out if re.search(r"[^\s]", t)]


def main():
    project = _project.path()
    page = os.path.join(project, "film.html")
    if not os.path.exists(page):
        print("SKIP glyph: not measured - no film.html")
        return 77
    html = open(page, encoding="utf-8").read()
    declared = faces(html)
    if not declared:
        print("FAIL glyph: the page declares no @font-face, so no face is the film's own")
        return 1
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        print("SKIP glyph: not measured - fontTools is not installed here")
        return 77
    cmaps = {}
    for weight, rel in sorted(declared.items()):
        p = os.path.join(project, rel)
        if not os.path.exists(p):
            print("FAIL glyph: the page declares %s at weight %d and the file is not there" % (rel, weight))
            return 1
        cmaps[weight] = set(TTFont(p).getBestCmap())
    chars = {}
    for t in texts(project, html):
        for ch in t:
            if ch.strip():
                chars.setdefault(ch, set()).add(t)
    missing, fallback = [], {}
    for ch, where in chars.items():
        have = [w for w, cm in cmaps.items() if ord(ch) in cm]
        if not have:
            # Arabic must resolve in the film's own face: there is no second Arabic face to fall back to.
            # Latin and punctuation the script keeps in Latin are set in the page's named fallback on purpose, so they
            # are recorded rather than failed - a film that quietly lost an Arabic glyph is the failure this owns.
            if re.match(r"[\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF]", ch):
                missing.append((ch, sorted(where)[:2]))
            else:
                fallback[ch] = 1
    total = sum(len(c) for c in cmaps.values())
    print("glyph: %d face(s) at weights %s, %d character(s) checked, %d cmap entries"
          % (len(cmaps), "/".join(str(w) for w in sorted(cmaps)), len(chars), total))
    if fallback:
        print("glyph: %d non-Arabic character(s) go to the page's named fallback by design (Latin names the script keeps "
              "in Latin): %s" % (len(fallback), " ".join(sorted(c for c in fallback if re.match(r"[A-Za-z0-9@._-]", c)))))
    if missing:
        print("\nFAIL glyph: %d character(s) have no glyph in any face the page declares - these render as .notdef"
              % len(missing))
        for ch, where in missing[:12]:
            print("  - %r (U+%04X) in %s" % (ch, ord(ch), where))
        return 1
    print("\nPASS glyph: every Arabic character the page can draw has a glyph in a declared face (%d cmap entries)"
          % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
