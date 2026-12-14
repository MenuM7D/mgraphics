"""GATE visual density: the picture answers the voice often enough, scored the way the approved film was scored.

A film can pass every layout, contrast and word-sync gate and still be dull: the caption advances, the voice talks,
and the picture behind it has not changed for eleven seconds. This measures the picture itself, from the delivered
mp4, with the same method used on the approved reference film:

    ffmpeg -i <film> -vf fps=10,scale=64:114,format=gray   -> 10 frames a second, 64x114 gray
    diff = mean(|frame - previous frame|)                  -> one number per frame pair
    moving  when diff >= threshold                         -> the frame is not a held picture
    silence = consecutive non-moving frames

The bar is RELATIVE to the reference at the same threshold, never an absolute number remembered out of context.
The approved film is 86% "static" at the 1.0 threshold, so a threshold is only fair if the reference is scored with
it too: the declaration records the reference's numbers at every threshold the gate uses.

    <project>/gates/visual_density.json, or gates/visual_density.json in the repo
      thresholds: [1.0, 1.70]
      reference.at["1.0"]  = {moving_per_sec: 1.42, longest_silence_s: 4.20, mean_diff: 0.707, ...}
      reference.at["1.70"] = {moving_per_sec: 0.86, longest_silence_s: 6.60, mean_diff: 0.707, ...}

At each threshold the film must move at least as often as the reference and never hold a picture longer than it.
Mean frame difference is threshold independent and is compared once.

Raising the numbers by adding ambient motion is the failure mode this gate cannot catch: the reviewer still has to
see that each change explains the sentence it lands on. That is what sentence_element_gate.py is for.

    python3 gates/visual_density_gate.py --project projects/gpt63_astra
"""
import array
import glob
import json
import os
import subprocess
import sys

import _project

PROJECT = _project.path()
FPS = 10
W, H = 64, 114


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


def scored(diffs, thr):
    moving = [x >= thr for x in diffs]
    dur = len(diffs) / float(FPS)
    n_moving = sum(1 for m in moving if m)
    longest = cur = 0
    for m in moving:
        cur = 0 if m else cur + 1
        longest = max(longest, cur)
    return {"moving": n_moving, "moving_per_sec": n_moving / dur,
            "longest_silence_s": longest / float(FPS),
            "static_pct": 100.0 * (len(diffs) - n_moving) / len(diffs),
            "mean_diff": sum(diffs) / len(diffs)}


def declaration():
    """the project's own declaration if it has one, else the repo's copy of the reference numbers"""
    own = os.path.join(PROJECT, "gates", "visual_density.json")
    if os.path.exists(own):
        return own
    repo = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gates", "visual_density.json")
    return repo if os.path.exists(repo) else None


def main():
    decl_path = declaration()
    if not decl_path:
        print("FAIL visual-density: no gates/visual_density.json in the project and none in the repo - "
              "the gate does not know its thresholds")
        return 1
    print("declaration: %s" % os.path.relpath(decl_path))
    d = json.load(open(decl_path, encoding="utf-8"))
    ref = d.get("reference") or {}
    if not d.get("thresholds") or not ref.get("at"):
        print("FAIL visual-density: the declaration has no thresholds or no reference numbers to score against")
        return 1
    # a delivered film is a film with a measurement beside it. A fixture, a tone, a 1.5 s sample: all of them have an
    # mp4 and none of them is a film, so scoring them against the reference film's numbers would fail work that is
    # not a film at all. The marker is the measurement, not the file extension.
    if not os.path.exists(os.path.join(PROJECT, "alignment.json")):
        print("SKIP visual-density: %s is not a delivered film (no alignment.json) - there is nothing here to score "
              "against a spoken take" % os.path.relpath(PROJECT))
        return 77
    mp4s = sorted(glob.glob(os.path.join(PROJECT, "*.mp4"))) + sorted(glob.glob(os.path.join(PROJECT, "out", "*.mp4")))
    if not mp4s:
        # a skip is not a pass: preflight counts 77 as stood-down and prints this line, and the workflow turns it into
        # a warning annotation, so a project with no rendered film is never reported as measured
        print("SKIP visual-density: no mp4 in %s - there is no delivered picture to measure" % PROJECT)
        return 77
    mp4 = mp4s[-1]
    diffs = measure(mp4)
    # five seconds is the floor, not ten: the golden pilot is nine seconds by design, and a gate that refuses to
    # score a short film is a gate that can never be proved on the smallest real film in the repo
    if len(diffs) < FPS * 5:
        print("FAIL visual-density: %d frame pairs decoded from %s" % (len(diffs), os.path.basename(mp4)))
        return 1
    dur = len(diffs) / float(FPS)
    print("measured on %s: %d frames, %.1f s at %d fps, %dx%d gray" % (os.path.basename(mp4), len(diffs), dur, FPS, W, H))
    print("reference: %s (md5 %s), measured %s" % (ref.get("film", "?"), ref.get("md5", "?")[:12], ref.get("measured", "?")))

    fails = []
    for thr in d["thresholds"]:
        r = (ref.get("at") or {}).get(str(thr)) or (ref.get("at") or {}).get("%.2f" % thr)
        if not r:
            fails.append("no reference numbers recorded at threshold %.2f - a threshold without its reference score "
                         "would fail work the reference itself would fail" % thr)
            continue
        s = scored(diffs, thr)
        print("  at %.2f: moving %.2f/s (ref %.2f)   longest silence %.2f s (ref %.2f)   static %.1f%%   mean diff %.3f (ref %.3f)"
              % (thr, s["moving_per_sec"], r["moving_per_sec"], s["longest_silence_s"], r["longest_silence_s"],
                 s["static_pct"], s["mean_diff"], r["mean_diff"]))
        if s["moving_per_sec"] < r["moving_per_sec"]:
            fails.append("at %.2f: %.2f moving frames/s is under the reference's %.2f/s - stretches hold one picture "
                         "while the voice talks" % (thr, s["moving_per_sec"], r["moving_per_sec"]))
        if s["longest_silence_s"] > r["longest_silence_s"]:
            fails.append("at %.2f: longest visual silence %.2f s is over the reference's %.2f s"
                         % (thr, s["longest_silence_s"], r["longest_silence_s"]))
        if s["mean_diff"] < r["mean_diff"]:
            fails.append("at %.2f: mean frame difference %.3f is under the reference's %.3f - the picture is too still overall"
                         % (thr, s["mean_diff"], r["mean_diff"]))
    if fails:
        for f in fails:
            print("FAIL visual-density: " + f)
        return 1
    print("PASS visual-density: at every threshold the film moves at least as often as the approved reference and "
          "never holds a picture longer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
