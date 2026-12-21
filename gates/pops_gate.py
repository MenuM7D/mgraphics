"""GATE pops: nothing appears or disappears faster than six frames.

An element that snaps in reads as a glitch. Every entrance in this engine is an eased ramp inside a transition window;
the gate reads the window the film declares and fails anything under the token file's minInOutFrames.

    python3 gates/pops_gate.py --project projects/wa_tg_v2
"""
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()
FILM = "film.html"


def main():
    need = tokens()["limits"]["minInOutFrames"]
    fps = tokens()["canvas"]["fps"]
    p = os.path.join(PROJECT, FILM)
    if not os.path.exists(p):
        print("FAIL pops: no film.html")
        return 1
    h = open(p, encoding="utf-8").read()
    # every ramp the film declares: the transition window, and each element's own fade
    wins = [float(m.group(1)) for m in re.finditer(r"const W = ([0-9.]+);", h)]
    fades = [float(m.group(1)) for m in re.finditer(r"__FADE\s*=\s*([0-9.]+)", h)]
    if not wins:
        print("FAIL pops: the film declares no transition window - every entrance would be a snap")
        return 1
    fails = []
    for w in wins:
        frames = w * fps
        if frames < need:
            fails.append("a transition window of %.3f s is %.1f frames (needs %d)" % (w, frames, need))
    for f in fades:
        if f * fps < need:
            fails.append("an entrance fade of %.3f s is %.1f frames (needs %d)" % (f, f * fps, need))
    for m in fails:
        print("FAIL pops: " + m)
    if fails:
        return 1
    print("PASS pops: %d window(s) and %d fade(s), every one at or over %d frames"
          % (len(wins), len(fades), need))
    return 0


if __name__ == "__main__":
    sys.exit(main())
