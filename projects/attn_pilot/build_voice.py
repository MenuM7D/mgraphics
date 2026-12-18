#!/usr/bin/env python3
"""The take as it came out: no word cut, no pause trimmed, no speed change.

    python3 build_voice.py

The owner's rule (Dec 11): the Achird take is used exactly as it was generated. So this file edits nothing. It
measures the take and writes the grid the film is timed on:

  * the gaps the take already has, in film time - every one of them >= 0.12 s is a pause the film can use;
  * five chapters, one per sentence, each turning in the MIDDLE of the long gap that ends its sentence, so a chapter
    cue lands inside the gap and splits it into two gaps that are both inside the 0.15-0.30 s window;
  * the word grid, distributed by character weight across each sentence's own speech spans, so a pause is always a
    word boundary.
"""
import json
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "gates"))
import film_probe as P  # noqa: E402

SR = 48000
LEAD = 1.2          # the film opens on the built stage before the voice
TAIL = 1.2          # and holds it after the last word
LONG = 0.60         # a gap this long ends a sentence
# where the film cuts, in film seconds: every one lands in a pause of the take (checked below)
BEAT_CUTS = [6.48, 8.50, 12.49, 15.50, 19.77, 25.55, 28.81, 30.37, 34.13, 38.86, 43.68]


def decode(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_wav(path, a):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    src = os.path.join(HERE, "voice_raw.wav")
    a = decode(src)
    au = P.audio_series(src)
    gaps = [(round(float(x), 3), round(float(y), 3)) for x, y in au["gaps"]]
    speech = (float(au["speech_span"][0]), float(au["speech_span"][1]))

    # ---- the film: the take, untouched, with the head and tail the film opens and closes on
    film = np.concatenate([np.zeros(int(LEAD * SR), dtype=np.float32), a,
                           np.zeros(int(TAIL * SR), dtype=np.float32)])
    write_wav(os.path.join(HERE, "voice.wav"), film)
    dur = len(film) / SR

    def ft(t):
        """take time -> film time"""
        return round(LEAD + float(t), 3)

    # ---- the sentences: a long gap ends one, and the chapter turns in the middle of that gap
    ends = [g for g in gaps if (g[1] - g[0]) >= LONG]
    sentences = [ln.strip() for ln in open(os.path.join(HERE, "script", "pilot.txt"), encoding="utf-8") if ln.strip()]
    if len(ends) + 1 != len(sentences):
        raise SystemExit("the take has %d long gap(s) and the script has %d sentence(s)"
                         % (len(ends), len(sentences)))

    spans, cur = [], speech[0]
    for g0, g1 in gaps:
        if g0 > cur:
            spans.append((cur, g0))
        cur = g1
    if cur < speech[1]:
        spans.append((cur, speech[1]))

    # each sentence owns the spans between its boundary gaps
    bounds = [0.0] + [(g[0] + g[1]) / 2.0 for g in ends] + [float(a.size) / SR]
    groups, si = [], 0
    for k, text in enumerate(sentences):
        lo, hi = bounds[k], bounds[k + 1]
        own = [s for s in spans if lo <= s[0] < hi]
        if not own:
            raise SystemExit("sentence %d owns no speech" % (k + 1))
        groups.append((text, own))
        si += len(own)

    words = []
    for k, (text, own) in enumerate(groups):
        toks = [w for w in text.replace(":", " ").replace("؟", " ").replace("،", " ").split() if w]
        lens = [y - x for x, y in own]
        total = float(sum(lens))
        weights = [len(w) + 1 for w in toks]
        wsum = float(sum(weights))
        # the character weight places a word inside the sentence's own speech, and a pause is a word boundary
        acc = 0.0
        for tok, wt in zip(toks, weights):
            u0 = total * acc / wsum
            u1 = total * (acc + wt) / wsum
            acc += wt
            # map the speech offset u to film time, skipping the pauses between spans
            def to_film(u):
                u = max(0.0, min(total, u))
                for (x, y), ln in zip(own, lens):
                    if u <= ln:
                        return ft(x + u)
                    u -= ln
                return ft(own[-1][1])
            words.append({"w": tok, "s": to_film(u0), "e": to_film(u1)})
        # a word never crosses into the next sentence
    words.sort(key=lambda w: w["s"])
    for i in range(len(words) - 1):
        if words[i]["e"] > words[i + 1]["s"]:
            words[i]["e"] = words[i + 1]["s"]

    # ---- the pauses: the take's own gaps, every one of them, in film time
    pauses = [{"t0": ft(g0), "t1": ft(g1)} for g0, g1 in gaps if (g1 - g0) >= 0.12]

    # ---- the chapters: five, each turning in the middle of the gap that ends its sentence
    chapters = []
    edges = [0.0] + [ft((g[0] + g[1]) / 2.0) for g in ends] + [round(dur, 3)]
    for k in range(len(edges) - 1):
        chapters.append({"t0": edges[k], "t1": edges[k + 1]})

    # ---- the beat grid: every cut sits in a pause, twelve beats over the film, one of them short so the film has a
    # tempo spike. The chapter turns are beats too, so a chapter is never a separate grid.
    cuts = []
    for want in BEAT_CUTS:
        g = min(gaps, key=lambda g: abs((g[0] + g[1]) / 2.0 - (want - LEAD)))
        cuts.append(ft((g[0] + g[1]) / 2.0))
    edges = [0.0] + sorted(set(cuts)) + [round(dur, 3)]
    beats = [{"t0": edges[k], "t1": edges[k + 1]} for k in range(len(edges) - 1)]

    tm = {"dur": round(dur, 3), "words": words, "pauses": pauses, "beats": beats, "chapters": chapters,
          "take": {"file": os.path.basename(src), "seconds": round(a.size / SR, 3), "lead": LEAD, "tail": TAIL,
                   "edited": False}}
    json.dump(tm, open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("take: %.2f s, untouched; film %.2f s (lead %.1f, tail %.1f)" % (a.size / SR, dur, LEAD, TAIL))
    print("gaps: %d, pauses >=0.12 s: %d, long gaps: %d" % (len(gaps), len(pauses), len(ends)))
    print("silence: %.1f%% of the film" % (100.0 * sum(p["t1"] - p["t0"] for p in pauses) / dur))
    print("words: %d over %d sentence(s), %d beat(s), %d chapter(s)"
          % (len(words), len(sentences), len(beats), len(chapters)))
    for b in beats:
        inside = [q for q in pauses if q["t0"] - 0.01 <= b["t0"] <= q["t1"] + 0.01]
        print("  beat %6.2f-%6.2f  %.2f s  %s" % (b["t0"], b["t1"], b["t1"] - b["t0"],
                                                  "on a pause" if inside else "NOT ON A PAUSE"))



if __name__ == "__main__":
    main()
