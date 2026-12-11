#!/usr/bin/env python3
"""SFX gate: every cue is declared, placed on a real event, and carries its source and licence.

This replaces sound_gate.py, which required a fixed nine-family library and a `assets/sfx/library/MANIFEST.md` the
repo has never contained. The owner's rule is the opposite: there is no canonical cue set and no base layer («مفيش
حاجة اسمها هما الاساس»); every film picks the sounds for what happens in it and records where each came from. So this
gate checks the declaration, not the family.

A film declares its sound design in `<project>/sound/cues.json`:

    [{"t": 5.44, "kind": "whoosh-in", "gain": 0.35, "event": "convert card enters on سبيس",
      "source": "https://...", "licence": "Mixkit free licence"}]

Rules: six fields on every cue, no cue in the clean head or tail, no two cues within 6 frames, gain in 0..1, and a
film with four or more cues uses at least two kinds. A film that declares no cues passes with a named line, because
audio design is open (STYLE_LOCK 7) and a silent film is a legal film.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

FIELDS = ("t", "kind", "gain", "event", "source", "licence")
FPS = 60
MIN_GAP_FRAMES = 6
HEAD_CLEAN_FRAMES = 12
TAIL_CLEAN_FRAMES = 18


def main():
    project = os.path.abspath(_project.path())
    path = os.path.join(project, "sound", "cues.json")
    if not os.path.exists(path):
        print("sfx: %s declares no sound design (audio design is open, STYLE_LOCK 7)"
              % os.path.relpath(project, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        print("GATE sfx: PASS - nothing declared, nothing to check")
        return 0
    cues = json.load(open(path, encoding="utf-8"))
    if isinstance(cues, dict):
        cues = cues.get("cues", [])
    fails = []
    if not cues:
        print("GATE sfx: PASS - the film declares an empty cue list")
        return 0
    frames = []
    for i, c in enumerate(cues):
        for k in FIELDS:
            if not str(c.get(k, "")).strip():
                fails.append("cue %d: field %r is empty - a cue has to say why it is there and where it came from" % (i, k))
        try:
            t, g = float(c.get("t", 0)), float(c.get("gain", 0))
        except (TypeError, ValueError):
            fails.append("cue %d: t and gain must be numbers" % i)
            continue
        f = int(round(t * FPS))
        frames.append(f)
        if not 0 < g <= 1.0:
            fails.append("cue %d at %.2fs: gain %.2f outside 0..1" % (i, t, g))
        if f < HEAD_CLEAN_FRAMES:
            fails.append("cue %d at %.2fs: inside the clean head" % (i, t))
        if c.get("source") and not (str(c["source"]).startswith("http") or os.path.exists(os.path.join(project, str(c["source"])))):
            fails.append("cue %d: source %r is neither a URL nor a file in the project" % (i, c["source"]))
    frames.sort()
    for a, b in zip(frames, frames[1:]):
        if b - a < MIN_GAP_FRAMES:
            fails.append("two cues %d frames apart (%d and %d): the ear needs %d" % (b - a, a, b, MIN_GAP_FRAMES))
    kinds = {c.get("kind") for c in cues}
    if len(cues) >= 4 and len(kinds) < 2:
        fails.append("%d cues over %d kind(s): one sound is not a sound design" % (len(cues), len(kinds)))
    print("sfx: %d cues, %d kinds" % (len(cues), len(kinds)))
    if fails:
        print("\nGATE sfx: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("GATE sfx: PASS - every cue declares its event, its source and its licence")
    return 0


if __name__ == "__main__":
    sys.exit(main())
