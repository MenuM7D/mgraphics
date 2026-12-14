"""GATE sentence element: every spoken sentence has a real change in the picture, measured on the pixels.

The rule is the owner's: the motion has to explain every part the voice talks about. It may not be a still picture
with a voice over it. The unit is the SPOKEN SENTENCE - not the caption line, not the beat.

This gate does not trust declarations. An element that declares the right word and then sits still is exactly the
film that was rejected, so the pass is measured on the delivered mp4 with the same method as the density gate:

    ffmpeg -i <film> -vf fps=10,scale=64:114,format=gray  -> 10 frames a second, 64x114 gray
    diff = mean(|frame - previous frame|)                 -> one number per frame pair, at time i/10

For every spoken sentence in alignment.json, over [start - 0.3 s, end + 0.3 s]:

    moving frames   how many frame pairs clear the threshold (a real change, not compression noise)
    max diff        the largest single change in the window
    longest still   the longest run of non-moving frames inside the sentence

A sentence passes when it has at least one moving frame AND never holds a picture longer than the approved reference
does (its 4.20 s at the same 1.0 threshold). A sentence with no change is named by its own text and its window.

data-t in film.html is read only to REPORT which element was supposed to react. It is never the evidence.

    python3 gates/sentence_element_gate.py --project projects/gpt63_astra
"""
import array
import glob
import json
import os
import re
import subprocess
import sys

import _project

PROJECT = _project.path()
FPS = 10
W, H = 64, 114
SLACK = 0.30
SPLIT = re.compile(r"[.!?؟]+")


def measure(mp4):
    cmd = ["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=%d,scale=%d:%d,format=gray" % (FPS, W, H),
           "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    prev, diffs = None, []
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        cur = array.array("h", bytes(2 * n))
        for i in range(n):
            cur[i] = buf[i]
        if prev is not None:
            s = 0
            for i in range(n):
                s += abs(cur[i] - prev[i])
            diffs.append(s / float(n))
        prev = cur
    p.wait()
    return diffs


def sentences(alignment):
    out = []
    for line in alignment.get("lines") or []:
        words = line.get("words") or []
        if not words:
            continue
        cur = []
        for w in words:
            cur.append(w)
            if SPLIT.search(w.get("w", "")):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def declaration():
    """the project's own declaration if it has one, else the repo's copy of the reference numbers"""
    own = os.path.join(PROJECT, "gates", "visual_density.json")
    if os.path.exists(own):
        return own
    repo = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gates", "visual_density.json")
    return repo if os.path.exists(repo) else None


def main():
    film = os.path.join(PROJECT, "film.html")
    align = os.path.join(PROJECT, "alignment.json")
    decl = declaration()
    if not decl:
        print("FAIL sentence-element: no gates/visual_density.json in the project and none in the repo")
        return 1
    print("declaration: %s" % os.path.relpath(decl))
    d = json.load(open(decl, encoding="utf-8"))
    # no film at all is a skip; a delivered film with no measured words is a failure, because then nothing on the
    # page can be held to the sentence it is supposed to answer
    mp4s = sorted(glob.glob(os.path.join(PROJECT, "*.mp4"))) + sorted(glob.glob(os.path.join(PROJECT, "out", "*.mp4")))
    if not mp4s:
        print("SKIP sentence-element: no mp4 in %s - there is no delivered picture to measure" % PROJECT)
        return 77
    if not os.path.exists(align):
        # same marker as the density gate: no measurement means this is not a delivered film, so it is stood down
        # with a reason instead of being scored against a take it never had
        print("SKIP sentence-element: %s is not a delivered film (no alignment.json) - there is no spoken take to "
              "hold its sentences to" % os.path.relpath(PROJECT))
        return 77
    ref = ((d.get("reference") or {}).get("at") or {}).get("1.0") or {}
    thr = 1.0
    max_still = float(ref.get("longest_silence_s") or 4.20)
    mp4 = mp4s[-1]
    diffs = measure(mp4)
    if len(diffs) < FPS * 5:
        print("FAIL sentence-element: %d frame pairs decoded from %s" % (len(diffs), os.path.basename(mp4)))
        return 1

    # film.html is only read to name the element that was supposed to react: it is never the evidence, so a missing
    # page does not stop the measurement
    page = open(film, encoding="utf-8").read() if os.path.exists(film) else ""
    declared = sorted(set(float(x) for x in re.findall(r'data-t=\\?"([0-9.]+)', page)))
    alignment = json.load(open(align, encoding="utf-8"))
    lines = sentences(alignment)
    if not lines:
        print("FAIL sentence-element: alignment.json has no measured words")
        return 1

    print("measured on %s: %d frames, %.1f s at %d fps, %dx%d gray, moving threshold %.2f, still cap %.2f s"
          % (os.path.basename(mp4), len(diffs), len(diffs) / float(FPS), FPS, W, H, thr, max_still))
    bad, ok = [], 0
    for ws in lines:
        t0 = max(0.0, min(w["s"] for w in ws) - SLACK)
        t1 = min(len(diffs) / float(FPS), max(w["e"] for w in ws) + SLACK)
        i0, i1 = int(t0 * FPS), int(t1 * FPS)
        win = diffs[i0:i1] or [0.0]
        moving = [x >= thr for x in win]
        n_mov = sum(1 for m in moving if m)
        longest = cur = 0
        for m in moving:
            cur = 0 if m else cur + 1
            longest = max(longest, cur)
        exp = [t for t in declared if t0 <= t <= t1]
        text = " ".join(w["w"] for w in ws)
        ratio = 100.0 * n_mov / len(win)
        line = ("  %.2f-%.2f s  moving %d/%d (%.0f%%)  max %.2f  longest still %.2f s  declared %d"
                % (t0, t1, n_mov, len(win), ratio, max(win), longest / float(FPS), len(exp)))
        if n_mov == 0 or longest / float(FPS) > max_still:
            bad.append((t0, t1, text, n_mov, longest / float(FPS)))
            print("  MISS " + line + "  :: " + text[:60])
        else:
            ok += 1
            print("  ok   " + line)
    print("spoken sentences %d, with a measured change %d, without %d, declared elements %d"
          % (len(lines), ok, len(bad), len(declared)))
    if bad:
        for t0, t1, text, n_mov, longest in bad:
            print("FAIL sentence-element: %.2f-%.2f s - %d moving frames, %.2f s of held picture: %s"
                  % (t0, t1, n_mov, longest, text[:90]))
        return 1
    print("PASS sentence-element: every spoken sentence changes the picture in its own window and never holds longer "
          "than the approved reference")
    return 0


if __name__ == "__main__":
    sys.exit(main())
