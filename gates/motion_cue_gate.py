"""GATE motion cue: every motion a film declares has its sound, and no sound exists that is not on a motion.

The owner, 2026-12-12: «حرفيا كل حركة لها SFX». A film declares its motions in build/motions.json (written by
engine/motion_sound.py from sound/motion_sound.json); this gate holds the two directions at once - a motion with no cue
is a missed sound, a cue with no motion is a random one. Silent motions are declared with family null and are reported
by count, so silence is a decision that shows up in the report.

    python3 gates/motion_cue_gate.py --project projects/shopping3
"""
import sys

import _motions
import _project


def main():
    plan = _motions.plan()
    if plan is None:
        print("FAIL motion-cue: no build/motions.json - the film has no motion plan to check")
        return 1
    table = _motions.table()
    motions = plan["motions"]
    cues = plan["sfx"]
    bad = []
    silent = [m for m in motions if m.get("silent")]
    for m in motions:
        spec = table["motions"].get(m["type"])
        if spec is None:
            bad.append("motion %d at %.2fs: %r is not a type in the table" % (m["i"], m["t"], m["type"]))
            continue
        got = len([c for c in cues if c.get("motion") == m["i"]])
        fam = table["families"].get(m.get("family") or "")
        want = 0 if m.get("silent") else len((fam or {}).get("layers") or [1])
        if m.get("silent"):
            if got:
                bad.append("motion %d (%s) is declared silent and has %d cue(s)" % (m["i"], m["type"], got))
        elif got != want:
            bad.append("motion %d at %.2fs (%s) needs %d cue(s) and has %d"
                       % (m["i"], m["t"], m["type"], want, got))
    for c in cues:
        if c.get("motion") is None or c["motion"] >= len(motions):
            bad.append("a cue at %.2fs (%s) sits on no declared motion" % (c["at"], c.get("family")))
    print("motions %d, cues %d, silent %d" % (len(motions), len(cues), len(silent)))
    for m in silent:
        print("  silent on purpose: %d at %.2fs (%s) %s" % (m["i"], m["t"], m["type"], m.get("label", "")))
    if bad:
        print("\nFAIL motion-cue: %d problem(s)" % len(bad))
        for b in bad[:12]:
            print("  - " + b)
        return 1
    print("\nPASS motion-cue: %d motions all voiced, %d cues all on a motion, %d silent by declaration"
          % (len(motions), len(cues), len(silent)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
