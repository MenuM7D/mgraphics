"""GATE cue family: the sound a motion gets is the family the table names for that motion type.

The table allows a motion type to name more than one family (a move is a tick when it is short and a swish when it
crosses the frame), but the film has to say which one it took, and it has to be on the list.

    python3 gates/cue_family_gate.py --project projects/shopping3
"""
import sys

import _motions


def main():
    plan = _motions.plan() or _motions.declared()
    if plan is None or not plan.get("motions"):
        print("SKIP: no readable motion plan in this checkout - build/motions.json is a build output, and "
              "sound/cues.json declares the mix only, so this gate is not measured here")
        return 77
    if plan is None:
        print("FAIL cue-family: no build/motions.json - the film has no motion plan to check")
        return 1
    table = _motions.table()
    bad, checked = [], 0
    for m in plan["motions"]:
        spec = table["motions"].get(m["type"])
        if spec is None:
            bad.append("motion %d: %r is not a type in the table" % (m["i"], m["type"]))
            continue
        allowed = _motions.families_of(spec) or list(table["families"])
        if m.get("silent"):
            continue
        if m.get("family") not in allowed:
            bad.append("motion %d at %.2fs (%s): family %r, the table says %s"
                       % (m["i"], m["t"], m["type"], m.get("family"), "/".join(allowed) or "none"))
        checked += 1
    for c in plan["sfx"]:
        checked += 1
        if c.get("family") not in table["families"]:
            bad.append("cue at %.2fs: %r is not a family in the table" % (c["at"], c.get("family")))
        m = plan["motions"][c["motion"]] if c.get("motion") is not None else None
        if m and c["family"] != m.get("family"):
            bad.append("cue at %.2fs takes %r while its motion says %r" % (c["at"], c["family"], m.get("family")))
    if bad:
        print("FAIL cue-family: %d problem(s)" % len(bad))
        for b in bad[:12]:
            print("  - " + b)
        return 1
    if checked == 0:
        print("FAIL cue-family: nothing checked - a pass over nothing is not a pass")
        return 1
    print("PASS cue-family: %d motion(s) and %d cue(s) all take the family the table names" % (len(plan["motions"]), len(plan["sfx"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
