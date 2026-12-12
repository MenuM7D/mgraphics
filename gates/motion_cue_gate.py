"""GATE motion cue: every motion a film declares has its sound, and no sound exists that is not on a motion.

The owner, 2026-12-12: «حرفيا كل حركة لها SFX». A film declares its motions in build/motions.json (written by
engine/motion_sound.py from sound/motion_sound.json); this gate holds the two directions at once - a motion with no cue
is a missed sound, a cue with no motion is a random one. Silent motions are declared with family null and are reported
by count, so silence is a decision that shows up in the report.

    python3 gates/motion_cue_gate.py --project projects/shopping3
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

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
    suppressed = plan.get("suppressed", [])
    from engine import motion_sound
    if any(m.get("i") != i or m["type"] not in table["motions"] for i, m in enumerate(motions)):
        print("FAIL motion-cue: motion ids must match their positions and all types must exist in the table")
        return 1
    rebuilt = motion_sound.plan(motions, film=plan.get("film", "film"))
    def omission(c):
        return c["motion"], c["at"], c["k"], c["reason"]
    if sorted(map(omission, suppressed)) != sorted(map(omission, rebuilt["suppressed"])):
        bad.append("suppressed cues do not match the table's caption policy")
    for c in suppressed:
        print("  suppressed: %.3fs %s (%s)" % (c["at"], c["k"], c["reason"]))
    for m in motions:
        spec = table["motions"].get(m["type"])
        if spec is None:
            bad.append("motion %d at %.2fs: %r is not a type in the table" % (m["i"], m["t"], m["type"]))
            continue
        # a type the reference did not settle has no layer count in the table; the plan's own count is then what the
        # gate holds the film to, and cue_family_gate checks the family is one the table measured
        want = int(spec.get("layers", m.get("layers", 1)) if not spec.get("silent") else 0)
        got = len([c for c in cues if c.get("motion") == m["i"]])
        # a cue the planner suppressed (caption policy, clean head) is not a missing sound: it is a recorded decision
        want = max(0, want - sum(c["motion"] == m["i"] for c in suppressed))
        if bool(m.get("silent")) != bool(spec.get("silent", False)):
            bad.append("motion %d (%s) overrides table silence" % (m["i"], m["type"]))
        if spec.get("silent"):
            if got:
                bad.append("motion %d (%s) is declared silent and has %d cue(s)" % (m["i"], m["type"], got))
        elif got != want:
            bad.append("motion %d at %.2fs (%s) needs %d cue(s) and has %d"
                       % (m["i"], m["t"], m["type"], want, got))
    for c in cues:
        if c.get("motion") is None or not 0 <= c["motion"] < len(motions):
            bad.append("a cue at %.2fs (%s) sits on no declared motion" % (c["at"], c.get("family")))
    print("motions %d, cues %d, silent %d" % (len(motions), len(cues), len(silent)))
    for m in silent:
        print("  silent on purpose: %d at %.2fs (%s) %s" % (m["i"], m["t"], m["type"], m.get("label", "")))
    if bad:
        print("\nFAIL motion-cue: %d problem(s)" % len(bad))
        for b in bad[:12]:
            print("  - " + b)
        return 1
    print("\nPASS motion-cue: %d motions accounted for, %d cues all on a motion, %d silent by declaration"
          % (len(motions), len(cues), len(silent)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
