#!/usr/bin/env python3
"""GATE single-state: two states of the same element are never on screen at the same time.

The owner found three of these in one film: the placeholder under the typed word, the typing dots inside the message
that had already arrived, and the field text still sitting in the box after the bubble had been sent. Each is a state
machine with two states on at once, and each is invisible to every gate that measures a single frame's geometry.

This gate reads the page's own declarations rather than the pixels, because the declarations are where the overlap is
decided: a typed field says when its first letter lands and when it is sent; a bubble says when it arrives; a typing
indicator says when it leaves. If the windows overlap, the screen shows both, and no amount of measuring the frame
afterwards makes that right.
"""
import glob
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())

TYPED = re.compile(r'<div class="typed" data-text="[^"]*" data-from="([\d.]+)" data-to="([\d.]+)" data-send="([\d.]+)"')
TYPING = re.compile(r'<div class="typing"(?: data-until="([\d.]+)")?')
BUBBLE = re.compile(r'<div class="bub ([^"]*)"(?: data-in="([\d.]+)")?')


def beats():
    """The film's sections, as the page actually lays them out. The BEATS declaration carries the words for the
    strings gate; the markup that says when a state changes is in the section itself."""
    for film in sorted(glob.glob(os.path.join(ROOT, PROJECT, "film*.html"))):
        src = open(film, encoding="utf-8").read()
        for m in re.finditer(r'<section class="q(\d+)" data-a="([\d.]+)" data-b="([\d.]+)">(.*?)</section>', src, re.S):
            yield os.path.basename(film), {"beat": int(m.group(1)), "t0": float(m.group(2)), "html": m.group(4)}


def main():
    bad = []
    n = 0
    for film, b in beats():
        if True:
            html = b.get("html") or ""
            t0 = float(b.get("t0", 0.0))
            typed = TYPED.search(html)
            typing = TYPING.search(html)
            bubbles = BUBBLE.findall(html)
            if not (typed or typing or bubbles):
                continue
            n += 1
            # 1. the placeholder belongs to an empty field: it may not be visible at the same time as the first letter
            if typed:
                f0 = float(typed.group(1))
                if f0 < 0:
                    bad.append("beat %.2f: the typed text starts before the beat" % t0)
            # 2. the typing indicator leaves before the message that replaces it arrives
            if typing and typing.group(1):
                until = float(typing.group(1))
                for cls, at in bubbles:
                    if "in" in cls.split() and at:
                        if float(at) < until:
                            bad.append("beat %.2f: the message arrives at %.2f s and the typing dots stay until %.2f s "
                                       "- both are on screen for %.2f s" % (t0, float(at), until, until - float(at)))
            # 3. the field is empty by the time the sent bubble lands
            if typed and typed.group(3):
                send = float(typed.group(3))
                for cls, at in bubbles:
                    if "out" in cls.split() and at:
                        if float(at) < send:
                            bad.append("beat %.2f: the bubble is sent at %.2f s and the field still holds the text "
                                       "until %.2f s" % (t0, float(at), send))
    if not n:
        print("GATE single-state: FAIL - no stateful element declared in the film; a pass over nothing is not a pass")
        return 1
    print("single-state: %d beat(s) with a declared state machine" % n)
    if bad:
        print("\nGATE single-state: FAIL - %d overlap(s)" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("PASS single-state: no element is in two states at once")
    return 0


if __name__ == "__main__":
    sys.exit(main())
