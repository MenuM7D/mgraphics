#!/usr/bin/env python3
"""Render docs/DEFECTS.md from docs/defects/register.json.

The register is the source; this page is the readable view of it. gates/defects_gate.py fails the build when the two
disagree, so the page cannot be edited on its own and drift away from the rows the build actually enforces.

    python3 tools/defects_md.py            # rewrite docs/DEFECTS.md
    python3 tools/defects_md.py --check     # exit 1 if docs/DEFECTS.md is not what the register says
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "docs", "defects", "register.json")
OUT = os.path.join(ROOT, "docs", "DEFECTS.md")


def render(reg):
    rows = reg["rows"]
    open_rows = [r for r in rows if r.get("status") != "closed"]
    L = []
    L.append("# Defects register")
    L.append("")
    L.append("Every defect that was actually caught on a real film, with the gate or rule that now prevents it. "
             "The source of this page is `docs/defects/register.json`; `tools/defects_md.py` renders it and "
             "`gates/defects_gate.py` fails preflight while any row is open or when this page drifts from the "
             "register. Read it before building: a row here is a mistake that has already cost a delivery.")
    L.append("")
    L.append("**%d rows, %d open.**" % (len(rows), len(open_rows)))
    L.append("")
    L.append("| id | date | caught by | symptom | root cause | prevented by | enforced in | status |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for r in rows:
        L.append("| `%s` | %s | %s | %s | %s | %s | `%s` | **%s** |" % (
            r["id"], r["date"], r["caught_by"], r["symptom"], r["root_cause"],
            r["prevented_by"], r["enforced_in"], r["status"]))
    L.append("")
    L.append("## How a row is closed")
    L.append("")
    L.append("A row is opened the moment a defect is seen, with `status: \"open\"`. It closes only when the gate or "
             "rule that prevents it is in the build and has been run against the film that had the defect: "
             "`enforced_by: \"gate\"` names a gate file, `enforced_by: \"rule\"` names the file that states the rule, "
             "and the gate checks that the named file still exists and that a named gate is wired into preflight.")
    L.append("")
    return "\n".join(L) + "\n"


def main(argv):
    with open(REG, encoding="utf-8") as f:
        reg = json.load(f)
    text = render(reg)
    if "--check" in argv:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if cur != text:
            print("FAIL: docs/DEFECTS.md is not what docs/defects/register.json says - run tools/defects_md.py")
            return 1
        print("docs/DEFECTS.md matches the register (%d rows)" % len(reg["rows"]))
        return 0
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote docs/DEFECTS.md (%d rows)" % len(reg["rows"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
