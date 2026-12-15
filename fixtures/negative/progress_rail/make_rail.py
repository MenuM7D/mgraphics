"""The negative clip the no-progress gate is proved against, made here instead of kept in the repo.

A film is not allowed in this repo (docs/RULES.md), and a fixture that proves a gate works has to exist on every run,
so the clip is built at the moment it is needed: 3 s at 60 fps of a dark frame whose only content is one flat bar that
grows from 60 px to 996 px. That is exactly the device the owner stopped the shopping film for.

The bar sits at y=700, above the caption band. `no_progress_gate` ignores anything at or below CAPTION_TOP (1330),
because a line of caption type grows word by word and reading that as a progress bar would be the gate punishing
something natural. This clip used to draw its bar at y=1500 - inside that band - so the gate was right to ignore it and
the "negative" proved nothing. A negative has to be a bar where a bar can be.

    python3 fixtures/negative/progress_rail/make_rail.py     # writes rail.mp4 next to this file
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, SECS = 1080, 1920, 60, 3
BAR_Y, BAR_H = 700, 4
START, END = 60, 996


def main():
    out = os.path.join(HERE, "rail.mp4")
    frames = FPS * SECS
    for i in range(frames):
        im = Image.new("RGB", (W, H), (0x17, 0x12, 0x11))
        w = START + (END - START) * i // (frames - 1)
        ImageDraw.Draw(im).rectangle([72, BAR_Y, 72 + w, BAR_Y + BAR_H - 1], fill=(0x76, 0xB9, 0x00))
        im.save(os.path.join(HERE, "_f%04d.png" % i))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(HERE, "_f%04d.png"),
                    "-pix_fmt", "yuv420p", "-c:v", "libx264", out], check=True)
    for i in range(frames):
        os.remove(os.path.join(HERE, "_f%04d.png" % i))
    print("wrote", out)


if __name__ == "__main__":
    sys.exit(main())
