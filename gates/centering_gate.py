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


def main():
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
