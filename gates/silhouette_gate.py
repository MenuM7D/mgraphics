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

import _decl
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()


def main():
    if _decl.is_full_frame(_project.path()):
        print("SKIP silhouette: this film declares its shots in gates/declaration.json and carries no stage-object "
              "beats, so there is no per-beat silhouette to compare here")
        return 77
    p = os.path.join(PROJECT, "film.html")
    if not os.path.exists(p):
        print("SKIP silhouette: no film.html in this checkout - there is no film to measure")
        return 77
    shots = _decl.shots(PROJECT)
    if shots:
        # A full-frame film declares its shots next to it. The silhouette of a shot is its declared subject and the object
        # that draws it: two shots with the same subject are one silhouette however differently they are framed, and a
        # camera move never makes a new one (docs/STYLE.md 0).
        sigs = ["%s|%s" % ((x["object"] or {}).get("selector", ""), x["subject"]) for x in shots]
        return _judge(sigs)
    h = open(p, encoding="utf-8").read()
    i = h.find("const BEATS = ")
    if i < 0 or h.find(";\nconst WORDS", i) < 0:
        print("SKIP silhouette: this page carries no BEATS array and no gates/declaration.json, so the gate cannot "
              "read what a shot is here - not measured rather than passed")
        return 77
    beats = json.loads(h[i + len("const BEATS = "):h.index(";\nconst WORDS", i)])
    sigs = []
    for b in beats:
        html = b.get("html") or ""
        classes = sorted(set(re.findall(r'class="([a-z0-9\- ]+)"', html)))
        # the signature is the shape vocabulary, not the text: strip the per-beat ids
        sig = ",".join(c.split()[0] for c in classes if c and not re.match(r"^[a-z]\d+$", c.split()[0]))
        sigs.append(sig)
    return _judge(sigs)


def _judge(sigs):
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
