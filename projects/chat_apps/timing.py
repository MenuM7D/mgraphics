#!/usr/bin/env python3
"""Measure the take: the pauses it was read with, one span per line, and word times inside each span.

    python3 timing.py voice.wav

The script is `script/chat_apps.txt`, one line per shot, verbatim. Nothing here rewrites it and nothing here guesses a
time from a character count alone: a line boundary is the midpoint of a pause measured in the audio, and the pauses are
found first, then matched to the six places the read turns. Word times inside a line are distributed across the line's
measured speech span by character weight, the same method as the locked film (docs/STYLE_LOCK.md 5).

The film's rule is that the take is used as it came out (docs/STYLE_LOCK.md 6): no speed-up, no slow-down, no cut, no
splice. This file only measures it.
"""
import argparse
import array
import json
import os
import re
import sys
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "script", "chat_apps.txt")
CLEAN = re.compile(r"[\u060c.,\u061f!\u2026:\u061b\u0640]")
VOICE_FLOOR = 0.035
PAUSE_MIN = 0.25        # a pause shorter than this is a breath inside a line, not a turn between two


def norm(w):
    return CLEAN.sub("", w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--floor", type=float, default=VOICE_FLOOR)
    ap.add_argument("--pause-min", type=float, default=PAUSE_MIN)
    a = ap.parse_args()

    lines = [l.strip() for l in open(SCRIPT, encoding="utf-8").read().splitlines() if l.strip()]
    if not lines:
        print("FAIL: %s is empty" % SCRIPT)
        return 1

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
    voiced = [r / peak > a.floor for r in rms]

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

    usable = [(s, e) for s, e in pauses if (e - s) >= a.pause_min]
    turns = len(lines) - 1
    if len(usable) < turns:
        print("FAIL: %d line(s) need %d turns between them and the take has %d pause(s) of %.2f s or more - the read "
              "has to leave a pause at each turn; refusing to invent a boundary" % (len(lines), turns, len(usable),
                                                                                  a.pause_min))
        return 1

    # where the read is expected to turn, from how long each line is; the measured pause nearest each of those wins
    weights = [len(norm(l)) for l in lines]
    total = float(sum(weights))
    speech = (last - first) * 0.01
    expected, acc = [], 0
    for wt in weights[:-1]:
        acc += wt
        expected.append(first * 0.01 + speech * acc / total)

    picked, taken = [], set()
    for want in expected:
        best = None
        for n, (s, e) in enumerate(usable):
            if n in taken:
                continue
            d = abs((s + e) / 2 - want)
            if best is None or d < best[0]:
                best = (d, n, s, e)
        taken.add(best[1])
        picked.append((best[2], best[3]))
    breaks = sorted(picked)

    out_lines, t_cursor = [], 0.0
    for i, line in enumerate(lines):
        t0 = 0.0 if i == 0 else round((breaks[i - 1][0] + breaks[i - 1][1]) / 2, 3)
        t1 = round(dur, 3) if i == len(lines) - 1 else round((breaks[i][0] + breaks[i][1]) / 2, 3)
        s0 = 0.0 if i == 0 else breaks[i - 1][1]
        s1 = round(dur, 3) if i == len(lines) - 1 else breaks[i][0]
        words = [w for w in line.split() if norm(w)]
        wsum = float(sum(len(norm(w)) for w in words)) or 1.0
        acc, wl = s0, []
        for w in words:
            share = len(norm(w)) / wsum
            ws = round(acc, 3)
            we = round(acc + share * (s1 - s0), 3)
            wl.append({"w": w, "s": ws, "e": we})
            acc += share * (s1 - s0)
        out_lines.append({"i": i + 1, "text": line, "t0": t0, "t1": t1, "dur": round(t1 - t0, 3),
                          "speech": [round(s0, 3), round(s1, 3)], "words": wl})
        t_cursor = t1

    data = {"film": "chat_apps", "voice": os.path.basename(a.wav), "dur": round(dur, 3),
            "pauses": [[s, e] for s, e in pauses],
            "turns": [[round((s + e) / 2, 3), round(e - s, 3)] for s, e in breaks],
            "lines": out_lines}
    with open(os.path.join(HERE, "timing.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)

    print("take %.3f s, %d line(s), %d pause(s), %d turn(s)" % (dur, len(lines), len(pauses), len(breaks)))
    print("  %-3s %-7s %-7s %-6s %s" % ("#", "start", "end", "dur", "line"))
    for l in out_lines:
        print("  %-3d %-7.2f %-7.2f %-6.2f %s" % (l["i"], l["t0"], l["t1"], l["dur"], l["text"][:44]))
    print("wrote timing.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
