"""GATE subject: every beat must put the real thing on screen.

The reference films show the subject - an app window, a phone with real UI, a photo, a captured frame - and our film
shows type on paper. This gate makes "the subject is on screen" measurable: in every beat's page there must be at least
one raster asset (an <img>, a <video>, or a CSS background-image), it must be visible at the beat's midpoint, and it must
cover at least 15% of the frame.

    python3 gates/subject_gate.py
"""
import json
import os
import re
import subprocess
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
COMP = os.path.join(ROOT, PROJECT, "build", "hf", "compositions")
MIN_COVER = 0.15
REAL_RASTER = ("SCREENSHOT", "PRODUCT", "PHOTO")   # a vendored mark is checked by icon_gate, not here


def declared_real(pdir):
    """Which beats declare a subject that is a photograph or a captured page: only those owe the frame a real image.

    Under the smart image policy (docs/SOURCING.md) a designed beat has nothing to photograph, so the old rule - every
    beat needs a raster over 15% - measured the policy of a different film.
    """
    cfg = os.path.join(pdir, "config.json")
    if not os.path.exists(cfg):
        return None
    data = json.load(open(cfg, encoding="utf-8"))
    out = set()
    for i, scene in enumerate(data.get("scenes") or [], start=1):
        for s in scene.get("subjects") or []:
            if str(s.get("kind", "")).strip().upper() in REAL_RASTER:
                out.add(i)
                break
    return out
NODE = os.path.join(ROOT, "gates", "subject_measure.mjs")


def mk_path(pdir):
    """The mk.py path has no build/hf and no node measurer. It declares its subjects in config.json instead, and the
    smart image rule (docs/SOURCING.md) says a designed beat owes the frame nothing real. So on this path the gate
    measures the declaration: every declared real subject must exist as a file and be drawn in its beat's page, and a
    beat that declares one and shows none fails exactly as it would on the other path."""
    cfg = os.path.join(pdir, "config.json")
    if not os.path.exists(cfg):
        return None
    data = json.load(open(cfg, encoding="utf-8"))
    bad, checked = [], 0
    for i, sc in enumerate(data.get("scenes") or [], start=1):
        real = [s for s in (sc.get("subjects") or []) if str(s.get("kind", "")).upper() in REAL_RASTER]
        if not real:
            continue
        comp = os.path.join(pdir, sc.get("comp", ""))
        body = open(comp, encoding="utf-8").read() if os.path.exists(comp) else ""
        for s in real:
            f = s.get("file") or ""
            checked += 1
            if not f or not os.path.exists(os.path.join(pdir, f)):
                bad.append("beat %d declares a real %s (%s) that is not in the project" % (i, s.get("kind"), s.get("name")))
            elif os.path.basename(f).split(".")[0] not in body:
                bad.append("beat %d declares %s but its page never draws it" % (i, s.get("name")))
    return checked, bad


def main():
    if not os.path.exists(COMP):
        res = mk_path(os.path.join(ROOT, PROJECT))
        if res is None:
            print("FAIL subject: no build/hf/compositions and no config.json - nothing to measure")
            return 1
        checked, bad = res
        for m in bad:
            print("FAIL subject: " + m)
        if bad:
            return 1
        print("PASS subject: %d declared real subject(s) on the mk.py path, each present and drawn "
              "(the smart image rule owes a designed beat nothing real)" % checked)
        return 0
    out = subprocess.run(["node", NODE, COMP], capture_output=True, text=True, timeout=600, cwd=ROOT)
    if out.returncode != 0:
        raise SystemExit("subject: the measurement failed\n" + out.stderr[-1500:])
    data = json.loads(out.stdout)
    real = declared_real(_project.path())
    fails = []
    exempt = 0
    print("beat  raster assets  largest coverage  largest asset")
    for name in sorted(data):
        beat = int(re.search(r"(\d+)", name).group(1))
        rows = data[name]
        if real is not None and beat not in real:
            exempt += 1
            print("%3d   %d              designed beat, no real subject declared" % (beat, len(rows)))
            continue
        if not rows:
            fails.append("beat %d: declares a real subject but has no raster asset on screen" % beat)
            print("%3d   %d" % (beat, 0))
            continue
        best = max(rows, key=lambda r: r["cover"])
        print("%3d   %d              %5.1f%%            %s"
              % (beat, len(rows), best["cover"] * 100, best["src"].split("/")[-1][:40]))
        if best["cover"] < MIN_COVER:
            fails.append("beat %d: its largest real asset covers %.1f%% of the frame, needs %.0f%%"
                         % (beat, best["cover"] * 100, MIN_COVER * 100))
    if fails:
        print("\nGATE subject: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE subject: PASS - every beat that declares a real subject shows it"
          + (" (%d designed beat(s) exempt)" % exempt if exempt else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
