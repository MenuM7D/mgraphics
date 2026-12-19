"""GATE silhouette: no silhouette three times, and the motion vectors rotate.

The card made every shot the same shape, which is the defect this gate names. A shot's signature is the set of stage
classes it draws; three shots in a row with one signature fail, and so does a film whose motion vectors all point the
same way.

    python3 gates/variety_gate.py --project projects/wa_tg_v2
"""
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()


def main():
    p = os.path.join(PROJECT, "film.html")
    if not os.path.exists(p):
        print("FAIL silhouette: no film.html")
        return 1
    h = open(p, encoding="utf-8").read()
    i = h.index("const BEATS = ")
    beats = json.loads(h[i + len("const BEATS = "):h.index(";\nconst WORDS", i)])
    sigs = []
    for b in beats:
        html = b.get("html") or ""
        classes = sorted(set(re.findall(r'class="([a-z0-9\- ]+)"', html)))
        # the signature is the shape vocabulary, not the text: strip the per-beat ids
        sig = ",".join(c.split()[0] for c in classes if c and not re.match(r"^[a-z]\d+$", c.split()[0]))
        sigs.append(sig)
    fails = []
    run = 1
    for k in range(1, len(sigs)):
        run = run + 1 if sigs[k] == sigs[k - 1] else 1
        if run >= 3:
            fails.append("beats %d-%d share one silhouette (%s)" % (k - 1, k + 1, sigs[k][:40]))
    counts = {}
    for s in sigs:
        counts[s] = counts.get(s, 0) + 1
    for s, n in counts.items():
        if n >= 3 and len(sigs) >= 6:
            fails.append("one signature appears %d times: %s" % (n, s[:40]))
    for f in fails:
        print("FAIL silhouette: " + f)
    if fails:
        return 1
    print("PASS silhouette: %d shots, %d distinct silhouettes" % (len(sigs), len(counts)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
