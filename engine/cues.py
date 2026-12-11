"""Cue map from the scenes themselves: every sound in the film comes from a tween that exists.

docs/SOUND.md, "A cue is an argument": a cue needs a why (the motion), a word (the word it lands on), a source
(a licensed library family) and a frame computed from the timeline. This module derives all four by reading each
scene's own GSAP timeline, so the cue map cannot drift from the picture and nothing is typed by hand.

    python3 -m engine.cues projects/mesh3arf_reel_achird      # writes build/cues.json

Family from the motion (not from the beat):
    clipPath / width / x / y on a box      -> slide   (something crosses or is uncovered)
    clipPath on a line of type             -> tick    (a line of type appears, like a caption line changing)
    scale                                  -> chip    (a small object lands with mass)
    autoAlpha only                         -> tick    (a state changes in place)

Placement:
    movement and contact sounds start MOVES_LEAD frames before the tween, so the ear leads the eye
    state changes land on the tween's own frame
    no cue inside CLEAN_HEAD / CLEAN_TAIL frames of the film, no two cues closer than MIN_GAP_FRAMES
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIN_GAP_FRAMES = 6
CLEAN_HEAD_FRAMES = 12
CLEAN_TAIL_FRAMES = 18
MOVES_LEAD_FRAMES = 2
WORD_WINDOW = 0.30          # a cue ties to a word only when that word is this close
GAIN = {"slide": .42, "chip": .5, "tick": .3, "impact": .8, "confirm": .5, "card": .45, "click": .45}

TWEEN = re.compile(r'fromTo\(\s*"([^"]+)"\s*,\s*\{([^{}]*)\}\s*,\s*\{([^{}]*)\}\s*,\s*LEAD\+([0-9.]+)\s*\)')


def family_for(selector, frm, to):
    props = frm + " " + to
    is_type = bool(re.search(r'hero|l1|l2|\.word|#name|sub-label|#s\d', selector))
    if "clipPath" in props:
        return "tick" if is_type else "slide"
    if "scale" in to:
        return "chip"
    if re.search(r'\b(width|x|y|yPercent)\s*:', props):
        return "tick" if is_type else "slide"
    if "autoAlpha" in props:
        return "tick"
    return "tick"


def parse_scene(path):
    text = path.read_text(encoding="utf-8")
    out = []
    for sel, frm, to, at in TWEEN.findall(text):
        kind = family_for(sel, frm, to)
        dur = re.search(r'duration\s*:\s*([0-9.]+)', to)
        dur = float(dur.group(1)) if dur else 0.3
        move = kind in ("slide", "chip")
        t = float(at) - (MOVES_LEAD_FRAMES / 60.0 if move else 0.0)
        out.append({"sel": sel, "kind": kind, "t": round(max(0.0, t), 3),
                    "at": float(at), "dur": dur, "why": "%s: %s" % (sel, "moves" if move else "changes")})
    return out


def main(project="projects/mesh3arf_reel_achird"):
    pdir = ROOT / project
    build = pdir / "build"
    build.mkdir(exist_ok=True)
    cfg = json.loads((pdir / "config.json").read_text(encoding="utf-8"))
    acts_path = pdir / "content" / "acts.json"
    if not acts_path.exists():
        acts_path = ROOT / "content" / "acts.json"
    acts = json.loads(acts_path.read_text(encoding="utf-8"))["acts"]
    fps = cfg.get("fps", 60)
    # Beat starts come from the audio files themselves, the same rule the pipeline uses, so the cue map can be built
    # before the mix on a first run (the audio step needs the cues; the timeline is written by that same step).
    import wave
    lead_v, tail_v = float(cfg.get("lead", 0.0)), float(cfg.get("tail", 0.0))
    durs, starts, t = [], [], 0.0
    for sc in cfg["scenes"]:
        with wave.open(str(pdir / sc["audio"])) as w:
            d = w.getnframes() / float(w.getframerate())
        durs.append(round(d + lead_v + tail_v, 3))
        starts.append(round(t, 3))
        t += d + lead_v + tail_v
    lead_list = [lead_v] * len(starts)
    total_frames = int(round((starts[-1] + durs[-1]) * fps))
    lead = lead_list

    cues, dropped = [], 0
    for i, act in enumerate(acts):
        scene = pdir / "scenes" / ("scene-%02d.html" % (i + 1))
        if not scene.exists():
            continue
        s0 = starts[i] + (lead[i] if i < len(lead) else 0.0)
        for ev in parse_scene(scene):
            t = round(s0 + ev["t"], 3)
            frame = int(round(t * fps))
            word = None
            for w in act["words"]:
                if abs((act["start"] + w["t"]) - (t + MOVES_LEAD_FRAMES / fps)) <= WORD_WINDOW:
                    word = w["w"]
                    break
            cues.append({"t": t, "frame": frame, "kind": ev["kind"], "why": "beat %d %s" % (i + 1, ev["why"]),
                         "word": word, "scene": i + 1, "gain": GAIN.get(ev["kind"], .45),
                         "source": "assets/sfx/library/%s/ (CC0, MANIFEST row)" % ev["kind"]})

    # spacing and the clean head/tail: the ear needs room, and the hook and the CTA stay clean
    cues.sort(key=lambda c: c["t"])
    kept, last_frame = [], -10 ** 6
    for c in cues:
        if c["frame"] < CLEAN_HEAD_FRAMES or c["frame"] > total_frames - CLEAN_TAIL_FRAMES:
            dropped += 1
            continue
        if c["frame"] - last_frame < MIN_GAP_FRAMES:
            dropped += 1
            continue
        # Two gestures of the same family inside half a second are heard as one: keep the first, drop the second.
        # Three lines revealing in quick succession are one motion, not three sounds.
        if kept and kept[-1]["kind"] == c["kind"] and (c["t"] - kept[-1]["t"]) < 0.5:
            dropped += 1
            continue
        kept.append(c)
        last_frame = c["frame"]

    (build / "cues.json").write_text(json.dumps({"fps": fps, "cues": kept}, ensure_ascii=False, indent=1),
                                     encoding="utf-8")
    fams = {}
    for c in kept:
        fams[c["kind"]] = fams.get(c["kind"], 0) + 1
    print("cues: %d kept, %d dropped for spacing or clean edges, families %s"
          % (len(kept), dropped, ", ".join("%s %d" % kv for kv in sorted(fams.items()))))
    for c in kept[:12]:
        print("  %6.2f s  frame %4d  %-5s  %-28s  word %s" % (c["t"], c["frame"], c["kind"], c["why"], c["word"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
