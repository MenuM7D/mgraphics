#!/usr/bin/env python3
"""Defects gate: a defect caught once cannot quietly become available again.

Reads docs/defects/register.json (the source) and checks four things:

  1. every row is closed. An open row fails the build, so a known defect cannot ride along in a delivery.
  2. every row carries the whole record: date, who caught it, the symptom, the root cause, what prevents it, where.
  3. the file a row names still exists; a row that says a gate prevents it names a gate preflight runs, and a
     row that says a tool prevents it names a build step docs/RULES.md lists.
  4. docs/DEFECTS.md is exactly what tools/defects_md.py renders from the register, so the readable page cannot drift.

A register that can rot is a document nobody opens. This one fails the build instead.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "docs", "defects", "register.json")
PREFLIGHT = os.path.join(ROOT, "gates", "preflight.py")
REQUIRED = ("id", "date", "caught_by", "symptom", "root_cause", "prevented_by", "enforced_by", "enforced_in", "status")


def main():
    if not os.path.exists(REG):
        print("FAIL: docs/defects/register.json is missing - the register is a first-class file, not an option")
        return 1
    reg = json.load(open(REG, encoding="utf-8"))
    rows = reg.get("rows", [])
    fails = []
    if not rows:
        fails.append("the register has no rows: a film that shipped without a single defect was not reviewed")
    preflight = open(PREFLIGHT, encoding="utf-8").read() if os.path.exists(PREFLIGHT) else ""
    for r in rows:
        rid = r.get("id", "<no id>")
        for k in REQUIRED:
            if not str(r.get(k, "")).strip():
                fails.append("%s: field %r is empty" % (rid, k))
        if r.get("status") != "closed":
            fails.append("%s: status is %r - an open defect stops the build until the fix is in and run"
                         % (rid, r.get("status")))
        path = r.get("enforced_in", "")
        if path and not os.path.exists(os.path.join(ROOT, path)):
            fails.append("%s: enforced_in %r does not exist any more" % (rid, path))
        if r.get("enforced_by") == "gate" and path:
            gate = os.path.basename(path)
            if gate not in preflight:
                fails.append("%s: says %s prevents it, but preflight does not run it" % (rid, gate))
        elif r.get("enforced_by") == "tool":
            rules = open(os.path.join(ROOT, "docs", "RULES.md"), encoding="utf-8").read() \
                if os.path.exists(os.path.join(ROOT, "docs", "RULES.md")) else ""
            if gate := os.path.basename(path):
                if gate not in rules:
                    fails.append("%s: says %s prevents it, but docs/RULES.md does not name it as a build step"
                                 % (rid, gate))
        elif r.get("enforced_by") not in ("gate", "rule", "tool"):
            fails.append("%s: enforced_by must be 'gate', 'tool' or 'rule', got %r" % (rid, r.get("enforced_by")))
    md = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "defects_md.py"), "--check"],
                        capture_output=True, text=True)
    if md.returncode != 0:
        fails.append("docs/DEFECTS.md has drifted from the register: " + (md.stdout or md.stderr).strip())

    print("defects: %d rows, %d open, %d enforced by a gate"
          % (len(rows), sum(1 for r in rows if r.get("status") != "closed"),
             sum(1 for r in rows if r.get("enforced_by") == "gate")))
    if fails:
        print("\nGATE defects-register: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("GATE defects-register: PASS - every caught defect is closed and its guard is in the build")
    return 0


if __name__ == "__main__":
    sys.exit(main())
