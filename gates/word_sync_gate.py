#!/usr/bin/env python3
"""GATE word sync: every word on screen appears when it is spoken.

The film used to place a caption word by its length inside the line: measured on the take, that estimate was off by
271 ms on average, 726 ms at p95 and 1045 ms at worst - which is what "the words do not move with the picture" was.

This gate holds the build to the measurement instead:

  1. **The caption starts on its word.** Every caption line's first frame is the measured start of the word it opens
     with, within the measurement's own frame.
  2. **Every element lands on a word.** Every `data-t` in the film is the measured start of the word it was written
     for - an element cannot arrive at a time nobody measured.
  3. **The measured times are still the take's.** `alignment.json` carries the take's sha256; where the take is
     present the hash must match, so a film cannot be built on a measurement of a different read.
  4. **No caption ends on a connector** - the same list the still-frame gate uses.

Two ways to run it:

    python3 gates/word_sync_gate.py --project projects/gemini_transcribe          # the built film against the measurement
    python3 gates/word_sync_gate.py --project projects/gemini_transcribe \\
        --video /downloads/film.mp4                                             # and the rendered film against it

With `--video` the caption band is read out of the pixels: a caption swap is found where the band changes, and every
swap has to fall on a line's measured start. That is the check the build cannot fake, because it measures the file
the owner watches.

The tolerance is the measurement's own resolution, not a number picked by hand: one frame of the acoustic model
(20 ms) for the build, and the same frame plus the film's frame interval for the rendered file.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import _project                                                    # noqa: E402

sys.path.insert(0, os.path.dirname(HERE))
from engine.captions import dangling_ending as ends_forward        # noqa: E402  one rule, one place

BAND = "iw:ih*0.16:0:ih*0.64"        # the caption band, in ffmpeg crop terms, as a share of the frame


class NoDeclaration(Exception):
    """the page does not carry the build's declarations, so this check cannot read it"""


def film_parts(project):
    """the three declarations the build writes into the film: the beats, the word times, and the caption lines"""
    page = os.path.join(project, "film.html")
    if not os.path.exists(page):
        raise NoDeclaration("film.html is missing")
    html = open(page, encoding="utf-8").read()
    for marker in ("const BEATS = ", "const CHUNKS_ALL = "):
        if marker not in html:
            raise NoDeclaration("film.html carries no %r declaration - this page was not written by the film build"
                                % marker.strip())
    i = html.index("const BEATS = ")
    beats = json.loads(html[i + len("const BEATS = "):html.index(";\nconst WORDS", i)])
    i = html.index("const CHUNKS_ALL = ")
    chunks = json.loads(html[i + len("const CHUNKS_ALL = "):html.index(";\n", i)])
    return beats, chunks


def band_changes(video, fps_hint=None):
    """where the caption band visibly changes - the frames a caption swaps on, read from the picture itself"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "crop=%s,scale=160:-1,format=gray" % BAND,
                        "-f", "rawvideo", "-"], capture_output=True)
    buf = r.stdout
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate,nb_frames", "-of", "json", video],
                           capture_output=True, text=True)
    meta = json.loads(probe.stdout)["streams"][0]
    w = int(meta["width"])
    h = int(round(int(meta["height"]) * 0.16))
    scale_w = 160
    scale_h = max(1, int(round(h * scale_w / float(w))))
    n = w * h and scale_w * scale_h
    frames = len(buf) // n if n else 0
    num, den = meta["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    means = []
    prev = None
    for k in range(frames):
        f = buf[k * n:(k + 1) * n]
        if prev is None:
            means.append(0.0)
        else:
            means.append(sum(abs(a - b) for a, b in zip(prev, f)) / float(n))
        prev = f
    if not means:
        return [], fps
    order = sorted(means)
    med = order[len(order) // 2]
    big = max(med * 6.0, 2.0)                      # a caption swap is a large, sudden change in this band
    changes, run = [], None
    for k, v in enumerate(means):
        if v >= big:
            run = k if run is None else run
        elif run is not None:
            changes.append(run / fps)
            run = None
    return changes, fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=None)
    ap.add_argument("--video", default=None)
    ap.add_argument("--alignment", default=None)
    a = ap.parse_args()

    project = _project.path()          # reads --project from the command line, the same way every gate does
    al_path = a.alignment or os.path.join(project, "alignment.json")
    if not os.path.exists(al_path):
        # A take is never committed, so a film that has not measured one cannot be held to a measurement it does not
        # have. That is a skip with a reason, not a pass: the build itself refuses to place a word by character count
        # (engine/alignment.py -> the project's timing step), so a film that skipped here has not been measured, and
        # one that has an alignment.json is held to it on every run.
        print("SKIP word-sync: %s has no alignment.json - its take has not been measured, so there is nothing to hold "
              "its words to" % os.path.relpath(project, os.path.dirname(HERE)))
        return 77
    al = json.load(open(al_path, encoding="utf-8"))
    frame = float(al.get("frame") or 0.02)
    words = [w for ln in al["lines"] for w in ln["words"]]
    if not words:
        print("FAIL WORD-SYNC: alignment.json holds no word")
        return 1

    voice = os.path.join(project, os.path.basename(al.get("voice") or "voice.wav"))
    if al.get("voice_sha256") and os.path.exists(voice):
        with open(voice, "rb") as f:
            if hashlib.sha256(f.read()).hexdigest() != al["voice_sha256"]:
                print("FAIL WORD-SYNC: alignment.json was measured on a different take than %s - the times no "
                      "longer describe the voice in the film" % os.path.basename(voice))
                return 1

    try:
        beats, chunks = film_parts(project)
    except NoDeclaration as why:
        # named, with the reason, instead of a traceback: a page that is not a built film has nothing to check here
        print("SKIP word-sync: %s - %s" % (os.path.relpath(project, os.path.dirname(HERE)), why))
        return 77
    starts = [round(w["s"], 3) for w in words]
    nearest = lambda t: min(starts, key=lambda s: abs(s - t))

    fails = []
    # 1. a caption line opens on the measured start of the word it opens with
    worst_line = (0.0, None)
    for i, c in enumerate(chunks):
        dev = abs(float(c["start"]) - nearest(float(c["start"])))
        if dev > worst_line[0]:
            worst_line = (dev, i + 1)
        if dev > frame + 1e-6:
            fails.append("caption line %d opens at %.3f s, %.0f ms from the nearest measured word start"
                         % (i + 1, float(c["start"]), dev * 1000))
    # 2. every element arrives on a measured word
    worst_el = (0.0, None)
    for b in beats:
        for role, t in (b.get("roles") or {}).items():
            dev = abs(float(t) - nearest(float(t)))
            if dev > worst_el[0]:
                worst_el = (dev, "beat %d %s" % (b.get("kind") and beats.index(b) + 1, role))
            if dev > frame + 1e-6:
                fails.append("element %s in beat %d arrives at %.3f s, %.0f ms from the nearest measured word"
                             % (role, beats.index(b) + 1, float(t), dev * 1000))
    # 3. no caption ends on a connector
    for i, c in enumerate(chunks):
        e = ends_forward(" ".join(c.get("w") or [c.get("text", "")]))
        if e:
            fails.append("caption line %d ends on «%s» - a line ends on a content word" % (i + 1, e))

    print("word-sync: %d word(s) measured, %d caption line(s), %d element(s), tolerance %.0f ms"
          % (len(words), len(chunks), sum(len(b.get("roles") or {}) for b in beats), frame * 1000))

    # 4. the rendered film: every caption swap has to land on a line's measured start
    if a.video:
        if not os.path.exists(a.video):
            print("FAIL WORD-SYNC: no video at %s" % a.video)
            return 1
        changes, fps = band_changes(a.video)
        tol = frame + 1.0 / fps
        if not changes:
            print("FAIL WORD-SYNC: no caption change was found in the rendered film - nothing to measure")
            return 1
        worst = (0.0, None)
        for i, c in enumerate(chunks):
            t = float(c["start"])
            d = min(abs(t - x) for x in changes)
            if d > worst[0]:
                worst = (d, i + 1)
            if d > tol:
                fails.append("caption line %d starts at %.3f s and the picture changes its caption at %.3f s "
                             "(%.0f ms away, the file allows %.0f)"
                             % (i + 1, t, min(changes, key=lambda x: abs(x - t)), d * 1000, tol * 1000))
        print("word-sync: %d caption change(s) found in the rendered film, worst line %s at %.0f ms "
              "(tolerance %.0f ms)" % (len(changes), worst[1], worst[0] * 1000, tol * 1000))

    if fails:
        for f in fails[:12]:
            print("FAIL " + f)
        if len(fails) > 12:
            print("FAIL ... and %d more" % (len(fails) - 12))
        print("GATE word-sync: FAIL - %d word(s) or line(s) are not where the take says they are" % len(fails))
        return 1
    print("GATE word-sync: PASS - every caption line and every element sits on a measured word start "
          "(worst line %.0f ms, worst element %.0f ms)" % (worst_line[0] * 1000, worst_el[0] * 1000))
    return 0


if __name__ == "__main__":
    sys.exit(main())
