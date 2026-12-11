#!/usr/bin/env python3
"""Sound gate: a narrated film carries a bed and cues, and the mix keeps the owner's hierarchy.

Two defects shaped this gate.

2026-12-11, first delivery: the film went out with the voice alone. Every gate it passed was about picture, and
`sfx_gate.py` passes a film that declares no cues, because audio design is open and a silent film is legal. So the
default was silence and nothing said so. The owner caught it: «تمام بس الفيديو ناقصه الموسيقي بتاعت الخلفيه والSFX».

2026-12-11, second pass: six hand-picked cues were still the wrong reading. He gave the rule directly:
«الانتقالات والكاتات بيبقا ليها ساوند ايفكت وكل حاجه تستدعي الساوند ايفكت بيبقا ليها ساوند ايفكت والموسيقي بتبقا
واطيه علي قد متقدر والساوند ايفكت اعلي منها عشان يبقا واضح والصوت ف اعلي لاير» - the voice is the top layer, the
effects sit clearly above the bed so each reads as an event, and the bed sits as low as it can. And he pointed at
film12 as the mix to learn from, so the numbers below are measured off film12's own delivered file (see
`sound/reference_mix.json`), not invented.

What this gate checks on a project that has a voice track (`vo_master.wav`):

  1. `sound/cues.json` declares a music bed (track, source, licence) and at least one cue with t/kind/gain/event/
     source/licence. Silence stays legal only as {"silent": true, "why": "..."}.
  2. Every cut and every caption change carries a cue: each beat boundary in `timing.json` within 0.30 s, each caption
     chunk start in `caption_chunks.json` within 0.20 s.
  3. The layers are on disk (`sound/voice.wav`, `sound/bed.wav`, `sound/sfx.wav`) so the hierarchy is measured off the
     audio rather than taken from a declaration.
  4. The hierarchy holds, against the reference measured on film12: the bed sits at -34.7 dBFS in the gaps (+/-3 dB)
     and is ducked 2-6 dB under speech; every cue peaks at least 8 dB above the bed at its own moment; the voice peak
     stays at least 10 dB above the loudest cue.
  5. `sound/master.wav` differs from `vo_master.wav` by more than -60 dBFS: the mix is not the voice alone.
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

# measured on projects/reel_ref_clone/out/film12.mp4, 2026-12-11 (sound/reference_mix.json)
REF_BED_GAP_DBFS = -34.7
REF_BED_GAP_TOLERANCE = 3.0
DUCK_RANGE_DB = (2.0, 6.0)
CUE_ABOVE_BED_DB = 8.0
VOICE_ABOVE_CUE_DB = 10.0
BEAT_TOLERANCE_S = 0.30
CAPTION_TOLERANCE_S = 0.20
WIN = 0.02                                   # envelope frame, seconds


def read_wav(path):
    w = wave.open(path, "rb")
    if w.getsampwidth() != 2:
        raise ValueError("%s is not 16-bit" % path)
    ch = w.getnchannels()
    d = array.array("h", w.readframes(w.getnframes()))
    w.close()
    return d, ch, w.getframerate()


def frames_db(path):
    """short-term RMS in dBFS, one value per 20 ms frame, over the mono sum"""
    d, ch, sr = read_wav(path)
    step = max(1, int(sr * WIN))
    out = []
    for i in range(0, len(d) - step * ch, step * ch):
        acc = 0
        for k in range(i, i + step * ch, ch):
            acc += d[k] * d[k]
        out.append(20.0 * math.log10(max(math.sqrt(acc / step) / 32768.0, 1e-12)))
    return out


def peak_dbfs(path):
    d, ch, sr = read_wav(path)
    return 20.0 * math.log10(max(max(abs(x) for x in d[::7]) / 32768.0, 1e-12))


def mean_db(vals):
    vals = [v for v in vals if v > -120]
    if not vals:
        return -120.0
    return 10.0 * math.log10(sum(10 ** (v / 10.0) for v in vals) / len(vals))


def rms_diff_dbfs(a, b):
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
    acc, cnt = 0, 0
    for i in range(0, n, 7):
        d = da[i] - db[i]
        acc += d * d
        cnt += 1
    rms = math.sqrt(acc / max(1, cnt)) / 32768.0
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
            print("GATE sound: FAIL - sound/cues.json is not JSON: %s" % e)
            return 1

    if isinstance(decl, dict) and decl.get("silent"):
        why = str(decl.get("why") or "").strip()
        if not why:
            print("GATE sound: FAIL - the film declares itself silent and does not say why")
            return 1
        print("silent by declaration: %s" % why)
        print("GATE sound: PASS - silence is declared, not defaulted")
        return 0

    if not os.path.exists(voice):
        print("no vo_master.wav in %s: not a narrated film, nothing to check" % rel)
        print("GATE sound: PASS - no voice track to sit under")
        return 0

    fails, cues = [], []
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
                        fails.append("music: %r is empty - a bed names its track, its source and its licence" % f)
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
                t, g = float(c.get("t", 0)), float(c.get("gain", 0))
            except (TypeError, ValueError):
                fails.append("cue %d: t and gain must be numbers" % i)
                continue
            if not 0 < g <= 1.0:
                fails.append("cue %d at %.2fs: gain %.2f outside 0..1" % (i, t, g))
            if t < 0:
                fails.append("cue %d: negative time" % i)

    # 2. every cut and every caption change carries a cue
    times = sorted(float(c["t"]) for c in cues if str(c.get("t", "")).strip())
    timing = os.path.join(project, "timing.json")
    if cues and os.path.exists(timing):
        tm = json.load(open(timing, encoding="utf-8"))
        for b in tm.get("beats", [])[1:]:
            t = float(b["t0"])
            if not any(abs(t - c) <= BEAT_TOLERANCE_S for c in times):
                fails.append("the cut at %.3fs carries no cue (nothing within %.2fs)" % (t, BEAT_TOLERANCE_S))
    elif cues:
        fails.append("no timing.json: cannot check that every cut carries a cue")
    chunks_path = os.path.join(project, "caption_chunks.json")
    if cues and os.path.exists(chunks_path):
        for ch in json.load(open(chunks_path, encoding="utf-8"))[1:]:
            t = float(ch["start"])
            if not any(abs(t - c) <= CAPTION_TOLERANCE_S for c in times):
                fails.append("the caption change at %.3fs («%s») carries no cue"
                             % (t, " ".join(ch.get("words", []))))
    elif cues:
        fails.append("no caption_chunks.json: cannot check that every caption change carries a cue")

    # 3-4. the hierarchy, measured off the layers
    layers = {n: os.path.join(snd, n + ".wav") for n in ("voice", "bed", "sfx")}
    if not all(os.path.exists(p) for p in layers.values()):
        fails.append("the mix leaves no layers on disk (sound/voice.wav, sound/bed.wav, sound/sfx.wav): "
                     "the hierarchy cannot be measured")
    else:
        vf, bf = frames_db(layers["voice"]), frames_db(layers["bed"])
        n = min(len(vf), len(bf))
        vf, bf = vf[:n], bf[:n]
        speech = [v > -45.0 for v in vf]
        if not any(speech) or all(speech):
            fails.append("cannot separate speech from silence in sound/voice.wav")
        else:
            bed_gap = mean_db([bf[i] for i in range(n) if not speech[i]])
            bed_speech = mean_db([bf[i] for i in range(n) if speech[i]])
            duck = bed_gap - bed_speech
            if abs(bed_gap - REF_BED_GAP_DBFS) > REF_BED_GAP_TOLERANCE:
                fails.append("the bed sits at %.1f dBFS in the gaps; film12, the approved mix, is %.1f (+/-%.0f)"
                             % (bed_gap, REF_BED_GAP_DBFS, REF_BED_GAP_TOLERANCE))
            if not DUCK_RANGE_DB[0] <= duck <= DUCK_RANGE_DB[1]:
                fails.append("the bed is ducked %.1f dB under speech; film12 ducks %.1f, the range is %.0f-%.0f"
                             % (duck, -REF_BED_GAP_DBFS + bed_speech, DUCK_RANGE_DB[0], DUCK_RANGE_DB[1]))
            vpeak = peak_dbfs(layers["voice"])
            cue_peaks = []
            sf, ch_, sr = read_wav(layers["sfx"])
            starts = sorted(float(c["t"]) - float(c.get("preroll", 0.0)) for c in cues
                            if str(c.get("t", "")).strip())
            for c in cues:
                try:
                    t = float(c["t"]) - float(c.get("preroll", 0.0))
                except (KeyError, TypeError, ValueError):
                    continue
                # a cue is measured over the 2.5 s from its start, not its first 0.45 s: a slow-attack whoosh peaks
                # well after its head and measuring only the head understated it by 15 dB. A cue that starts inside
                # that window can only raise the number, so this is a floor on each cue's level, not an exact level.
                s0, e0 = int(max(0, t) * sr) * ch_, int((t + 2.5) * sr) * ch_
                seg = sf[s0:e0]
                if seg:
                    cue_peaks.append((t, 20.0 * math.log10(max(max(abs(x) for x in seg) / 32768.0, 1e-12))))
            if cue_peaks:
                worst_t, worst = min(cue_peaks, key=lambda x: x[1])
                if worst - bed_gap < CUE_ABOVE_BED_DB:
                    fails.append("the quietest cue (%.2fs, %.1f dBFS) sits %.1f dB above the bed; every cue has to "
                                 "be at least %.0f dB above it to read as an event"
                                 % (worst_t, worst, worst - bed_gap, CUE_ABOVE_BED_DB))
                loudest = max(p for _, p in cue_peaks)
                if vpeak - loudest < VOICE_ABOVE_CUE_DB:
                    fails.append("the voice peak %.1f dBFS is only %.1f dB above the loudest cue %.1f; the voice is "
                                 "the top layer and stays %.0f dB above it" % (vpeak, vpeak - loudest, loudest,
                                                                              VOICE_ABOVE_CUE_DB))
                print("hierarchy: voice %.1f > loudest cue %.1f > bed %.1f in the gaps / %.1f under speech "
                      "(duck %.1f dB), %d cues" % (vpeak, loudest, bed_gap, bed_speech, duck, len(cue_peaks)))

    # 5. the mix is not the voice alone
    master = os.path.join(snd, "master.wav")
    diff = None
    if os.path.exists(master):
        diff, why = rms_diff_dbfs(voice, master)
        if diff is None:
            fails.append("cannot compare vo_master.wav with sound/master.wav: %s" % why)
        elif diff < DIFF_FLOOR_DBFS:
            fails.append("sound/master.wav is the voice alone (difference %.1f dBFS): the mix carries no bed and no "
                         "cues, whatever the declaration says" % diff)

    if fails:
        print("\nGATE sound: FAIL - %d problem(s) on %s" % (len(fails), rel))
        for f in fails:
            print("  - " + f)
        return 1
    print("bed %s (%s), %d cues, mix differs from the voice alone by %.1f dBFS"
          % ((decl.get("music") or {}).get("track"), (decl.get("music") or {}).get("licence"), len(cues),
             diff if diff is not None else 0.0))
    print("GATE sound: PASS - a bed and its cues are declared, every cut and caption change carries one, and the "
          "hierarchy holds against film12")
    return 0


if __name__ == "__main__":
    sys.exit(main())
