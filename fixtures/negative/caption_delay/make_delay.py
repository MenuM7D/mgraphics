"""The negative the word/shot sync gate is proved against: the golden pilot with its captions off their word.

A gate that has only ever been seen to pass has not been seen to measure anything. The owner asked for the controlled
case rather than the promise: take the proof film, move the captions and nothing else, and the gate has to refuse it
and say which way the film drifted. «البوابة لازم ترفضه وتطلّع الإزاحة في الاتجاه الصح (+250 مش −250)».

So this builds the pilot's page with every caption line shifted by a deliberate delay - the scene, the block and the
audio are untouched - and declares the ORIGINAL word times in alignment.json. The film is late; the declaration is
right; the gate's job is to see the difference and name it.

    python3 fixtures/negative/caption_delay/make_delay.py /tmp/delayed 250     # captions 250 ms late
    python3 fixtures/negative/caption_delay/make_delay.py /tmp/early -250      # captions 250 ms early

writes film.html, alignment.json and master.mp4 into the directory it is given, and prints the offset it built.
Nothing here lives in the repo: a film is built when it is needed, never committed.
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# ceilings that end a hang instead of letting the job sit in it (22 December: ten minutes, browser open,
# no verdict)
FRAMES_TIMEOUT_S = 900
ENCODE_TIMEOUT_S = 180

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
PILOT = os.path.join(REPO, "fixtures", "golden_pilot")
DUR, FPS, W, H = 9.0, 60, 1080, 1920


def main():
    outdir = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "delayed")
    delay_ms = float(sys.argv[2]) if len(sys.argv) > 2 else 250.0
    shift = delay_ms / 1000.0
    page = open(os.path.join(PILOT, "film.html"), encoding="utf-8").read()
    m = re.search(r"var LINES = (\[.*?\]);", page)
    if not m:
        sys.exit("REFUSED: the pilot's page has no LINES array, so there is no caption time to move")
    lines = json.loads(m.group(1))
    moved = [[round(float(t) + shift, 3), text] for t, text in lines]
    page = page[:m.start(1)] + json.dumps(moved) + page[m.end(1):]
    os.makedirs(outdir, exist_ok=True)
    open(os.path.join(outdir, "film.html"), "w", encoding="utf-8").write(page)
    # the declaration is the pilot's own: the words did not move, the captions did. A fixture that moved both would
    # prove nothing - the gate would find the film in sync with a lie.
    shutil.copy(os.path.join(PILOT, "alignment.json"), os.path.join(outdir, "alignment.json"))
    with tempfile.TemporaryDirectory() as tmp:
        frames = os.path.join(tmp, "frames")
        os.makedirs(frames)
        try:
            subprocess.run(["node", os.path.join(REPO, "gates", "frames.mjs"), os.path.join(outdir, "film.html"),
                            str(int(DUR)), str(FPS), frames, str(W), str(H)], check=True, timeout=FRAMES_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            sys.exit("REFUSED: the capturer did not finish in %d s and was killed - the fixture is not measured "
                     "rather than left hanging" % FRAMES_TIMEOUT_S)
        n = len(glob.glob(os.path.join(frames, "*.png")))
        if n < 500:
            sys.exit("REFUSED: the capturer produced %d frames, a 9 s 60 fps film needs 540" % n)
        try:
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i",
                            os.path.join(frames, "%04d.png"), "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p",
                            os.path.join(outdir, "master.mp4")], check=True, timeout=ENCODE_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            sys.exit("REFUSED: the encoder did not finish in %d s and was killed" % ENCODE_TIMEOUT_S)
    print("built %s: every caption opens %+.0f ms %s the word it declares (%s)"
          % (outdir, delay_ms, "after" if delay_ms > 0 else "before",
             ", ".join("%.2f" % t for t, _ in moved)))


if __name__ == "__main__":
    sys.exit(main())
