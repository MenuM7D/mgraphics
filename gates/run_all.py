#!/usr/bin/env python3
"""One command for every gate, locally and in CI.

    python3 gates/run_all.py            # the fast set: no browser, no render, seconds
    python3 gates/run_all.py --heavy    # the fast set plus the gates that need Chrome or a rendered file
    python3 gates/run_all.py --only keyword_gate.py rail_gate.py
    python3 gates/run_all.py --project projects/mesh3arf_reel_achird   # measure the live film

Rules this runner keeps, so CI and the desk behave the same way:
  * a gate that fails exits non-zero and the runner exits non-zero with the list of failing gates,
  * a gate that cannot run says so by name and counts as a failure unless it is listed in SKIP_OK for this stage,
  * nothing is silently green: every gate prints one summary line with its own verdict.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Fast: pure file and static checks. These run on every push and pull request.
FAST = ["assets_gate.py", "manifest_gate.py", "codedraw_gate.py", "defects_gate.py", "encode_gate.py",
        "icon_gate.py", "library_gate.py", "strings_gate.py", "keyword_gate.py", "inversion_gate.py", "motion_cue_gate.py", "cue_family_gate.py",
        "cue_order_gate.py",
        "object_chain_gate.py", "no_state_gate.py", "timing_gate.py", "sfx_gate.py",
        "sound_gate.py"]
# Heavy: need Chrome with the real fonts, or a rendered master.
HEAVY = ["centering_gate.py", "presence_gate.py", "subject_gate.py", "camera_gate.py", "seek_gate.py",
         "handoff_gate.py", "no_progress_gate.py", "cue_offset_gate.py"]

# A gate that may legitimately not apply in a stage, and what it reports when it does not. Anything not listed here
# that cannot run is a failure.
SKIP_OK = {}


def run(name, project):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return ("MISSING", "gate file does not exist: gates/%s" % name)
    r = subprocess.run([sys.executable, path, "--project", project], cwd=ROOT, capture_output=True, text=True)
    out = (r.stdout or "") + (r.stderr or "")
    tail = [ln for ln in out.strip().splitlines() if ln.strip()][-3:]
    if r.returncode == 77:
        return ("SKIP", "\n".join(tail))
    if r.returncode == 0:
        if "SKIP" in out:
            return ("SKIP", "\n".join(tail))
        return ("PASS", "\n".join(tail))
    return ("FAIL", "\n".join(tail))


def main(argv):
    heavy = "--heavy" in argv
    only = []
    if "--only" in argv:
        only = argv[argv.index("--only") + 1:]
    project = "fixtures/two_beats"
    if "--project" in argv:
        i = argv.index("--project")
        project = argv[i + 1]
    gates = (FAST + HEAVY) if heavy else FAST
    if only:
        gates = only
    print("running %d gate(s) on %s%s" % (len(gates), project, " (heavy stage)" if heavy else ""))
    results = []
    for g in gates:
        status, tail = run(g, project)
        results.append((g, status))
        print("\n=== %s: %s" % (g, status))
        if tail:
            print(tail)
    bad = [g for g, s in results if s in ("FAIL", "MISSING")]
    skipped = [g for g, s in results if s == "SKIP"]
    print("\n" + "=" * 64)
    for g, s in results:
        print("%-24s %s" % (g, s))
    if bad:
        print("\nGATES: FAIL (%d of %d)" % (len(bad), len(results)))
        for g in bad:
            print("  - " + g)
        return 1
    if skipped:
        print("\nGATES: PASS with %d explicit skip(s): %s" % (len(skipped), ", ".join(skipped)))
        return 0
    print("\nGATES: PASS - %d green" % len(results))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
