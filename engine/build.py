"""Build one project end to end: cue map, audio timeline and mix, then the compositions.

    python3 engine/build.py fixtures/two_beats
    python3 engine/build.py projects/mesh3arf_reel_achird

Same order the film uses: the cues come from the scenes, the audio step turns the beat audio into the timeline the
compositions are laid out on, and the build writes the pages. One command so CI and the desk cannot drift apart.
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from engine import audio as audio_step
from engine import cues as cue_step
from engine import hfbuild


def build(project="fixtures/two_beats"):
    pdir = Path(project) if os.path.isabs(project) else ROOT / project
    build_dir = pdir / "build"
    build_dir.mkdir(exist_ok=True)
    cfg = json.loads((pdir / "config.json").read_text(encoding="utf-8"))
    rel = os.path.relpath(pdir, ROOT)
    cue_step.main(rel)
    audio_step.build(cfg, pdir, build_dir)
    hfbuild.build(cfg, pdir, build_dir)
    print("built %s" % rel)
    return pdir


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "fixtures/two_beats")
