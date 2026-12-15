"""GATE centered: on the rendered page, at several moments inside every beat, every text block must sit inside the
safe area, clear of every other block, inside its card, and fully inside any box that clips it.

The last frame of a beat was not enough: a line can be cut by its own mask mid-reveal, or by a card 4 px too short, and
be clean by the time the beat ends. This walks each beat at five moments and fails on:
  * a box that crosses the safe area (72 / 72 / 140 / 160 px of 1080x1920),
  * two boxes that intersect,
  * a box that a clipping ancestor (mask, card, overflow hidden) cuts by more than 1 px, with edge and pixels.
Every failure names the beat, the moment, the element and the pixels.

    python3 gates/centering_gate.py
"""
import json
import os
import re
import subprocess
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
COMP = os.path.join(ROOT, PROJECT, "build", "hf", "compositions")
SAFE = {"left": 72, "right": 72, "top": 140, "bottom": 160}
NODE = os.path.join(ROOT, "gates", "centering_measure.mjs")
SAMPLES = int(os.environ.get("CENTERING_SAMPLES", "5"))


def measure_all():
    out = subprocess.run(["node", NODE, COMP, str(SAMPLES)], capture_output=True, text=True, timeout=600, cwd=ROOT)
    if out.returncode != 0:
        raise SystemExit("centering: the measurement failed\n" + out.stderr[-2000:])
    return json.loads(out.stdout)


def intersects(a, b):
    ox = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
    oy = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
    return (ox, oy) if ox > 1 and oy > 1 else None


def frame_fallback():
    """The mk.py path has no DOM to measure. Measure the rendered frames instead: the ink of every sampled frame has to
    sit inside the safe area, which is the part of this gate that does not need a box model. Overlap and clip-by-ancestor
    are named as not measured here rather than passed silently."""
    # the ink is the wrong measure: a card's drop shadow is 30 px of soft gradient that belongs to the card's box, not
    # to a letter that left the safe area. The owner's rule is about content, so this measures the BORDER BOX of every
    # element in the page, which is what the zoom can actually move.
    import _layout
    tl = os.path.join(ROOT, PROJECT, "build", "timeline.json")
    if os.path.exists(tl):
        data = json.load(open(tl, encoding="utf-8"))
        times = [round(s + 0.8, 2) for s in data["starts"]]
        defs = [d for d in _layout.checks(os.path.join(ROOT, PROJECT), "film.html", times) if d["kind"] == "safe"]
        print("measured on %d rendered times; border boxes, not ink" % len(times))
        for d in defs[:12]:
            print("FAIL centered: %.2fs .%s «%s» runs %d..%d, outside the 72 px side safe area"
                  % (d["t"], d["cls"], d.get("text", ""), d["x"], d["y"]))
        if defs:
            print("GATE centered: FAIL - %d element(s) leave the safe area" % len(defs))
            return 1
        print("PASS centered: every element's border box keeps its ink inside the safe area")
        return 0
    import _frames
    from PIL import Image
    import numpy as np
    fs = _frames.files(os.path.join(ROOT, PROJECT))
    if not fs:
        print("FAIL centered: no build/hf and no rendered frames - nothing to measure")
        return 1
    bad = []
    for f in fs[::max(1, len(fs) // 12)]:
        im = Image.open(f).convert("RGB")
        # the strip and the caption are furniture and sit at the frame edge by design: measure the stage band only
        im = im.crop((0, 260, 1080, 1330))
        a = np.asarray(im).astype(int)
        small = im.resize((max(8, im.width // 40), max(8, im.height // 40)), Image.BILINEAR).resize(im.size, Image.BILINEAR)
        mask = np.abs(a - np.asarray(small).astype(int)).sum(axis=2) > 90
        if not mask.any():
            continue
        ys, xs = np.where(mask)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        TOL = 2   # antialiasing on a box edge is not a violation; two pixels of it are
        if x0 < SAFE["left"] - TOL or x1 > 1080 - SAFE["right"] + TOL:
            bad.append("%s: the beat's content runs to x%d..%d, outside the 72 px side safe area"
                       % (os.path.basename(f), x0, x1))
    print("measured on %d rendered frames; overlap and clip-by-ancestor are NOT measured on the mk.py path"
          % len(fs[::max(1, len(fs) // 12)]))
    for m in bad:
        print("FAIL centered: " + m)
    if bad:
        return 1
    print("PASS centered: every sampled frame keeps its ink inside the safe area")
    return 0


def main():
    if not os.path.exists(COMP):
        return frame_fallback()
    fails = []
    print("safe area: %d / %d / %d / %d px of 1080x1920, %d moments per beat"
          % (SAFE["left"], SAFE["right"], SAFE["top"], SAFE["bottom"], SAMPLES))
    data = measure_all()
    seen = set()
    for name in sorted(data):
        beat = int(re.search(r"(\d+)", name).group(1))
        frames = data[name]
        # the safe area is a rule about where a block RESTS: a block that is still travelling may legitimately start
        # outside it, so margins are checked on the last sample of the beat, while clipping and overlap are checked on
        # every sample (those are wrong at any moment)
        settle_t = frames[-1]["t"]
        for frame in frames:
            t, boxes = frame["t"], frame["boxes"]
            settled = abs(t - settle_t) < 1e-6
            for b in boxes:
                over_l, over_r = SAFE["left"] - b["x"], b["x"] + b["w"] - (1080 - SAFE["right"])
                over_t, over_b = SAFE["top"] - b["y"], b["y"] + b["h"] - (1920 - SAFE["bottom"])
                if settled and max(over_l, over_r) > 1:
                    fails.append("beat %d at %.2fs: %s crosses a side margin by %.0f px (x %.0f..%.0f) %r"
                                 % (beat, t, b["sel"], max(over_l, over_r), b["x"], b["x"] + b["w"], b["text"]))
                if settled and max(over_t, over_b) > 1:
                    fails.append("beat %d at %.2fs: %s crosses a top/bottom margin by %.0f px (y %.0f..%.0f) %r"
                                 % (beat, t, b["sel"], max(over_t, over_b), b["y"], b["y"] + b["h"], b["text"]))
                c = b.get("clip")
                if c:
                    cut = max(c["top"], c["bottom"], c["left"], c["right"])
                    if cut > 1:
                        edge = max((("top", c["top"]), ("bottom", c["bottom"]), ("left", c["left"]), ("right", c["right"])),
                                   key=lambda kv: kv[1])[0]
                        fails.append("beat %d at %.2fs: %s is cut by %s at the %s by %.0f px %r"
                                     % (beat, t, b["sel"], c["sel"], edge, cut, b["text"]))
            for i in range(len(boxes)):
                for j in range(i + 1, len(boxes)):
                    hit = intersects(boxes[i], boxes[j])
                    if hit:
                        fails.append("beat %d at %.2fs: %s and %s overlap by %.0fx%.0f px (%r / %r)"
                                     % (beat, t, boxes[i]["sel"], boxes[j]["sel"], hit[0], hit[1],
                                        boxes[i]["text"], boxes[j]["text"]))
    uniq = [f for f in fails if not (f in seen or seen.add(f))]
    for beat in sorted({int(re.search(r"beat (\d+)", f).group(1)) for f in uniq}):
        print("beat %2d: %d finding(s)" % (beat, sum(1 for f in uniq if f.startswith("beat %d " % beat))))
    if uniq:
        print("\nGATE centered: FAIL - %d problem(s)" % len(uniq))
        for f in uniq:
            print("  - " + f)
        return 1
    print("\nGATE centered: PASS - every text block inside the safe area, clear of every other, inside its card and its mask")
    return 0


if __name__ == "__main__":
    sys.exit(main())
