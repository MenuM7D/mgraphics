#!/usr/bin/env python3
"""Build the golden pilot: the smallest real film the two picture gates can be proved on every push.

The repo keeps no produced file, so this renders the pilot from film.html each time it is needed. Nine seconds,
1080x1920, 60 fps, one block that travels the whole time, and three caption lines that swap on the first measured
word of the line. It exists so a gate that measures the delivered picture is never "proved" on a fixture that is not
a film, and so a broken gate is caught here instead of on a real delivery.

    python3 fixtures/golden_pilot/make.py            # -> fixtures/golden_pilot/master.mp4
"""
import glob
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))


def main():
    out = os.path.join(HERE, "master.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        frames = os.path.join(tmp, "frames")
        os.makedirs(frames)
        subprocess.run(["node", os.path.join(REPO, "gates", "frames.mjs"),
                        os.path.join(HERE, "film.html"), "9", "60", frames, "1080", "1920"], check=True)
        n = len(glob.glob(os.path.join(frames, "*.png")))
        if n < 500:
            sys.exit("REFUSED: the capturer produced %d frames, a 9 s 60 fps film needs 540" % n)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60",
                        "-i", os.path.join(frames, "f%05d.png"),
                        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-shortest",
                        "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "96k", out], check=True)
    print("built %s (%.1f MB, 9.0 s)" % (os.path.relpath(out, REPO), os.path.getsize(out) / 1e6))


if __name__ == "__main__":
    main()
