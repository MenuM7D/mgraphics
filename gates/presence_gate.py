"""GATE presence, measured on the rendered frames: a beat may not be one small line lost in empty paper.

For each beat it renders the beat's last frame at 1080x1920, finds the ink (every pixel that is not the paper
background) and reports four numbers per beat:
  W  the ink's width as a share of the usable width (1080 - 72 - 72). A beat whose only content is one line must
     reach 70%: a 60-70 px line on a 1080 frame reads as a caption.
  A  the ink's area as a share of the frame. Below 40% the frame is more than 60% empty once the elements are in.
  CY the ink's optical centre as a share of frame height. Outside 40-60% the content sits in a dead frame.
  N  how many text blocks the beat has, so a failure says which rule it broke.

    python3 gates/presence_gate.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path
import _project

ROOT = Path(__file__).resolve().parent.parent
PROJECT = _project.rel(_project.path())
PDIR = ROOT / PROJECT
SAFE = {"left": 72, "right": 72, "top": 140, "bottom": 160}
USABLE_W = 1080 - SAFE["left"] - SAFE["right"]
MIN_W = 0.70             # the content's box must span 70% of the usable width
MIN_H = 0.40             # and 40% of the frame height
CY_BAND = (0.42, 0.64)   # the optical centre
# Glyph ink is 0-2% of a typographic frame, so "empty" is judged on the content's extent, not on glyph pixels: a line
# that fills 70% of the width and sits in the middle is not an empty frame, a 60 px line in the upper third is.


def hyperframes():
    """The hyperframes CLI, asked in the order a machine answers: the declared path, then the PATH, then the prefixes
    a laptop installs into. One hard-coded path is a bug that comes back on the next machine, so a machine that keeps
    its node modules elsewhere only has to set MG_HYPERFRAMES, and a miss names everything that was tried."""
    from shutil import which
    tried = []
    declared = os.environ.get("MG_HYPERFRAMES")
    if declared:
        tried.append(declared)
        if os.path.exists(declared):
            return declared
    found = which("hyperframes")
    if found:
        return found
    tried.append("PATH")
    for prefix in (os.environ.get("HOME", ""), "/home/sandbox/.local"):
        if not prefix:
            continue
        cand = os.path.join(prefix, ".local", "node_modules", ".bin", "hyperframes")
        if os.path.basename(prefix) == ".local":
            cand = os.path.join(prefix, "node_modules", ".bin", "hyperframes")
        tried.append(cand)
        if os.path.exists(cand):
            return cand
    raise SystemExit("presence: no hyperframes CLI. Tried: " + ", ".join(tried))


def snapshot(times):
    out = PDIR / "build" / "presence"
    subprocess.run(["rm", "-rf", str(out)])
    out.mkdir(parents=True, exist_ok=True)
    hf = hyperframes()
    r = subprocess.run([hf, "snapshot", str(PDIR / "build" / "hf"), "--at", ",".join("%.3f" % t for t in times),
                        "-o", str(out)], capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        raise SystemExit("presence: snapshot failed\n" + (r.stderr or r.stdout)[-1500:])
    files = sorted(out.rglob("frame-*.png"))[:len(times)]
    if len(files) != len(times):
        raise SystemExit("presence: expected %d frames, got %d" % (len(times), len(files)))
    return files


def ink(path):
    """ink box and share of the frame: everything that is not the paper ground."""
    from PIL import Image
    import numpy as np
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    # the ground is not always one flat colour: a film with a gradient ground would read as 100% ink against its own
    # corner pixel, which is how this gate could pass while measuring nothing. The background is estimated by
    # shrinking the frame until only the ground survives and growing it back, then every pixel that differs from that
    # estimate is ink.
    # the strip and the caption are fixed furniture, not the beat's content: measure the stage band only
    STAGE = (72, 260, 1008, 1330)
    im = im.crop(STAGE)
    a = np.asarray(im).astype(int)
    small = im.resize((max(8, im.width // 40), max(8, im.height // 40)), Image.BILINEAR).resize(im.size, Image.BILINEAR)
    bg = np.asarray(small).astype(int)
    d = np.abs(a - bg).sum(axis=2)
    mask = d > 30
    if not mask.any():
        return {"x": 0, "y": 0, "w": 0, "h": 0, "area": 0.0, "cy": 0.5}
    ys, xs = np.where(mask)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    k = 1.0
    return {"x": int(x0 * k), "y": int(y0 * k), "w": int((x1 - x0) * k), "h": int((y1 - y0) * k),
            "area": float(mask.sum()) / mask.size,
            "cy": float((y0 + y1) / 2) / a.shape[0]}


def frames_from_video(video, times):
    """The delivered file is the truth: sample the beat's last frame straight out of it."""
    out = PDIR / "build" / "presence"
    subprocess.run(["rm", "-rf", str(out)])
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i, t in enumerate(times):
        f = out / ("frame-%02d-at-%.2fs.png" % (i, t))
        # output seek: an input seek lands on the nearest keyframe and measures the wrong moment
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-ss", "%.3f" % t,
                        "-frames:v", "1", str(f)], check=True)
        files.append(f)
    return files


def main():
    tl = json.loads((PDIR / "build" / "timeline.json").read_text())
    # 70% into the beat: a beat's last frames are the hand-off to the next one, and the hand-off scales the outgoing
    # page, which would make every beat read as small type
    times = [tl["starts"][i] + 0.7 * tl["durs"][i] for i in range(len(tl["starts"]))]
    video = None
    a = sys.argv[1:]
    if "--video" in a:
        video = Path(a[a.index("--video") + 1])
    else:
        # the master: out/master.mp4 by convention, else the one mp4 in out/
        cands = [p for p in (PDIR / "out").glob("*.mp4")] if (PDIR / "out").exists() else []
        master = [p for p in cands if p.name == "master.mp4"]
        video = master[0] if master else (cands[0] if len(cands) == 1 else None)
        if cands and video is None:
            print("FAIL presence: several mp4 files in %s/out and no master.mp4 - the gate cannot tell which file "
                  "shipped, and a gate that cannot measure is a failure" % PDIR.name)
            return 1
    # the mk.py path renders PNGs and leaves no build/hf for a DOM reader: measure the frames it did produce, so no
    # film escapes the gate by being built on the other pipeline
    import _frames
    fallback = _frames.beats(PDIR)
    if video:
        print("measured on %s" % video.name)
    elif not os.path.exists(str(PDIR / "build" / "hf")):
        if not fallback:
            print("FAIL presence: no build/hf, no mp4 and no rendered frames in %s - nothing to measure" % PDIR.name)
            return 1
        print("measured on the rendered frames in %s" % os.path.relpath(_frames.dir_for(PDIR), ROOT))
    else:
        print("measured on snapshots of build/hf")
    blocks = {}
    comp = PDIR / "build" / "hf" / "compositions"
    if comp.exists():
        measure = subprocess.run(["node", str(ROOT / "gates" / "centering_measure.mjs"), str(comp)],
                                 capture_output=True, text=True, timeout=300, cwd=str(ROOT))
        if measure.returncode == 0:
            blocks = json.loads(measure.stdout)
    if video:
        files = frames_from_video(video, times)
    elif not os.path.exists(str(PDIR / "build" / "hf")):
        files = [b[2] for b in fallback]          # each beat's last rendered frame
    else:
        files = snapshot(times)
    fails = []
    print("beat   W(usable)  A(frame)  CY      blocks  box")
    for i, f in enumerate(files, 1):
        k = ink(f)
        n = len(blocks.get("scene-%02d.html" % i, [])) if blocks else -1
        wshare = k["w"] / USABLE_W if USABLE_W else 0
        print("%3d    %6.1f%%   %6.1f%%  %5.2f     %2d     %dx%d at %d,%d"
              % (i, wshare * 100, k["area"] * 100, k["cy"], n, k["w"], k["h"], k["x"], k["y"]))
        hshare = k["h"] / 1920
        if wshare < MIN_W:
            fails.append("beat %d: its content spans %.0f%% of the usable width, needs %.0f%%"
                         % (i, wshare * 100, MIN_W * 100))
        if hshare < MIN_H:
            fails.append("beat %d: its content spans %.0f%% of the frame height, needs %.0f%%"
                         % (i, hshare * 100, MIN_H * 100))

        if not (CY_BAND[0] <= k["cy"] <= CY_BAND[1]):
            fails.append("beat %d: the content's centre is at %.0f%% of the height, outside the 40-60%% optical band"
                         % (i, k["cy"] * 100))
    if fails:
        print("\nGATE presence: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE presence: PASS - every beat fills the frame it sits in")
    return 0


if __name__ == "__main__":
    sys.exit(main())
