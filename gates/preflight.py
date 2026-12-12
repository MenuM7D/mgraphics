"""Preflight: run every gate. Any failure exits non-zero, so CI goes red.

    python3 gates/preflight.py                          # the fixture, what CI measures
    python3 gates/preflight.py --project projects/reel_ref_clone   # measure a real film

A gate that cannot run is a failure, not a skip: the only thing worse than a red gate is a green one that measured
nothing.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GATES = [
    "assets_gate.py",
    "codedraw_gate.py",
    "defects_gate.py",      # an open defect stops the build
    "encode_gate.py",       # one encode path, and it cannot write an unplayable file
    "icon_gate.py",         # every icon is vendored and draws
    "library_gate.py",      # the film builds from the library or declares what it adds
    "strings_gate.py",
    "centering_gate.py",
    "presence_gate.py",
    "subject_gate.py",
    "trigger_gate.py",      # nothing animates before its trigger
    "phrase_gate.py",       # a meter spans the phrase it belongs to
    "timing_gate.py",
    "sfx_gate.py",
    "sound_source_gate.py",   # the sound is planned and voiced by the engine, not written by hand
    "object_gate.py",         # a beat is its own stage object, not a card with the content swapped
    "header_gate.py",         # the strip is identity, never browser chrome, and takes the film accent
    "deliverable_gate.py",    # the file that ships is the file the style promises
    "no_state_gate.py",       # a frame is a pure function of time: no timers, no randomness, no CSS transitions
    "keyword_gate.py",        # exactly one accent run per beat, measured where the line lives
    "manifest_gate.py",       # every asset has a source, a licence and a native size
    "sound_gate.py",            # a narrated film ships with a bed and cues, and the mix keeps the hierarchy
]

project = None
argv = sys.argv[1:]
if "--project" in argv:
    project = argv[argv.index("--project") + 1]
    os.environ["MG_PROJECT"] = project

failed = []
for g in GATES:
    print("\n=== %s" % g)
    cmd = [sys.executable, os.path.join(HERE, g)]
    if project:
        cmd += ["--project", project]
    r = subprocess.run(cmd, cwd=ROOT)
    if r.returncode != 0:
        failed.append(g)
print("\n%s" % ("=" * 60))
if failed:
    print("PREFLIGHT: FAIL (%d of %d gates)" % (len(failed), len(GATES)))
    for g in failed:
        print("  - " + g)
    sys.exit(1)
print("PREFLIGHT: PASS - %d gates green on %s" % (len(GATES), project or "the fixture"))
