#!/usr/bin/env python3
"""Cut the take's own pauses to the pause budget, and write the word grid the film is timed on.

    python3 build_voice.py

The take is used as it came out: no word is cut, moved or spliced. What this edits is the silence between the words.
The take's natural gaps run 0.13-0.92 s and are 30.7% of it, while the attention standard asks a film for pauses of
0.15-0.30 s that are 6-9% of the runtime. So the gaps a beat lands on are kept at KEEP, the longest of the rest are
kept too, and every other gap is tightened to TIGHT - below the 0.12 s a pause is measured at. The same edit list
moves the word grid, so every word keeps its measured place in the speech around it.

Word times inside a sentence are distributed by character weight across the measured speech span: that is the
fallback docs/STYLE_LOCK.md names, and it is what this box can do (the CTC aligner needs torch, which is not here).
gates/word_sync_gate.py holds the result to its window.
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
KEEP = 0.17        # what every kept pause is cut to
TIGHT = 0.05       # every other gap: below the 0.12 s a pause is measured at
LEAD = 2.0         # the film opens on the built stage before the voice
TAIL = 1.5         # and holds it after the last word
# the gaps the beats land on, by the gap's start in the take: sentence ends, plus one inside the third sentence
BOUNDARY_GAPS = [3.96, 7.20, 9.07, 15.16, 18.99]
# where one sentence ends and the next begins in the take (the gap each sentence ends on)
SENTENCE_ENDS = [3.96, 9.07, 15.16, 18.99]
# where the chapters turn, in film time: every one of them sits inside a kept pause



def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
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

    # the pauses that stay: the ones a beat lands on, then the longest of the rest, eleven in all
    keep = []
    for g0 in BOUNDARY_GAPS:
        g = min(gaps, key=lambda g: abs(g[0] - g0))
        if g not in keep:
            keep.append(g)
    for g in sorted(gaps, key=lambda g: -(g[1] - g[0])):
        if len(keep) >= 11:
            break
        if g not in keep:
            keep.append(g)
    keep.sort()
    keepset = set(keep)

    # the speech spans of the take, in order
    spans, cur = [], float(au["speech_span"][0])
    for g0, g1 in gaps:
        spans.append((cur, g0))
        cur = g1
    spans.append((cur, float(au["speech_span"][1])))

    # ---- the edit
    pieces, new, pauses, gap_film = [], [], [], {}
    pos = LEAD
    for i, (s0, s1) in enumerate(spans):
        new.append((pos, pos + (s1 - s0)))
        pieces.append(a[int(round(s0 * SR)):int(round(s1 * SR))])
        pos += (s1 - s0)
        if i < len(spans) - 1:
            g = gaps[i]
            ln = KEEP if g in keepset else TIGHT
            pieces.append(np.zeros(int(round(ln * SR)), dtype=np.float32))
            gap_film[round(g[0], 3)] = (round(pos, 3), round(pos + ln, 3))
            if ln >= 0.13:
                pauses.append({"t0": round(pos, 3), "t1": round(pos + ln, 3)})
            pos += ln
    film = np.concatenate([np.zeros(int(LEAD * SR), dtype=np.float32), np.concatenate(pieces),
                           np.zeros(int(TAIL * SR), dtype=np.float32)])
    write_wav(os.path.join(HERE, "voice.wav"), film)
    dur_film = len(film) / SR

    # ---- the script, word by word, on the measured spans
    sentences = [ln.strip() for ln in open(os.path.join(HERE, "script", "pilot.txt"), encoding="utf-8") if ln.strip()]
    # a sentence runs from one boundary pause to the next; every other pause is inside a sentence
    ends = []
    for g0 in SENTENCE_ENDS:
        ends.append(min(range(len(gaps)), key=lambda i: abs(gaps[i][0] - g0)))
    groups, start = [], 0
    for e in ends + [len(spans)]:
        groups.append(list(range(start, e + (1 if e < len(spans) - 1 else 0))))
        start = e + 1
    groups = [g for g in groups if g]
    if len(groups) != len(sentences):
        raise SystemExit("script has %d sentences and the take gave %d groups" % (len(sentences), len(groups)))

    words, rows = [], []
    for si, (text, idxs) in enumerate(zip(sentences, groups)):
        toks = [w for w in text.replace(":", " ").replace("؟", " ").split() if w]
        weights = [len(w) + 1 for w in toks]
        total = float(sum(weights))
        spans_i = [new[i] for i in idxs]
        lens = [y - x for x, y in spans_i]
        speech_total = sum(lens)

        def speech_to_film(u):
            """a time measured from the start of the sentence's own speech, in film time"""
            u = max(0.0, min(speech_total, u))
            for (x, y), ln in zip(spans_i, lens):
                if u <= ln:
                    return x + u
                u -= ln
            return spans_i[-1][1]

        # words are split across the sentence's own spans in proportion to how long each span speaks, so a pause is
        # always a word boundary; inside a span the character weight places them
        n = len(toks)
        share = [max(1, int(round(n * ln / speech_total))) if speech_total else n for ln in lens]
        while sum(share) > n:
            share[share.index(max(share))] -= 1
        while sum(share) < n:
            share[share.index(max(share))] += 1
        row = {"i": si + 1, "t0": round(spans_i[0][0], 3), "t1": round(spans_i[-1][1], 3),
               "text": text, "words": []}
        k = 0
        for (x0, x1), cnt in zip(spans_i, share):
            if cnt <= 0:
                continue
            chunk = toks[k:k + cnt]
            wts = weights[k:k + cnt]
            k += cnt
            tt = x0
            tot = float(sum(wts)) or 1.0
            for w, wt in zip(chunk, wts):
                d = (x1 - x0) * wt / tot
                row["words"].append({"w": w, "s": round(tt, 3), "e": round(tt + d, 3)})
                words.append({"w": w, "s": round(tt, 3), "e": round(tt + d, 3), "line": si + 1})
                tt += d
        rows.append(row)

    # ---- the beats: the five pauses the chapters turn on, each the midpoint of a pause the film keeps
    edges = [0.0]
    for g0 in BOUNDARY_GAPS:
        key = min(gap_film, key=lambda k: abs(k - g0))
        f0, f1 = gap_film[key]
        edges.append(round((f0 + f1) / 2.0, 3))
    edges.append(round(dur_film, 3))
    edges = sorted(set(edges))
    beats = [{"i": i + 1, "t0": edges[i], "t1": edges[i + 1]} for i in range(len(edges) - 1)]

    tm = {"film": "attn_pilot", "voice": "voice.wav", "dur": round(dur_film, 3), "lead": LEAD, "tail": TAIL,
          "speech": [[round(x, 3), round(y, 3)] for x, y in new], "pauses": pauses,
          "lines": rows, "words": words, "beats": beats, "pauses_kept": len(pauses),
          "silent_share_pct": round(100 * sum(p["t1"] - p["t0"] for p in pauses) / dur_film, 1)}
    json.dump(tm, open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("voice.wav %.2f s, %d beats, %d pauses, silent %.1f%%, %d words"
          % (dur_film, len(beats), len(pauses), tm["silent_share_pct"], len(words)))
    for b in beats:
        print("  beat %d %6.2f-%6.2f  %.2fs" % (b["i"], b["t0"], b["t1"], b["t1"] - b["t0"]))
    print("  pauses: %s" % ", ".join("%.2f-%.2f" % (p["t0"], p["t1"]) for p in pauses))


if __name__ == "__main__":
    main()
