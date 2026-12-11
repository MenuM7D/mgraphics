#!/usr/bin/env python3
"""Sound presence gate: a narrated film cannot ship with the voice alone.

The film of 2026-12-11 was built, gated, probed and delivered with nothing under the voice. Every gate it passed was
about picture, and the one gate that touches sound (`sfx_gate.py`) passes a film that declares no cues, because audio
design is open and a silent film is legal. So the omission was invisible: the default was silence and nothing said so.
The owner caught it in one line: «تمام بس الفيديو ناقصه الموسيقي بتاعت الخلفيه والSFX».

What this gate asks of a project that has a voice track (`vo_master.wav`):

  1. `sound/cues.json` exists, and declares a music bed: `track`, `source`, `licence`.
  2. The same file declares at least one cue, each with `t`, `kind`, `gain`, `event`, `source`, `licence`.
  3. `sound/master.wav`, when it exists, is not the voice alone: the difference between the mix and `vo_master.wav`
     has to be above -60 dBFS. That is the check that would have failed the film that shipped.

Silence stays legal, but only as a declared choice: `{"silent": true, "why": "..."}` in the project's own
`sound/cues.json`. A film with no voice track is not a narrated film and passes with a named line.
"""
import array
import json
import math
import os
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

MUSIC_FIELDS = ("track", "source", "licence")
CUE_FIELDS = ("t", "kind", "gain", "event", "source", "licence")
DIFF_FLOOR_DBFS = -60.0


def rms_diff_dbfs(a, b):
    """RMS of a-b over the overlapping part of two PCM wavs, in dBFS."""
    try:
        wa, wb = wave.open(a, "rb"), wave.open(b, "rb")
    except (wave.Error, OSError) as e:
        return None, str(e)
    if wa.getsampwidth() != 2 or wb.getsampwidth() != 2:
        return None, "only 16-bit wavs are compared"
    da = array.array("h", wa.readframes(wa.getnframes()))
    db = array.array("h", wb.readframes(wb.getnframes()))
    n = min(len(da), len(db))
    if n == 0:
        return None, "one of the files is empty"
    acc = 0
    for i in range(0, n, 7):                      # every 7th sample: plenty for a difference measurement
        d = da[i] - db[i]
        acc += d * d
    rms = math.sqrt(acc / max(1, len(range(0, n, 7)))) / 32768.0
    return (20.0 * math.log10(rms) if rms > 0 else -120.0), ""


def main():
    project = os.path.abspath(_project.path())
    rel = _project.rel(project)
    snd = os.path.join(project, "sound")
    decl_path = os.path.join(snd, "cues.json")
    voice = os.path.join(project, "vo_master.wav")

    decl = None
    if os.path.exists(decl_path):
        try:
            decl = json.load(open(decl_path, encoding="utf-8"))
        except ValueError as e:
            print("GATE sound-presence: FAIL - sound/cues.json is not JSON: %s" % e)
            return 1

    if isinstance(decl, dict) and decl.get("silent"):
        why = str(decl.get("why") or "").strip()
        if not why:
            print("GATE sound-presence: FAIL - the film declares itself silent and does not say why")
            return 1
        print("silent by declaration: %s" % why)
        print("GATE sound-presence: PASS - silence is declared, not defaulted")
        return 0

    if not os.path.exists(voice):
        print("no vo_master.wav in %s: not a narrated film, nothing to check" % rel)
        print("GATE sound-presence: PASS - no voice track to sit under")
        return 0

    fails = []
    cues = []
    if decl is None:
        fails.append("the film carries a voice track and has no sound/cues.json: no music bed and no cues declared")
    else:
        if isinstance(decl, dict):
            music = decl.get("music")
            cues = decl.get("cues") or []
            if not isinstance(music, dict):
                fails.append("no music bed declared under \"music\"")
            else:
                for f in MUSIC_FIELDS:
                    if not str(music.get(f) or "").strip():
                        fails.append("music: %r is empty - a bed has to name its track, its source and its licence" % f)
        else:
            cues = decl
            fails.append("no music bed declared: sound/cues.json holds cues only")
        if not cues:
            fails.append("no cues declared: a narrated film with no sound design")
        for i, c in enumerate(cues):
            for f in CUE_FIELDS:
                if not str(c.get(f, "")).strip():
                    fails.append("cue %d: field %r is empty" % (i, f))
            try:
                t = float(c.get("t", 0))
                g = float(c.get("gain", 0))
            except (TypeError, ValueError):
                fails.append("cue %d: t and gain must be numbers" % i)
                continue
            if not 0 < g <= 1.0:
                fails.append("cue %d at %.2fs: gain %.2f outside 0..1" % (i, t, g))
            if t < 0:
                fails.append("cue %d: negative time" % i)

    master = os.path.join(snd, "master.wav")
    diff = None
    if os.path.exists(master):
        diff, why = rms_diff_dbfs(voice, master)
        if diff is None:
            fails.append("cannot compare vo_master.wav with sound/master.wav: %s" % why)
        elif diff < DIFF_FLOOR_DBFS:
            fails.append("sound/master.wav is the voice alone (difference %.1f dBFS): the mix carries no bed and "
                         "no cues, whatever the declaration says" % diff)

    if fails:
        print("\nGATE sound-presence: FAIL - %d problem(s) on %s" % (len(fails), rel))
        for f in fails:
            print("  - " + f)
        return 1
    print("%d cues, bed %s (%s)" % (len(cues), (decl.get("music") or {}).get("track"), (decl.get("music") or {}).get("licence")))
    if diff is not None:
        print("mix differs from the voice alone by %.1f dBFS" % diff)
    print("GATE sound-presence: PASS - a bed and its cues are declared, and the mix is not the voice alone")
    return 0


if __name__ == "__main__":
    sys.exit(main())
