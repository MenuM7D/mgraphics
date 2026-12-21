#!/usr/bin/env python3
"""ink: how much of the scene band a frame actually uses.

A frame that shows one small chip in a big empty card reads as a primitive slide, and every geometry gate passes it.
So this gate measures the thing the eye misses in numbers: the share of the scene band that is not the background.

WHAT THIS MEASURES, in its own words: coverage - the share of the scene band that is neither the page's own
background nor a declared device surface (gates/surfaces.json). It answers "is there a picture here or is this an
empty page" and nothing else.

Until 21 Dec 2026 this gate measured contrast: the share of the band differing from the frame's dominant colour. On a
film built around a phone that number was 0.089, because the phone's screen WAS the dominant colour, so a full screen
read as empty page. It was measuring the palette, not the picture. The quantity is retired and its floor with it: a
different quantity does not inherit a threshold. Contrast did not go away - it is gates/contrast_gate.py, which asks
each text box for the colour actually behind it and applies WCAG.

The reference numbers below are kept for context only; they were measured the old way and are NOT this floor.
(gemini_transcribe_synced_v8-e9673836.mp4, measured at 2 fps over its 168 frames in the same band):
    median 0.336, p25 0.239, p10 0.090, min 0.017
The floor is the reference's p10, so the emptiest tenth of the reference's own frames is the line a frame may not cross.
"""
import argparse, glob, json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

REFERENCE = {"median": 0.336, "p25": 0.239, "p10": 0.090, "min": 0.017, "frames": 168}
# the style's own rule, declared: no shot is more than 85% empty page. Not inherited from the old contrast percentile.
COVERAGE_FLOOR = 0.15
FLOOR = COVERAGE_FLOOR
# A beat's entry is not a steady frame: the reference's own beat starts read 0.013, 0.048, 0.149, 0.251, 0.275, 0.258
# and 0.225 - the first frame of a cut is allowed to be emptier than the tenth percentile of the whole film, but no
# emptier than the reference's emptiest entry. Anything later than ENTRY_WINDOW is held to the steady floor.
ENTRY_FLOOR = 0.05
ENTRY_WINDOW = 0.4
BAND = (0.28, 0.70)          # the scene band: below the header, above the caption
STEP = 0.5                   # seconds between measured frames


SURFACES = []          # declared device surfaces: a screen is a thing in the shot, not the page it sits on


def load_surfaces(project):
    """A device screen is a surface, not background. The project declares its own screen colours, and a pixel within
    tolerance of one of them is part of the shot rather than empty page - otherwise a film built around a phone reads
    as a blank page with a thin outline on it, and the gate measures the palette instead of the picture."""
    import json
    p = os.path.join(project, "gates", "surfaces.json") if project else ""
    if p and os.path.exists(p):
        for c in json.load(open(p, encoding="utf-8")).get("surfaces", []):
            h = c.lstrip("#")
            SURFACES.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))


def ink(path, band=BAND):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int16)
    h = a.shape[0]
    sub = a[int(h * band[0]):int(h * band[1])]
    flat = sub.reshape(-1, 3)
    q = (flat // 16).astype(np.int32)
    key = q[:, 0] * 1024 + q[:, 1] * 32 + q[:, 2]
    vals, counts = np.unique(key, return_counts=True)
    k = vals[counts.argmax()]
    bg = np.array([(k // 1024) * 16 + 8, ((k // 32) % 32) * 16 + 8, (k % 32) * 16 + 8])
    used = np.abs(flat - bg).max(axis=1) > 24
    for surf in SURFACES:
        used |= (np.abs(flat - np.array(surf)).max(axis=1) <= 6)
    return float(used.mean())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=None, help="a project directory: its build/frames or its delivered mp4")
    ap.add_argument("--frames", default=None)
    ap.add_argument("--fps", type=float, default=60.0)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--mp4", default=None,
                    help="a delivered film to sample when there is no rendered frame directory (the golden pilot "
                         "ships an mp4 and no frames)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    load_surfaces(getattr(a, "project", "") or os.environ.get("MG_PROJECT", ""))
    if not a.frames:
        if not a.project:
            print("FAIL ink: give --frames or --project")
            return 2
        a.frames = os.path.join(a.project, "build", "frames")
    files = sorted(glob.glob(os.path.join(a.frames or "", "f*.png")))
    if not files:
        mp4 = a.mp4
        if not mp4 and a.project:
            cand = sorted(glob.glob(os.path.join(a.project, "*.mp4"))) + sorted(glob.glob(os.path.join(a.project, "out", "*.mp4")))
            mp4 = max(cand, key=os.path.getmtime) if cand else None
        if not mp4 and a.frames:
            cand = sorted(glob.glob(os.path.join(a.frames.rstrip("/"), "..", "*.mp4")))
            mp4 = cand[0] if cand else None
        if mp4 and os.path.exists(mp4):
            tmp = tempfile.mkdtemp(prefix="inkframes-")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-vf", "fps=%f" % (1.0 / STEP),
                            os.path.join(tmp, "f%05d.png")], check=True)
            files = sorted(glob.glob(os.path.join(tmp, "f*.png")))
            a.fps = 1.0 / STEP
            a.frames = tmp
    if not files:
        print("FAIL ink: no frames in %s and no film to sample" % a.frames)
        return 2
    step = max(1, int(round(STEP * a.fps)))
    picked = []
    for i in range(0, len(files), step):
        t = i / a.fps
        if t < a.start or (a.end is not None and t > a.end):
            continue
        picked.append((round(t, 2), files[i]))
    vals = [(t, ink(p)) for t, p in picked]
    if not vals:
        print("FAIL ink: no frames in the window")
        return 2
    starts = []
    tl = os.path.join(os.path.dirname(os.path.abspath(a.frames.rstrip("/"))), "timeline.json")
    if os.path.exists(tl):
        starts = json.load(open(tl, encoding="utf-8")).get("starts") or []
    def floor_at(t):
        return ENTRY_FLOOR if any(0 <= t - s < ENTRY_WINDOW for s in starts) else FLOOR
    v = np.array([x[1] for x in vals])
    low = [(t, round(x, 3)) for t, x in vals if x < floor_at(t)]
    out = {"frames": len(vals), "median": round(float(np.median(v)), 3),
           "p10": round(float(np.percentile(v, 10)), 3), "min": round(float(v.min()), 3),
           "floor": FLOOR, "reference": REFERENCE, "under_floor": low[:20],
           "under_floor_count": len(low)}
    if a.json:
        print(json.dumps(out, ensure_ascii=False))
    else:
        print("coverage: %d frames, median %.3f, min %.3f, floor %.3f (declared: no shot more than 85%% empty page)"
              % (len(vals), out["median"], out["min"], FLOOR))
        for t, x in low[:12]:
            print("FAIL coverage: %.2fs covers %.3f of the scene band (floor %.3f%s)"
                  % (t, x, floor_at(t), ", a beat entry" if floor_at(t) == ENTRY_FLOOR else ""))
    return 0 if not low else 1


if __name__ == "__main__":
    sys.exit(main())
