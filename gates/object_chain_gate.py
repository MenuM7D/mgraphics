"""GATE object-chain: every boundary names the element that survives it.

`<project>/content/carriers.json`:

    {"boundaries": [
       {"from": 1, "to": 2, "carrier": "#rule", "start": "560x8 at 96,1210", "end": "888x3 at 96,430",
        "property": "y, width, height", "tol_px": 4, "tol_scale": 0.06, "why": "the rule becomes the window's top edge"}]}

A boundary needs a carrier, a start state, an end state and at least one property that changes, and the carrier has to
exist in both scenes it joins. A boundary with no carrier is a cut wearing a carrier's name, and the gate says which.
"""
import json
import os
import re
import sys

import _project

PROJECT = _project.path()
SCENES = os.path.join(PROJECT, "scenes")
DECL = (os.path.join(PROJECT, "content", "carriers.json") if os.path.exists(os.path.join(PROJECT, "content", "carriers.json"))
        else os.path.join(_project.ROOT, "content", "carriers.json"))


def scene_ids(n):
    p = os.path.join(SCENES, "scene-%02d.html" % n)
    if not os.path.exists(p):
        return None
    src = open(p, encoding="utf-8").read()
    return set(re.findall(r'id="([^"]+)"', src))


def main():
    if not os.path.exists(DECL):
        print("GATE object-chain: FAIL - no content/carriers.json, so no boundary declares a carrier")
        return 1
    data = json.load(open(DECL, encoding="utf-8"))
    rows = data.get("boundaries", [])
    beats = sorted(int(m.group(1)) for m in (re.match(r"scene-(\d+)\.html$", n) for n in os.listdir(SCENES)) if m)
    fails = []
    print("boundary  carrier          property                both ends")
    seen = set()
    for r in rows:
        a, b = int(r.get("from", 0)), int(r.get("to", 0))
        sel = (r.get("carrier") or "").strip()
        prop = (r.get("property") or "").strip()
        key = (a, b)
        seen.add(key)
        ids_a, ids_b = scene_ids(a), scene_ids(b)
        sel_id = sel.lstrip("#").split(" ")[0]
        in_a = bool(ids_a) and sel_id in ids_a
        in_b = bool(ids_b) and sel_id in ids_b
        print("%2d -> %-2d  %-16s %-23s %s/%s" % (a, b, sel or "-", prop or "-", "yes" if in_a else "NO",
                                                  "yes" if in_b else "NO"))
        if not sel:
            fails.append("boundary %d->%d: no carrier named - that boundary is a cut" % (a, b))
        if not (r.get("start") and r.get("end")):
            fails.append("boundary %d->%d: needs a start state and an end state" % (a, b))
        if not prop:
            fails.append("boundary %d->%d: names no property that changes" % (a, b))
        if sel and not (in_a and in_b):
            missing = [str(n) for n, ok in ((a, in_a), (b, in_b)) if not ok]
            fails.append("boundary %d->%d: carrier %s is not in scene %s - it cannot survive a boundary it is absent from"
                         % (a, b, sel, ", ".join(missing)))
    for i in range(len(beats) - 1):
        if (beats[i], beats[i + 1]) not in seen:
            fails.append("boundary %d->%d: no row in carriers.json" % (beats[i], beats[i + 1]))
    if fails:
        print("\nGATE object-chain: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    if not rows:
        print("\nGATE object-chain: FAIL - measured zero boundaries; a pass over nothing is not a pass")
        return 1
    print("\nGATE object-chain: PASS - %d boundaries measured, each carried with a start, an end and a property"
          % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
