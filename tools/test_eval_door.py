"""The --eval door: an eval run measures, it does not ship, and a file with no delivery record is not a deliverable.

Three things are proved here, on the shopping film:
  1. an eval run writes nothing into out/ and writes no delivery record;
  2. a delivery render still works on the same project (the film does not need --eval to render);
  3. a project whose out/ holds an mp4 with no delivery record fails deliverable_gate.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.join(ROOT, "projects", "shopping3")
FAILS = []


def run(cmd, cwd, timeout=300):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


def main():
    out_dir = os.path.join(PROJ, "out")
    before = set(os.listdir(out_dir)) if os.path.isdir(out_dir) else set()
    prov = os.path.join(PROJ, "build", "render-provenance.json")
    prov_before = os.path.exists(prov)

    r = run([sys.executable, "render.py", "--html", "film.html", "--dur", "0", "--out", "/tmp/eval-door",
             "--env", "env.json", "--eval", "1+1"], cwd=PROJ)
    after = set(os.listdir(out_dir)) if os.path.isdir(out_dir) else set()
    check(r.returncode == 0 and "EVAL: 2" in r.stdout, "an eval run answers")
    check(after == before, "an eval run writes nothing into out/")
    check(os.path.exists(prov) == prov_before, "an eval run writes no delivery record")

    # the engine renderer has no preflight refusal in front of it, so this proves the film itself renders
    r = run([sys.executable, os.path.join(ROOT, "engine", "locked", "render.py"),
             "--html", os.path.join(PROJ, "film.html"), "--dur", "0.2", "--out", "/tmp/delivery-door"], cwd=ROOT)
    frames = os.listdir("/tmp/delivery-door") if os.path.isdir("/tmp/delivery-door") else []
    check(r.returncode == 0 and frames, "a delivery render still renders the same project (no --eval needed)")

    # a project with an mp4 in out/ and no record of a delivery render must fail
    fake = os.path.join(ROOT, "projects", "_eval_door_probe")
    shutil.rmtree(fake, ignore_errors=True)
    os.makedirs(os.path.join(fake, "build"))
    os.makedirs(os.path.join(fake, "out"))
    shutil.copy(os.path.join(PROJ, "build", "timeline.json"), os.path.join(fake, "build", "timeline.json"))
    open(os.path.join(fake, "out", "master.mp4"), "wb").write(b"not a real film")
    r = run([sys.executable, os.path.join(ROOT, "gates", "deliverable_gate.py"), "--project", fake], cwd=ROOT)
    check(r.returncode != 0 and "no build/render-provenance.json" in (r.stdout + r.stderr),
          "deliverable_gate refuses an mp4 with no delivery record")
    shutil.rmtree(fake, ignore_errors=True)

    if FAILS:
        print("\nEVAL DOOR: FAIL (%d)" % len(FAILS))
        return 1
    print("\nEVAL DOOR: PASS - eval measures, delivery renders, and only a delivery render ships")
    return 0


if __name__ == "__main__":
    sys.exit(main())
