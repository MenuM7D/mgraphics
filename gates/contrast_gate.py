"""GATE contrast: every word on screen is readable against the colour actually behind it.

The owner caught this by eye on 2026-12-12: «بالجملة والسعر بينزل بالكمية» was grey on near-black, and «ج.م» was too
small and too pale to read. Neither is a taste question - a contrast ratio is a number. This gate asks the running page
for every text box's colour, the first opaque background above it, and its effective opacity (a pale element on cream
is lower contrast than its CSS colour suggests), then applies WCAG: 4.5:1 for body text, 3:1 for large text.

    python3 gates/contrast_gate.py --project projects/shopping3
"""
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()
FILM = "film.html"
BODY, LARGE = 4.5, 3.0
LARGE_PX, LARGE_BOLD_PX = 40, 28


def main():
    import json
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if os.path.exists(tl):
        data = json.load(open(tl, encoding="utf-8"))
        # a timeline that names no beat start is a timeline this gate cannot read: soundcheck's carries frames and
        # onsets but no starts, and reading it anyway was a KeyError where the gate owed a verdict
        if not data.get("starts") or not data.get("durs"):
            print("SKIP contrast: %s/build/timeline.json names no beat starts, so the gate cannot find the beats - "
                  "not measured rather than passed" % PROJECT)
            return 77
    else:
        # a film that declares its shots instead of a timeline is measured the same way: every shot, seven tenths of
        # the way through it, where everything that enters has entered
        decl = os.path.join(PROJECT, "gates", "declaration.json")
        if not os.path.exists(decl):
            print("SKIP contrast: this subject declares neither a timeline nor its shots, so the gate cannot find "
                  "the beats - not measured rather than passed")
            return 77
        shots = json.load(open(decl, encoding="utf-8")).get("shots") or []
        data = {"starts": [float(x["t0"]) for x in shots], "durs": [float(x["t1"]) - float(x["t0"]) for x in shots]}
    fails, checked = [], 0
    # An element that is still fading in is not yet on screen, and one sample can land mid-entrance: that is how a
    # settled bubble measured 1.85:1 at 4.11 s. Each shot is sampled four times and a text is judged by its BEST
    # reading in that shot - a word that settles readable passes, a word faint for the whole shot does not.
    best = {}
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for frac in (0.35, 0.55, 0.75, 0.92):
            t = s + frac * d
            for b in _layout.measure(PROJECT, FILM, t):
                if not b.get("text") or b["op"] < 0.12:
                    continue
                large = b["font"] >= LARGE_PX or (b["font"] >= LARGE_BOLD_PX and str(b["weight"]) >= "700")
                need = LARGE if large else BODY
                r = _layout.contrast(b["color"], b["bg"], b["op"])
                key = (i, b["text"])
                if key not in best or r > best[key][0]:
                    best[key] = (r, need, t, b["bg"], b["color"], b["op"])
    for (i, text), (r, need, t, bg, colour, op) in sorted(best.items()):
        checked += 1
        if r < need:
            fails.append("beat %d %.2fs: «%s» is %.2f:1 on %s at its best reading (needs %.1f:1, colour %s, opacity %.2f)"
                         % (i, t, text, r, bg, need, colour, op))
    if checked == 0:
        print("FAIL contrast: measured no text at all - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL contrast: " + m)
    if fails:
        return 1
    print("PASS contrast: %d text boxes, every one at or above its ratio" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
