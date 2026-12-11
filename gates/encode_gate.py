#!/usr/bin/env python3
"""Encode gate: there is one way out of this pipeline into an mp4, and it cannot produce an unplayable file.

The yuv444p delivery (docs/defects/register.json, `yuv444p-empty-box`) happened because a bare ffmpeg call followed
its input: RGB PNG frames in, High 4:4:4 Predictive out, an empty box on the owner's phone. tools/encode_film.py pins
yuv420p / High / 4.2 and probes every segment and the master. This gate makes that the only door:

  1. tools/encode_film.py still pins -pix_fmt yuv420p, -profile:v high and probes what it writes.
  2. nothing else in the film pipeline (tools/, engine/, gates/, projects/, make_video.py) can start a video encoder
     on its own. Skills are not the film pipeline and are not scanned.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENCODER = os.path.join("tools", "encode_film.py")
SCAN = ["tools", "engine", "gates", "projects"]
SCAN_FILES = ["make_video.py"]
ENCODER_RE = re.compile(r"libx264|libx265|h264_nvenc|hevc_nvenc|-c:v\s+(?:libx264|h264|copy)|-pix_fmt\s+yuv444p")


def main():
    path = os.path.join(ROOT, ENCODER)
    if not os.path.exists(path):
        print("FAIL: %s is missing - the pinned encode path is the only thing that keeps a delivery playable" % ENCODER)
        return 1
    src = open(path, encoding="utf-8").read()
    fails = []
    for needle, why in (("yuv420p", "the pixel format pin"),
                        ("-profile:v", "the profile pin"),
                        ("assert_deliverable", "the probe of every file it writes")):
        if needle not in src:
            fails.append("%s lost %s (%r)" % (ENCODER, why, needle))

    others = []
    for d in SCAN:
        base = os.path.join(ROOT, d)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [n for n in dirnames if n not in (".git", "node_modules", "out", "frames")]
            for n in filenames:
                if not n.endswith((".py", ".sh", ".mjs", ".js")):
                    continue
                p = os.path.join(dirpath, n)
                if os.path.relpath(p, ROOT) in (ENCODER, os.path.join("gates", "encode_gate.py")):
                    continue
                try:
                    text = open(p, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                if ENCODER_RE.search(text):
                    others.append(os.path.relpath(p, ROOT))
    for f in SCAN_FILES:
        p = os.path.join(ROOT, f)
        if os.path.exists(p) and ENCODER_RE.search(open(p, encoding="utf-8", errors="ignore").read()):
            others.append(f)
    for o in others:
        fails.append("%s starts a video encoder itself - every delivery goes through %s" % (o, ENCODER))

    print("encode: %s pins yuv420p/High and probes its output; %d other encoder call(s) in the pipeline"
          % (ENCODER, len(others)))
    if fails:
        print("\nGATE encode: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("GATE encode: PASS - one encode path, pinned, and it refuses to write an unplayable file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
