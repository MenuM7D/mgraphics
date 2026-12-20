#!/usr/bin/env python3
"""The state gates have to reject the film the owner rejected.

A gate that has never rejected anything is not proven. This runs script-match and single-state against the negative
fixture, which carries the five defects from the owner's flaw list on purpose, and against film two, which must pass.
Both answers are required: a gate that fails everything is as useless as one that passes everything.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CASES = [
    ("script_match_gate.py", "fixtures/negative/state_defects", 1),
    ("single_state_gate.py", "fixtures/negative/state_defects", 1),
    ("script_match_gate.py", "projects/wa_tg_sketch2", 0),
    ("single_state_gate.py", "projects/wa_tg_sketch2", 0),
]


def main():
    bad = 0
    for gate, project, want in CASES:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "gates", gate), "--project",
                            os.path.join(ROOT, project)], capture_output=True, text=True)
        got = 0 if r.returncode == 0 else 1
        ok = got == want
        print("%-24s %-34s %s" % (gate, project, "ok" if ok else "WRONG"))
        if not ok:
            bad += 1
            print((r.stdout or "").strip()[-800:])
    if bad:
        print("\nFAIL test_state_gates: %d case(s) answered wrong" % bad)
        return 1
    print("\nPASS test_state_gates: each gate rejects the defect fixture and passes the film")
    return 0


if __name__ == "__main__":
    sys.exit(main())
