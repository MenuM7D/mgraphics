"""GATE language board: the board says 11 languages and shows exactly 11 lit cells, and the cell it marks is off.

The film's caption and its counter both say «١١ لغة» while the grid holds 72 cells. A viewer who counts has to find
eleven lit cells - a different number means the film is telling them something untrue, and no other gate measures
that: the strings gate reads the words, the ink gates read how much of the frame is drawn.

The board's geometry is declared in <project>/gates/language_board.json:

    {"sample_t": 86.0,
     "grid": {"x": 60, "y": 755, "pitch_x": 74, "pitch_y": 44, "cell_w": 64, "cell_h": 42, "cols": 9, "rows": 8},
     "expected_lit": 11,
     "marked_index": 71,
     "lit_delta": 18,
     "why": "..."}

Lit is measured on the picture: the mean grey of a cell against the median cell of the same board, so a change of
palette or of board brightness does not move the count. The marked cell (the one the shot points at, index 71 = the
Arabic cell) must read as one of the unlit ones: an outline is a pointer, not a light.

    python3 gates/language_board_gate.py --project projects/muse
"""
import glob
import json
import os
import statistics
import subprocess
import sys

import numpy as np

import _project


def fail(msg):
    print("FAIL language-board: " + msg)
    return 1


def main():
    project = _project.path()
    decl_path = os.path.join(project, "gates", "language_board.json")
    if not os.path.exists(decl_path):
        return fail("no gates/language_board.json - the gate does not know where this film's board is")
    d = json.load(open(decl_path, encoding="utf-8"))
    g = d["grid"]
    ts = d.get("sample_ts") or [float(d["sample_t"])]
    expected = int(d["expected_lit"])
    marked = int(d["marked_index"])
    delta = float(d.get("lit_delta", 18))

    mp4s = sorted(glob.glob(os.path.join(project, "*.mp4")) +
                  glob.glob(os.path.join(project, "out", "*.mp4")))
    if not mp4s:
        return fail("no mp4 in the project - nothing has been delivered to measure")
    # the master is the file that ships. Only when the project keeps none do we take the newest delivered encode:
    # an older, bigger encode sitting next to it would otherwise be the thing measured.
    master = os.path.join(project, "out", "master.mp4")
    mp4 = master if os.path.exists(master) else max(mp4s, key=os.path.getmtime)

    w, h = g["cols"] * g["pitch_x"], g["rows"] * g["pitch_y"]
    m = int(d.get("core_margin", 10))
    warm = float(d.get("max_warmth", -2.5))      # a lit plate is cyan; the wall behind it is warm brown
    step = float(d.get("lit_step", 30))          # how far above the board's own background a lit plate sits
    bad = []
    for t in ts:
        proc = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t, "-i", mp4,
                               "-frames:v", "1", "-vf", "crop=%d:%d:%d:%d" % (w, h, g["x"], g["y"]),
                               "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
        buf = proc.stdout
        if len(buf) < w * h * 3:
            bad.append("the delivered file gave no frame at %.3f s" % t)
            continue
        img = np.frombuffer(buf, dtype=np.uint8).reshape(h, w, 3).astype(np.float64)

        grey, cool = [], []
        for r in range(g["rows"]):
            for c in range(g["cols"]):
                y0, x0 = r * g["pitch_y"] + m, c * g["pitch_x"] + m
                cell = img[y0:y0 + g["cell_h"] - 2 * m, x0:x0 + g["cell_w"] - 2 * m]
                grey.append(float(cell.mean()))
                cool.append(float((cell[:, :, 2] - cell[:, :, 0]).mean()))

        # The board sits on a wall that is lit unevenly - a vertical band, and the mic's own warm ring reaching the
        # right-hand columns. Comparing a cell with its neighbours therefore reads that light as lit cells. Fit the
        # board's background from its darkest cells instead and ask how far each cell stands above it: a lit plate
        # is a step of ~40 grey levels, the wall's gradient is not.
        xs = [(i % g["cols"]) / max(1.0, g["cols"] - 1) for i in range(len(grey))]
        ys = [(i // g["cols"]) / max(1.0, g["rows"] - 1) for i in range(len(grey))]
        dark = sorted(range(len(grey)), key=lambda i: grey[i])[:max(20, int(0.7 * len(grey)))]
        A = np.array([[1.0, xs[i], ys[i], xs[i] * ys[i], xs[i] ** 2, ys[i] ** 2] for i in dark])
        coef = np.linalg.lstsq(A, np.array([grey[i] for i in dark]), rcond=None)[0]
        resid = [grey[i] - float(np.dot([1.0, xs[i], ys[i], xs[i] * ys[i], xs[i] ** 2, ys[i] ** 2], coef))
                 for i in range(len(grey))]

        lit = [i for i in range(len(grey)) if resid[i] >= step and cool[i] > warm]
        lit.sort()
        print("board at %.3f s in %s: %d cells, lit %d (expected %d)"
              % (t, os.path.basename(mp4), len(grey), len(lit), expected))
        print("lit cells: " + ", ".join(str(i) for i in lit))
        print("marked cell %d: %.1f above the board's background, warmth %+.1f (%s)"
              % (marked, resid[marked], cool[marked], "lit" if marked in lit else "off"))
        if len(lit) != expected:
            bad.append("at %.3f s the board lights %d cells, the film says %d" % (t, len(lit), expected))
        if marked in lit:
            bad.append("at %.3f s the marked cell %d is lit: the film points at it as one of the languages it has"
                       % (t, marked))
    for m in bad:
        print("FAIL language-board: " + m)
    if bad:
        return 1
    print("GATE language-board: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
