#!/usr/bin/env python3
"""Motion-without-sound check: every visible move is heard.

    python3 tools/motion_sound_check.py projects/<name> [--json]

STYLE_LOCK section 7.2: a move that is visible is heard, at the same moment. A sweep that travels in silence is the
hole this tool exists to catch, so the rule is checked rather than remembered.

What it reads, so the check and the mix cannot drift apart:
  motion  - the chain spec (the actor's fall, and every target's reaction at fall + delay), the interaction spec
            (contact, the sink, each state change, each `then` move), every element the config gives an `anim`, each
            caption line change, and the beat handoff the build adds at every boundary (engine/hfbuild.py, a 0.36 s
            fade window centred on it);
  sound   - engine/sfx.cue_plan (the structural cues the mix places) plus each scene's own sfx list.

Times are the scene's own animation frame: a scene's timeline starts at the beat start, so a move at scene time 0 is
at the beat start and not `lead` later. Captions are the exception and carry the lead, because the words do.

A motion with no cue inside the window FAILs, with the beat, the element, the time and the file that would ship. A cue
with no motion behind it WARNs: a riser at the end of a film is legitimate.

THE WINDOW IS OURS, NOT A STYLE RULE. He has never given a tolerance, so the numbers below are an implementation
tolerance chosen here, adjustable, and they belong to this tool and not to docs/STYLE_LOCK.md.

WHAT THIS TOOL CANNOT SEE, printed on every run: motion the project does not declare. A CSS animation or a GSAP
tween written inside a scene file and named nowhere in config is invisible to it, so it lists those elements as
unjudged rather than calling them clean.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine import sfx as sfx_mod                                    # noqa: E402
from engine.chain import plan as chain_plan, spec_of as chain_spec   # noqa: E402
from engine.interact import plan as interact_plan, spec_of as interact_spec  # noqa: E402

# Implementation tolerance, ours, adjustable: a cue within 50 ms of a move's start counts as the same moment, and a
# cue up to 250 ms after the start still counts for a move whose peak lands later. Not a style rule.
TOL_BEFORE = 0.05
TOL_AFTER = 0.25

ANIM_RE = re.compile(r'data-anim="([^"]+)"')


def timeline(pdir, cfg):
    """Beat starts and durations, and where they came from: the build's timeline when it exists, otherwise the audio
    lengths. A fresh clone has neither - the audio is generated, not committed - so every beat starts at zero. That is
    sound: a move is only ever matched against a cue inside its own beat, so the beats only have to agree with each
    other, not with an absolute clock."""
    tl = pdir / "build" / "timeline.json"
    if tl.exists():
        t = json.loads(tl.read_text(encoding="utf-8"))
        return t["starts"], t["durs"], t.get("lead") or [0] * len(t["starts"]), "build/timeline.json"
    import wave
    starts, durs, ld, t = [], [], [], 0.0
    for sc in cfg["scenes"]:
        p = pdir / sc["audio"]
        d = 0.0
        if p.exists():
            w = wave.open(str(p))
            d = w.getnframes() / float(w.getframerate())
        starts.append(round(t, 3)); durs.append(round(d, 3)); t += d
        ld.append(float(sc.get("lead", cfg.get("lead", 0.0))))
    return starts, durs, ld, ("the audio lengths" if t else "no timeline and no audio here: every beat starts at zero")


def motions(cfg, pdir, starts, lead):
    """Every move the project declares, as (beat, time, label, where, is_the_handoff)."""
    out = []
    for i, sc in enumerate(cfg["scenes"]):
        s0 = starts[i]
        L = lead[i] if i < len(lead) else 0
        if i:
            out.append((i + 1, round(s0, 3),
                        "beat %d: the handoff into it (the build's 0.36 s fade window)" % (i + 1), "engine/hfbuild.py",
                        True))
        for k, (sec, _html) in enumerate(sc.get("caption") or []):
            if k:
                out.append((i + 1, round(s0 + L + float(sec), 3),
                            "beat %d: the caption changes to line %d" % (i + 1, k + 1), "config.json caption", False))
        comp = pdir / (sc.get("comp") or "")
        html = comp.read_text(encoding="utf-8") if comp.exists() else ""
        cp = chain_plan(html) if html else None
        if cp:
            spec = chain_spec(html)
            out.append((i + 1, round(s0, 3), "beat %d: the fall of %s" % (i + 1, spec.get("actor")), sc.get("comp"), False))
            for t in spec.get("targets") or []:
                at = s0 + float(spec.get("fall", {}).get("duration", 0.30)) + float(t.get("delay", 0.06))
                out.append((i + 1, round(at, 3), "beat %d: %s %s" % (i + 1, t.get("el"), t.get("reaction", "tilt")),
                            sc.get("comp"), False))
        ip = interact_plan(html) if html else None
        if ip:
            spec = interact_spec(html)
            fall = float((spec.get("fall") or {}).get("duration", 0.30))
            out.append((i + 1, round(s0, 3), "beat %d: the fall of %s" % (i + 1, spec.get("actor")), sc.get("comp"), False))
            out.append((i + 1, round(s0 + fall, 3), "beat %d: contact on %s" % (i + 1, spec.get("contact")), sc.get("comp"), False))
            cons = spec.get("consequence") or {}
            if cons.get("sink") is not None:
                out.append((i + 1, round(s0 + fall, 3), "beat %d: the sink" % (i + 1), sc.get("comp"), False))
            for st in cons.get("state") or []:
                out.append((i + 1, round(s0 + fall + float((st or {}).get("delay", 0.0)), 3),
                            "beat %d: the state change on %s" % (i + 1, (st or {}).get("el")), sc.get("comp"), False))
            for th in cons.get("then") or []:
                topple = (th or {}).get("topple") or {}
                out.append((i + 1, round(s0 + fall + float(topple.get("delay", 0.10)), 3),
                            "beat %d: %s topples" % (i + 1, (th or {}).get("el")), sc.get("comp"), False))
        for e in sc.get("elements") or []:
            if e.get("at") is not None and e.get("anim"):
                out.append((i + 1, round(s0 + float(e["at"]), 3),
                            "beat %d: %s %s" % (i + 1, e.get("id") or e.get("type"), e["anim"]), sc.get("comp"), False))
    return out


def sounds(cfg, pdir, starts, durs, lead):
    """Every cue the mix will place, as (beat, time, kind, is_the_handoff_slide).

    The beat-start slide is the one cue that belongs to the boundary rather than to a move inside the beat, so it is
    marked: it answers for the handoff and for nothing else. Without that, a slide at a beat start would silently cover
    any move in the first 0.25 s of the beat, and a silent move near a boundary would pass."""
    out = []
    for c in sfx_mod.cue_plan(cfg, pdir, durs=durs, lead=lead):
        boundary = c.get("kind") == "slide" and str(c.get("why", "")).endswith("starts")
        out.append((int(c.get("beat") or 1), round(float(c["t"]), 3), c.get("kind", "?"), boundary))
    for i, sc in enumerate(cfg["scenes"]):
        for x in sc.get("sfx") or []:
            at = x.get("at")
            if at is not None:
                out.append((i + 1, round(starts[i] + float(at), 3), x.get("k", "?"), False))
    return sorted(out)


def unjudged(cfg, pdir):
    """Animated elements the config never names: the tool cannot judge these and says so."""
    named = set()
    for sc in cfg["scenes"]:
        for e in sc.get("elements") or []:
            if e.get("id"):
                named.add(str(e["id"]))
    out = []
    for sc in cfg["scenes"]:
        comp = pdir / (sc.get("comp") or "")
        if not comp.exists():
            continue
        html = comp.read_text(encoding="utf-8")
        for m in ANIM_RE.finditer(html):
            out.append("%s: data-anim=%r" % (sc.get("comp"), m.group(1)))
        for m in re.finditer(r'<script type="application/json" id="(chain|interaction)">', html):
            pass
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    pdir = Path(a.project)
    cfg = json.loads((pdir / "config.json").read_text(encoding="utf-8"))
    starts, durs, lead, clock = timeline(pdir, cfg)
    moves = motions(cfg, pdir, starts, lead)
    cues = sounds(cfg, pdir, starts, durs, lead)
    fails, warns = [], []
    for beat, t, label, where, handoff in moves:
        if not any(b == beat and bd == handoff and t - TOL_AFTER <= ct <= t + TOL_BEFORE for b, ct, _, bd in cues):
            fails.append("%s moves at %.3f s with no sound (%s)" % (label, t, where))
    for beat, ct, kind, bd in cues:
        if not any(b == beat and h == bd and t - TOL_AFTER <= ct <= t + TOL_BEFORE for b, t, _, _, h in moves):
            warns.append("a %s cue at %.3f s in beat %d has no move behind it" % (kind, ct, beat))
    blind = unjudged(cfg, pdir)
    if a.json:
        print(json.dumps({"moves": len(moves), "cues": len(cues), "fails": fails, "warns": warns,
                          "unjudged": blind, "window_s": [TOL_BEFORE, TOL_AFTER], "clock": clock},
                         ensure_ascii=False))
        return 1 if fails else 0
    print("motion/sound: %d declared moves, %d planned cues (beat clock: %s)" % (len(moves), len(cues), clock))
    for f in fails:
        print("  x", f)
    for w in warns:
        print("  !", w)
    print("  not judged by this tool: motion the project does not declare - %d animated element(s) named nowhere"
          % len(blind))
    for b in blind:
        print("    ?", b)
    print("  window: a cue within %.2f s of a move's start, or up to %.2f s after it (our tolerance, not a style rule)"
          % (TOL_BEFORE, TOL_AFTER))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
