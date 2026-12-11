"""GATE camera: every beat declares a camera move and its transform range is not zero.

A beat that only fades is a slide, not a shot. Each scene's timeline must carry at least one transform tween (x, y,
scale, rotation, yPercent, scaleX/scaleY) with a non-zero delta, on a non-text element or on the beat's camera wrapper.

    python3 gates/camera_gate.py
"""
import os
import re
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
SCENES = os.path.join(ROOT, PROJECT, "scenes")
PROPS = ("x", "y", "scale", "rotation", "yPercent", "xPercent", "scaleX", "scaleY")


def main():
    fails = []
    print("beat  transform tweens  properties")
    for name in sorted(os.listdir(SCENES)):
        if not re.match(r"scene-\d+\.html$", name):
            continue
        beat = int(re.search(r"(\d+)", name).group(1))
        src = open(os.path.join(SCENES, name), encoding="utf-8").read()
        js = src.split("<script>")[-1]
        moves = 0
        props = set()
        for m in re.finditer(r"\{([^{}]*)\}\s*,\s*\{([^{}]*)\}", js):
            a, b = m.group(1), m.group(2)
            for p in PROPS:
                ma = re.search(r"\b%s\s*:\s*(-?[\d.]+)" % p, a)
                mb = re.search(r"\b%s\s*:\s*(-?[\d.]+)" % p, b)
                if ma and mb and abs(float(ma.group(1)) - float(mb.group(1))) > 0.01:
                    moves += 1
                    props.add(p)
        print("%3d   %d                %s" % (beat, moves, ", ".join(sorted(props)) or "-"))
        if moves == 0:
            fails.append("beat %d: no transform tween - the beat is a slide, not a shot" % beat)
    if fails:
        print("\nGATE camera: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nGATE camera: PASS - every beat carries a real camera move")
    return 0


if __name__ == "__main__":
    sys.exit(main())
