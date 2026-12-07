#!/usr/bin/env python3
"""Cut-versus-motion check: is the cut doing the work, or are the beats moving?

    python3 tools/cut_motion_check.py projects/<name>/out/<name>.mp4 [--fps 60] [--beats 0,3.5,5.7] [--json]

Decode every frame of the exported file, downscale small, take the mean absolute frame-to-frame difference, then
compare the difference at each cut against the average difference inside the beats. A film whose cuts measure many
times its in-beat motion is a film where the beats sat still after their entrance and the cuts carried everything:
in the test that produced this tool the cuts measured 106x the in-beat motion and the three cut frames carried
37.9% of all the movement in the film.

The number is published, not enforced. A floor gets set once we know what a good film measures.

Beat boundaries come from the project's build/timeline.json when it is there (starts are the cuts), or from --beats.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

W, H = 108, 192          # small enough that a 60 s film decodes in a couple of seconds


def frames(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", f"scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.uint8)
    n = len(a) // (W * H)
    return a[:n * W * H].reshape(n, H, W).astype(np.float32)


def measure(path, fps, cuts):
    f = frames(path)
    if len(f) < 3:
        return None
    d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))     # d[i] = difference between frame i and i+1
    idx = sorted({int(round(c * fps)) for c in cuts if 0 < int(round(c * fps)) < len(d)})
    at_cut = d[idx] if idx else np.array([])
    inside = np.delete(d, idx) if idx else d
    total = float(d.sum()) or 1e-9
    return {
        "frames": int(len(f)),
        "cuts": len(idx),
        "motion_inside_mean": round(float(inside.mean()), 4) if len(inside) else 0.0,
        "motion_at_cut_mean": round(float(at_cut.mean()), 4) if len(at_cut) else 0.0,
        "ratio": round(float(at_cut.mean()) / (float(inside.mean()) or 1e-9), 1) if len(at_cut) else None,
        "cut_share": round(float(at_cut.sum()) / total, 4) if len(at_cut) else None,
    }


def main():
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    path = Path(argv[0])
    fps, cuts, as_json = 60.0, None, "--json" in argv
    if "--fps" in argv:
        fps = float(argv[argv.index("--fps") + 1])
    if "--beats" in argv:
        cuts = [float(x) for x in argv[argv.index("--beats") + 1].split(",") if x.strip()]
    if cuts is None:
        tl = path.parent.parent / "build" / "timeline.json"
        if tl.exists():
            t = json.loads(tl.read_text(encoding="utf-8"))
            fps = float(t.get("fps", fps))
            cuts = t["starts"][1:]
        else:
            sys.exit("cut_motion_check: no build/timeline.json next to the file and no --beats given, so there are no cut times to measure")
    m = measure(path, fps, cuts)
    if not m:
        sys.exit("cut_motion_check: the file decoded to fewer than 3 frames")
    m["file"] = path.name
    if as_json:
        print(json.dumps(m, indent=1))
    else:
        print(f"{path.name}: {m['frames']} frames, {m['cuts']} cuts")
        print(f"  motion inside beats   {m['motion_inside_mean']:.4f} (mean |frame-to-frame| difference)")
        print(f"  motion at the cuts    {m['motion_at_cut_mean']:.4f}")
        print(f"  cut / in-beat ratio   {m['ratio']}x")
        print(f"  share of all movement at the cuts   {100 * (m['cut_share'] or 0):.1f}%")
        if m["ratio"] and m["ratio"] >= 20:
            print("  reading: the cuts are doing most of the work. Something inside each beat has to move, not just arrive.")


if __name__ == "__main__":
    main()
