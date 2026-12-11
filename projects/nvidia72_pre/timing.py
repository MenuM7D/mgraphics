#!/usr/bin/env python3
"""Measure the voice: beat boundaries on the real pauses, word times across each measured span, and the envelope.

    python3 timing.py /downloads/voice.wav [--asr /tmp/words.json]

Same method as the locked one (docs/STYLE_LOCK.md 5): a beat boundary is the midpoint of a measured pause in the
voice itself, and word times inside each measured speech span are distributed by character weight. The recogniser
is a cross-check on the word count only; its spelling and its word times are never used.

This film's read leaves twelve pauses of 0.55 s or more for seven beats, so the boundaries are chosen from the
measured pauses nearest the six places the narration turns - reported with the pause each one landed on.
"""
import argparse
import array
import json
import os
import re
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))

SCRIPT = """إنفيديا نزّلت ٧٢ داتاسيت على هاجينج فيس
دي نفس الداتا اللي اتعلمت عليها موديلات Nemotron 3 و 3.5
بس الرقم لوحده مش الحكاية
الداتا متقسمة على مرحلتين pretraining وبعدها post-training يعني SFT و RL
ومتقسمة على مجالات Text و Code و Math و Tools
وكل داتاسيت ليها بطاقة على هاجينج فيس بتقول اتبنت إزاي ومين اتعلم عليها
وهنا الفرق اللي محدش بيقوله
جزء human نص حقيقي اتجمع واتنضف وجزء synthetic موديلات تانية كتبته
وإنفيديا بتسمّي المولّدات بالاسم DeepSeek و Qwen و gpt-oss و Mistral
وفي حاجة أهم من الاتنين
اللي نزل مش كل اللي اتعلمت عليه الداتا اللي بننشرها جزء من الداتا الأصلية
ومش كله بنفس الشروط Nemotron-CC محتاج موافقة اتفاقية استخدام لتدريب موديلك بس وممنوع توزّعها
وغيرها CC BY 4.0 مفتوح عادي
فالسؤال مش هل الداتا مفتوحة السؤال أنهي داتا بأي رخصة وإيه اللي مش موجود أصلاً"""

CLEAN = re.compile(r"[\u060c.,\u061f!\u2026:\u061b\u0640]")
VOICE_FLOOR = 0.035

# the word each beat ends on: six turns in the narration, then the end of the film
BEAT_ENDS = ["3.5", "RL", "عليها", "Mistral", "الأصلية", "عادي", None]
# where the narration turns, in seconds; each one is snapped to the measured pause nearest to it
BEAT_AT = [7.39, 16.06, 24.66, 39.66, 49.25, 58.29]
PAUSE_MIN = 0.40


def norm(w):
    return CLEAN.sub("", w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--asr", default="/tmp/words_nvidia.json", help="optional cross-check from tools/words.py")
    a = ap.parse_args()

    words = SCRIPT.split()

    with wave.open(a.wav, "rb") as w:
        sr, nch, nfr = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(nfr)
    pcm = array.array("h")
    pcm.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if nch > 1:
        pcm = array.array("h", pcm[0::nch])
    dur = len(pcm) / sr
    hop = int(sr * 0.01)
    rms = []
    for k in range(0, len(pcm) - hop, hop):
        s = 0
        for v in pcm[k:k + hop]:
            s += v * v
        rms.append((s / hop) ** 0.5)
    peak = max(rms) or 1
    voiced = [r / peak > VOICE_FLOOR for r in rms]

    first = next(k for k, v in enumerate(voiced) if v)
    last = len(voiced) - 1 - next(k for k, v in enumerate(reversed(voiced)) if v)
    pauses, run = [], None
    for k in range(first, last + 1):
        if not voiced[k]:
            run = k if run is None else run
        elif run is not None:
            if (k - run) * 0.01 >= 0.20:
                pauses.append((round(run * 0.01, 3), round(k * 0.01, 3)))
            run = None
    if run is not None and (last + 1 - run) * 0.01 >= 0.20:
        pauses.append((round(run * 0.01, 3), round((last + 1) * 0.01, 3)))

    # ---- the six boundaries: the measured pause nearest each turn in the narration, each used once
    usable = [(s, e) for s, e in pauses if (e - s) >= PAUSE_MIN]
    picked, taken = [], set()
    for want in BEAT_AT:
        best = None
        for n, (s, e) in enumerate(usable):
            if n in taken:
                continue
            d = abs((s + e) / 2 - want)
            if best is None or d < best[0]:
                best = (d, n, s, e)
        if best is None:
            print("FAIL: no measured pause left for the turn at %.2f s - refusing to guess" % want)
            return 1
        taken.add(best[1])
        picked.append((best[2], best[3]))
        print("turn %.2f s -> measured pause %.2f-%.2f (%.2f s)" % (want, best[2], best[3], best[3] - best[2]))
    breaks = sorted(picked)
    if len(breaks) != len(BEAT_ENDS) - 1:
        print("FAIL: %d boundaries for %d beats" % (len(breaks), len(BEAT_ENDS)))
        return 1

    # ---- which words belong to which beat, by the word the beat ends on
    beat_ranges, start = [], 0
    for end_word in BEAT_ENDS:
        if end_word is None:
            beat_ranges.append((start, len(words)))
            break
        target = norm(end_word)
        idx = next(k for k in range(start, len(words)) if norm(words[k]) == target)
        beat_ranges.append((start, idx + 1))
        start = idx + 1

    # ---- the measured speech span of each beat, and word times across it by character weight
    times = [None] * len(words)
    beats = []
    for i, (a0, z0) in enumerate(beat_ranges):
        t0 = 0.0 if i == 0 else round((breaks[i - 1][0] + breaks[i - 1][1]) / 2, 3)
        t1 = round(dur, 3) if i == len(beat_ranges) - 1 else round((breaks[i][0] + breaks[i][1]) / 2, 3)
        span_a = 0.0 if i == 0 else breaks[i - 1][1]
        span_b = dur if i == len(beat_ranges) - 1 else breaks[i][0]
        weight = sum(len(words[k]) + 2 for k in range(a0, z0))
        t = span_a
        for k in range(a0, z0):
            d = (span_b - span_a) * (len(words[k]) + 2) / weight
            times[k] = (round(t, 3), round(t + d, 3))
            t += d
        beats.append({"i": i, "t0": t0, "t1": t1, "first_word": a0, "last_word": z0 - 1,
                      "speech": [round(span_a, 3), round(span_b, 3)]})

    env = []
    win = int(sr * 0.02)
    for k in range(0, len(pcm) - win, win):
        s = 0
        for v in pcm[k:k + win]:
            s += v * v
        env.append(round(((s / win) ** 0.5) / peak, 3))

    heard = None
    if os.path.exists(a.asr):
        try:
            heard = len(json.load(open(a.asr, encoding="utf-8")))
        except Exception:
            heard = None

    json.dump({"dur": round(dur, 3), "beats": beats,
               "words": [{"w": w, "s": times[n][0], "e": times[n][1]} for n, w in enumerate(words)],
               "pauses": [[s, e] for s, e in pauses],
               "method": "beat boundaries = midpoints of the measured pauses nearest the six turns; word times = "
                         "character weight across each measured speech span"},
              open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(env, open(os.path.join(HERE, "env.json"), "w", encoding="utf-8"))

    print("voice %.2f s, %d words, %d beats" % (dur, len(words), len(beats)))
    if heard is not None:
        print("cross-check: the recogniser heard %d words, the script has %d" % (heard, len(words)))
    print("beat boundaries (pause midpoints): %s" % ", ".join("%.2f" % b["t0"] for b in beats[1:]))
    for b in beats:
        print("  beat %d  %.2f-%.2f s  speech %.2f-%.2f  «%s ... %s»"
              % (b["i"] + 1, b["t0"], b["t1"], b["speech"][0], b["speech"][1],
                 words[b["first_word"]], words[b["last_word"]]))
    print("envelope: %d samples at 50/s" % len(env))
    return 0


if __name__ == "__main__":
    sys.exit(main())
