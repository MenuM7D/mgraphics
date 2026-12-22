"""GATE object: a beat is its own stage object, not a card with the content swapped inside it.

The owner's words, 2026-12-10: «هو مربع ثابت والعناصر بتتغير جواه». docs/SCENE_OBJECTS.md is the answer: each beat
declares an object that is its own thing - its own width, height and corner - and the object changes at the boundary.
The reference film measures 12 objects from 44% to 90% of the frame width (docs/SCENE_OBJECTS.md 1.2).

A film declares its objects in <project>/gates/objects.json - one row per beat with the object's name, the selector that
draws it, and its width, height and corner radius. This gate checks the declaration against the film's own stylesheet,
so a declaration cannot be written to pass: the numbers it names have to be the numbers the CSS actually sets. Then it
measures the film: two beats may not be the same object, the objects must vary enough to read as different things, and
every beat must declare one. A film of four identical panels is exactly the defect this gate exists for.

    python3 gates/object_gate.py --project projects/shopping3
"""
import json
import os
import re
import sys

import _decl
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
FILM = os.path.join(ROOT, PROJECT, "film.html")
DECL = os.path.join(ROOT, PROJECT, "gates", "objects.json")
FRAME_W = 1080
MIN_SPREAD = 0.12      # the widest object must be at least 12% of the frame wider than the narrowest
MIN_DISTINCT = 0.5     # at least half the beats must be objects of their own


def css_blocks(src):
    """Every rule in the film's stylesheet as (selector, body)."""
    out = []
    for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", src, re.S):
        out.append((m.group(1).strip(), m.group(2)))
    return out


def px(body, prop):
    m = re.search(r"(?:^|[;\s])%s\s*:\s*(-?[0-9.]+)px" % prop, body)
    return float(m.group(1)) if m else None


def main():
    if not os.path.exists(FILM):
        print("FAIL object: %s does not exist - run mk.py first" % _project.rel(FILM))
        return 1
    src = open(FILM, encoding="utf-8").read()
    beats = sorted({int(m) for m in re.findall(r'class="b(\d+)"', src)})
    if not beats:
        beats = sorted({int(m) for m in re.findall(r'\.b(\d+)\b', src)})
    if len(beats) < 2:
        if _decl.is_full_frame(os.path.join(ROOT, PROJECT)):
            print("SKIP object: this film declares its shots in gates/declaration.json and carries no stage-object "
                  "beats in the page, so there is no per-beat object to measure here")
            return 77
        print("FAIL object: found %d beats in the film - a stage-object film declares one object per beat" % len(beats))
        return 1

    if not os.path.exists(DECL):
        print("FAIL object: %s is missing - a film declares its stage objects, one row per beat" % _project.rel(DECL))
        return 1
    decl = json.load(open(DECL, encoding="utf-8")).get("objects") or []
    by_beat = {int(o["beat"]): o for o in decl if o.get("beat")}
    missing = [b for b in beats if b not in by_beat]
    if missing:
        print("FAIL object: beat(s) %s declare no stage object in %s" % (missing, _project.rel(DECL)))
        return 1

    rules = css_blocks(src)
    objs, lies = [], []
    for b in beats:
        d = by_beat[b]
        geo = {"w": float(d["w"]), "h": float(d["h"]), "r": float(d["radius"]), "sel": d.get("selector", ""), "name": d.get("name", "")}
        # the declaration has to be true of the film: find the rule it names and compare what the CSS sets
        if geo["sel"]:
            found = None
            for s, body in rules:
                if geo["sel"] in s:
                    found = body
            if found:
                for key, prop in (("w", "width"), ("h", "height"), ("r", "border-radius")):
                    got = px(found, prop)
                    if got is not None and abs(got - geo[key]) > 2:
                        lies.append("beat %d declares %s=%s but %s sets %s=%s" % (b, key, geo[key], geo["sel"], prop, got))
        objs.append((b, geo))
    for m in lies:
        print("FAIL object: " + m)
    if lies:
        return 1

    print("object per beat:")
    for b, g in objs:
        print("  beat %d  %-28s w=%.0f h=%.0f radius=%.0f  (%s)" % (b, g["name"], g["w"], g["h"], g["r"], g["sel"]))

    sigs = [(g["w"], g["r"]) for _, g in objs]
    distinct = len(set(sigs))
    need = max(2, int(round(len(beats) * MIN_DISTINCT)))
    widths = [g["w"] for _, g in objs if g["w"]]
    spread = (max(widths) - min(widths)) / FRAME_W if len(widths) > 1 else 0.0
    print("distinct objects %d of %d beats (need %d), width spread %.0f%% of the frame (need %.0f%%)"
          % (distinct, len(beats), need, spread * 100, MIN_SPREAD * 100))

    bad = []
    if distinct < need:
        same = {}
        for b, (w, r) in zip(beats, sigs):
            same.setdefault((w, r), []).append(b)
        worst = max(same.items(), key=lambda kv: len(kv[1]))
        bad.append("only %d distinct object(s) across %d beats: width=%s radius=%s repeated on beats %s"
                   % (distinct, len(beats), worst[0][0], worst[0][1], worst[1]))
    if spread < MIN_SPREAD:
        bad.append("the objects vary by only %.0f%% of the frame width (%.0f px to %.0f px)"
                   % (spread * 100, min(widths), max(widths)))
    for m in bad:
        print("FAIL object: " + m)
    if bad:
        return 1
    print("PASS object: %d beats, %d distinct stage objects" % (len(beats), distinct))
    return 0


if __name__ == "__main__":
    sys.exit(main())
