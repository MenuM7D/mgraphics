"""GATE cue order: the same family may not serve two different motion types back to back.

This is the rule that separates a score from a shuffle: if a knock marks a text change and the next knock marks a state
swap, the ear hears one sound repeated, and that is what «مش عشوائي» is asking for. A family may repeat freely inside
one motion type (the caption's ticks are all ticks) and may come back after a different family.

    python3 gates/cue_order_gate.py --project projects/shopping3
"""
import sys

import _motions


def main():
    plan = _motions.plan()
    if plan is None:
        print("FAIL cue-order: no build/motions.json - the film has no motion plan to check")
        return 1
    cues = sorted(plan["sfx"], key=lambda c: c["at"])
    bad, pairs = [], 0
    last = None
    for c in cues:
        m = plan["motions"][c["motion"]]
        if last is not None:
            lm = plan["motions"][last["motion"]]
            pairs += 1
            if lm["type"] != m["type"] and last["family"] == c["family"]:
                bad.append("%.2fs %s and %.2fs %s both take %r"
                           % (last["at"], lm["type"], c["at"], m["type"], c["family"]))
        last = c
    if pairs == 0:
        print("FAIL cue-order: %d cue(s) and no consecutive pair - a pass over nothing is not a pass" % len(cues))
        return 1
    if bad:
        print("FAIL cue-order: %d repeat(s) across different motion types" % len(bad))
        for b in bad[:12]:
            print("  - " + b)
        return 1
    print("PASS cue-order: %d consecutive pair(s), no family repeats across two different motion types" % pairs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
