"""GATE variety: the film does not repeat itself, and the ceiling on layers is the design's.

The owner's problem was not the number of sounds, it was hearing the same sound again: «حاسس إنه نفس المكتبة بتتوزع».
This gate measures the film's own cue plan (build/motions.json), so repetition is counted, not claimed:

  * no single sample (family/variant) takes more than three cues in one film;
  * no family takes more than 40% of the cues (tick is exempt: a tick is the film's punctuation);
  * a sample that comes back does not come back inside eight seconds;
  * a cue carries its family's layer recipe and never more than four layers.

    python3 gates/variety_gate.py --project projects/chat_apps
"""
import json
import os
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _motions
import _project

MAX_SAMPLE_USES = 3
MAX_FAMILY_SHARE = 0.40
MIN_GAP_S = 8.0
MAX_LAYERS = 4
EXEMPT = {"tick"}


def main():
    plan = _motions.plan() or _motions.declared()
    if plan is None:
        print("SKIP: no readable motion plan in this checkout - build/motions.json is a build output, and "
              "sound/cues.json declares the mix only, so this gate is not measured here")
        return 77
    if plan is None:
        print("SKIP - not measured: no build/motions.json, so there is no cue plan to count")
        return 77
        return 1
    cues = plan["sfx"]
    if not cues:
        print("FAIL variety: the plan holds no cue - a pass over nothing is not a pass")
        return 1
    bad = []
    per_sample = Counter(c["sample"] for c in cues if c.get("sample"))
    per_family = Counter(c["family"] for c in cues)
    total = len(cues)
    for s, n in per_sample.most_common():
        if n > MAX_SAMPLE_USES:
            bad.append("sample %s takes %d cues, the ceiling is %d" % (s, n, MAX_SAMPLE_USES))
    for f, n in per_family.most_common():
        share = n / total
        if f not in EXEMPT and share > MAX_FAMILY_SHARE + 1e-9:
            bad.append("family %s is %.0f%% of the cues (%d of %d); the ceiling is %.0f%%"
                       % (f, share * 100, n, total, MAX_FAMILY_SHARE * 100))
    times = defaultdict(list)
    for c in cues:
        if c.get("sample"):
            times[c["sample"]].append(c["at"])
    for s, ts in times.items():
        ts.sort()
        for a, b in zip(ts, ts[1:]):
            if b - a < MIN_GAP_S:
                bad.append("sample %s comes back after %.1f s (%.2f -> %.2f); the floor is %.0f s"
                           % (s, b - a, a, b, MIN_GAP_S))
    for m in plan["motions"]:
        if m.get("silent"):
            continue
        if m.get("layers", 0) > MAX_LAYERS:
            bad.append("motion %d carries %d layers, the ceiling is %d" % (m["i"], m["layers"], MAX_LAYERS))
    print("variety: %d cues, %d distinct samples, busiest sample x%d, busiest family %s %.0f%%"
          % (total, len(per_sample), per_sample.most_common(1)[0][1] if per_sample else 0,
             per_family.most_common(1)[0][0] if per_family else "-",
             100.0 * (per_family.most_common(1)[0][1] / total) if per_family else 0))
    print("variety: families %s" % ", ".join("%s %d" % kv for kv in per_family.most_common()))
    if bad:
        print("\nFAIL variety: %d problem(s)" % len(bad))
        for b in bad[:10]:
            print("  - " + b)
        return 1
    print("\nPASS variety: no sample over %d uses, no family over %.0f%%, %.0f s between repeats, layers capped"
          % (MAX_SAMPLE_USES, MAX_FAMILY_SHARE * 100, MIN_GAP_S))
    return 0


if __name__ == "__main__":
    sys.exit(main())
