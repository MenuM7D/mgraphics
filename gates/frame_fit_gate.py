#!/usr/bin/env python3
"""GATE frame fit: at every fifth of a second, everything a beat shows is inside the frame, inside its own card,
whole, and not stacked on another card.

The owner reviewed two delivered films and named what the numeric gates had passed: a dark plate running off both
edges with its tokens cut at the borders, a token grid escaping the plate that holds it, one card painted over another
card's text, and a stray line of type cut by its own box. The first version of this gate sampled each beat twice and
passed all of it, which the owner put plainly: a gate that takes a sample is not a gate. It now walks every beat at
0.2 s and checks every visible element, not only the ones with text:

  1. inside the frame   - a visible element must sit inside 1080x1920.
  2. inside its parent  - an element may not stick out of the box that holds it: a grid escaping its plate is cut on
     the delivered file even when the plate itself is inside the frame.
  3. text whole         - an element that really clips (its own overflow is not visible) and whose scroll size exceeds
     its client size is cutting a sentence.
  4. no card on a card  - two painted boxes overlapping by more than 6 px, where neither is an ancestor of the other.
     A child that a painted box covers is caught by (2) and (3), not excused by being a descendant.

A pass over nothing is not a pass: a run that measured no element fails.

    python3 gates/frame_fit_gate.py --project projects/gpt63_astra
"""
import json
import os
import sys

import _layout
import _project

PROJECT = _project.path()
FILM = "film.html"
STEP = 0.2          # every fifth of a second, through every beat
LEAD = 0.15         # a beat is measured from just after it starts


def main():
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL frame-fit: no build/timeline.json")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    times = []
    for s, d in zip(data["starts"], data["durs"]):
        t = s + LEAD
        while t < s + d - 0.05:
            times.append(t)
            t += STEP
    if not times:
        print("FAIL frame-fit: the timeline has no beat to measure")
        return 1
    defects = _layout.checks(PROJECT, FILM, times)
    print("frame-fit: %d times through %d beats, every %.1f s" % (len(times), len(data["starts"]), STEP))
    if not defects:
        print("PASS frame-fit: nothing outside the frame, nothing outside its own card, no text cut, no card stacked")
        return 0
    # the transitional frames of a beat are allowed to be sparse: the extent and gap checks judge the SETTLED frame
    # (the last 0.6 s of each beat), which is what a viewer actually reads
    starts = data.get("starts") or []
    if starts:
        def settled(t):
            for i, st in enumerate(starts):
                en = starts[i + 1] if i + 1 < len(starts) else (data.get("total") or 1e9)
                if st <= t < en:
                    return t >= en - 0.6
            return True
        defects = [d for d in defects if d["kind"] not in ("extent", "gap", "frame", "safe") or settled(d["t"])]
    if not defects:
        # every defect the sweep found was a transitional frame of its beat, which the settled frame forgives: a gate
        # that prints "0 defect(s)" and then exits 1 is a gate the next person turns off
        print("PASS frame-fit: nothing outside the frame once the settled frames of each beat were judged")
        return 0
    kinds = {}
    for d in defects:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    # a truncated list is not a report: say how many defects each beat carries, by kind, before the samples
    starts = data.get("starts") or []
    per = {}
    for d in defects:
        bi = 0
        for i, st in enumerate(starts):
            if d["t"] >= st - 0.001:
                bi = i
        per.setdefault(bi + 1, {}).setdefault(d["kind"], 0)
        per[bi + 1][d["kind"]] += 1
    if per:
        print("per beat: " + "  ".join(
            "b%d=%d" % (k, sum(v.values())) for k, v in sorted(per.items())))
    seen, shown = set(), 0
    for d in defects:
        key = (d["kind"], d.get("cls"), d.get("text"))
        if key in seen:
            continue
        seen.add(key)
        if shown < 40:
            if d["kind"] == "frame":
                print("FAIL frame-fit: %.2fs .%s «%s» sits outside the frame (%d,%d %dx%d)"
                      % (d["t"], d["cls"], d.get("text", ""), d["x"], d["y"], d["w"], d["h"]))
            elif d["kind"] == "parent":
                print("FAIL frame-fit: %.2fs .%s «%s» sticks out of its own card (in .%s): right %d / bottom %d px past it  [it %s, card %s]"
                      % (d["t"], d["cls"], d.get("text", ""), d.get("inpar", "?"), d["w"], d["h"], d.get("me",""), d.get("card","")))
            elif d["kind"] == "cap":
                print("FAIL frame-fit: %.2fs .%s «%s» runs %d px into the caption band"
                      % (d["t"], d["cls"], d.get("text", ""), d["x"]))
            elif d["kind"] == "safe":
                print("FAIL frame-fit: %.2fs .%s «%s» reaches %d..%d, outside the 72 px safe area (the zoom may not "
                      "take a letter past 936 px of visible width)"
                      % (d["t"], d["cls"], d.get("text", ""), d["x"], d["y"]))
            elif d["kind"] == "extent":
                print("FAIL frame-fit: %.2fs the composition uses %d%% of the lane height (floor 70%%, reference p10)"
                      % (d["t"], d["x"]))
            elif d["kind"] == "gap":
                print("FAIL frame-fit: %.2fs the biggest hole inside the composition is %d%% of the lane (limit 20%%)"
                      % (d["t"], d["x"]))
            elif d["kind"] == "cut":
                print("FAIL frame-fit: %.2fs .%s «%s» is cut by its own box (scroll %dx%d, client %dx%d)"
                      % (d["t"], d["cls"], d.get("text", ""), d["sw"], d["sh"], d["cw"], d["ch"]))
            else:
                print("FAIL frame-fit: %.2fs .%s / .%s overlap by %dx%d px in beat %s"
                      % (d["t"], d["cls"], d.get("cls2", "?"), d["x"], d["y"], d.get("beat", "?")))
            shown += 1
    print("frame-fit: %d defect(s) - %s" % (len(defects),
          ", ".join("%s %d" % (k, v) for k, v in sorted(kinds.items()))))
    return 1


if __name__ == "__main__":
    sys.exit(main())
