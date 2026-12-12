"""The rendered frames of a project, for gates that measure pixels instead of the DOM.

The HyperFrames path leaves compositions in build/hf and the node measurers read those. The mk.py path renders PNGs
and leaves nothing for a DOM reader to open, which is how three gates ended up failing on a film they could have
measured. This module is the one place that answers "where are this film's frames", so a gate never has to guess and
never silently skips.
"""
import json
import os
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANDIDATES = ("frames", os.path.join("build", "frames"), os.path.join("out", "frames"))


def dir_for(project=None):
    pdir = project or _project.path()
    for c in CANDIDATES:
        d = os.path.join(pdir, c)
        if os.path.isdir(d) and any(f.endswith(".png") for f in os.listdir(d)):
            return d
    return None


def files(project=None):
    d = dir_for(project)
    if not d:
        return []
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.endswith(".png"))


def beats(project=None):
    """[(beat number, first frame, last frame)] from the film's own timeline, so a gate measures the beat it names."""
    pdir = project or _project.path()
    tl = os.path.join(pdir, "build", "timeline.json")
    fs = files(pdir)
    if not os.path.exists(tl) or not fs:
        return []
    data = json.load(open(tl, encoding="utf-8"))
    fps = data.get("fps", 60)
    n = len(fs)
    total = data.get("total") or (n / fps)
    out = []
    for i, (s, d) in enumerate(zip(data.get("starts", []), data.get("durs", [])), start=1):
        a = min(n - 1, int(round(s / total * n)))
        b = min(n - 1, int(round((s + d) / total * n)) - 1)
        out.append((i, fs[a], fs[max(a, b)]))
    return out
