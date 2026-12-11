"""GATE handoff-continuity: the carrier is in the same place on both sides of a boundary.

For each row in `content/carriers.json`, measures the carrier's box on the last frame of the outgoing scene and the
first frame of the incoming scene. A jump in the centre over `tol_px`, or in size over `tol_scale`, fails: the object
did not survive, it was replaced by a lookalike.

    python3 gates/handoff_gate.py [--project DIR]
"""
import json
import os
import subprocess
import sys
import tempfile

import _project

PROJECT = _project.path()
COMP = os.path.join(PROJECT, "build", "hf", "compositions")


def decl():
    p = os.path.join(PROJECT, "content", "carriers.json")
    if not os.path.exists(p):
        p = os.path.join(_project.ROOT, "content", "carriers.json")
    return json.load(open(p, encoding="utf-8")).get("boundaries", []) if os.path.exists(p) else []


def main():
    rows = decl()
    if not rows:
        print("GATE handoff-continuity: FAIL - no carriers declared")
        return 1
    if not os.path.isdir(COMP):
        print("GATE handoff-continuity: FAIL - no compositions at %s (build the project first)" % _project.rel(COMP))
        return 1
    tl_path = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl_path):
        print("GATE handoff-continuity: FAIL - no build/timeline.json")
        return 1
    durs = json.load(open(tl_path, encoding="utf-8"))["durs"]
    jobs = []
    for r in rows:
        a, b = int(r["from"]), int(r["to"])
        last = max(0.0, round(durs[a - 1] - 1 / 60.0, 3))
        jobs.append({"scene": "scene-%02d.html" % a, "selector": r["carrier"], "time": last, "side": "end", "row": r})
        jobs.append({"scene": "scene-%02d.html" % b, "selector": r["carrier"], "time": 0.0, "side": "start", "row": r})
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump([{k: v for k, v in j.items() if k != "row"} for j in jobs], f)
        jobfile = f.name
    try:
        res = subprocess.run(["node", os.path.join(_project.ROOT, "gates", "carrier_measure.mjs"), COMP, jobfile],
                             capture_output=True, text=True, timeout=600, cwd=_project.ROOT)
    finally:
        os.unlink(jobfile)
    if res.returncode != 0:
        print("GATE handoff-continuity: FAIL - the measure failed:\n%s" % (res.stderr or res.stdout)[-800:])
        return 1
    boxes = json.loads(res.stdout)
    fails = []
    print("boundary  carrier       end box                start box              d-centre  d-size")
    for i in range(0, len(boxes), 2):
        e, s = boxes[i], boxes[i + 1]
        r = rows[i // 2]
        a, b = int(r["from"]), int(r["to"])
        if not e.get("box") or not s.get("box"):
            side = "end" if not e.get("box") else "start"
            fails.append("boundary %d->%d: carrier %s is not on screen at the %s of the boundary"
                         % (a, b, r["carrier"], side))
            print("%2d -> %-2d  %-13s %-22s %-22s  -        -" % (a, b, r["carrier"], "missing", "missing"))
            continue
        eb, sb = e["box"], s["box"]
        dc = max(abs((eb["x"] + eb["w"] / 2) - (sb["x"] + sb["w"] / 2)),
                 abs((eb["y"] + eb["h"] / 2) - (sb["y"] + sb["h"] / 2)))
        ds = max(abs(eb["w"] - sb["w"]) / max(1.0, eb["w"]), abs(eb["h"] - sb["h"]) / max(1.0, eb["h"]))
        tol_px = float(r.get("tol_px", 4))
        tol_s = float(r.get("tol_scale", 0.06))
        print("%2d -> %-2d  %-13s %-22s %-22s  %5.1fpx  %5.1f%%" % (
            a, b, r["carrier"],
            "%.0fx%.0f at %.0f,%.0f" % (eb["w"], eb["h"], eb["x"], eb["y"]),
            "%.0fx%.0f at %.0f,%.0f" % (sb["w"], sb["h"], sb["x"], sb["y"]), dc, ds * 100))
        if eb["opacity"] < 0.5 or sb["opacity"] < 0.5:
            fails.append("boundary %d->%d: carrier %s is at opacity %.2f/%.2f - it is faded, not carried"
                         % (a, b, r["carrier"], eb["opacity"], sb["opacity"]))
        if dc > tol_px:
            fails.append("boundary %d->%d: carrier %s jumps %.1fpx across the boundary (tolerance %.0fpx)"
                         % (a, b, r["carrier"], dc, tol_px))
        if ds > tol_s:
            fails.append("boundary %d->%d: carrier %s changes size %.1f%% across the boundary (tolerance %.0f%%)"
                         % (a, b, r["carrier"], ds * 100, tol_s * 100))
    if fails:
        print("\nGATE handoff-continuity: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE handoff-continuity: PASS - every carrier holds its place across its boundary")
    return 0


if __name__ == "__main__":
    sys.exit(main())
