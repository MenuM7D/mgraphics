#!/usr/bin/env python3
"""Measure the take for this film: one span per line, and word times inside each span.

    python3 timing_from_whisper.py /tmp/whisper.json

The take is the 57.84 s score the owner approved the script on: the voice, the music bed and the effects are one
mixed file, so a pause cannot be found by energy alone (the bed never goes quiet enough for a fixed floor). The
pauses are read off the transcriber's own segment boundaries instead: a gap between two segments is a pause in the
read, and a line boundary is the midpoint of the pause between the last word of one line and the first word of the
next (docs/STYLE_LOCK.md 5).

Word times inside a line are distributed by character weight across that line's measured speech span, the same
method the locked film uses. Nothing here rewrites the script and nothing here guesses a boundary.
"""
import json
import re
import sys

HERE = "/tmp/mgraphics/projects/wa_tg"
SCRIPT = HERE + "/script/wa_tg.txt"
CLEAN = re.compile(r"[\u060c.,\u061f!\u2026:\u061b\u0640]")

# which transcriber segments make up each script line (segment start times, from /tmp/whisper.json)
LINE_SEGMENTS = [
    (0.00, 4.90),    # 1  واتساب وتيليجرام الاتنين شات بس كل واحد فيهم أحسن في حاجة مختلفة
    (4.90, 9.38),    # 2  نبدأ بالأرقام
    (9.38, 12.36),   # 3  1024
    (12.36, 14.94),  # 4  يعني جروب بآلاف
    (14.94, 18.72),  # 5  2 جيجا
    (18.72, 22.10),  # 6  البريميوم
    (22.10, 27.28),  # 7  كلاود
    (27.28, 31.48),  # 8  مربوط بجهازك
    (31.48, 35.56),  # 9  مشفّر
    (35.56, 40.94),  # 10 على السيرفر
    (40.94, 47.42),  # 11 الخصوصية أولوية
    (48.00, 50.76),  # 12 في مصر
    (51.28, 53.68),  # 13 القنوات
    (54.28, 57.62),  # 14 الخلاصة
]


def norm(w):
    return CLEAN.sub("", w)


def main():
    seg = json.load(open(sys.argv[1], encoding="utf-8"))["segments"]
    lines = [l.strip() for l in open(SCRIPT, encoding="utf-8").read().splitlines() if l.strip()]
    assert len(lines) == len(LINE_SEGMENTS), (len(lines), len(LINE_SEGMENTS))

    # speech span of each line: first segment's start to last segment's end inside the line's window
    spans = []
    for t0, t1 in LINE_SEGMENTS:
        inside = [s for s in seg if s["start"] >= t0 - 0.02 and s["start"] < t1 - 0.001]
        if not inside:
            raise SystemExit("no transcriber segment inside %.2f-%.2f" % (t0, t1))
        spans.append([round(inside[0]["start"], 3), round(inside[-1]["end"], 3)])

    # a line boundary is the midpoint of the pause between two lines; the film's own spans run boundary to boundary
    bounds = [0.0]
    for k in range(len(spans) - 1):
        bounds.append(round((spans[k][1] + spans[k + 1][0]) / 2, 3))
    bounds.append(57.84)
    pauses = [[spans[k][1], spans[k + 1][0]] for k in range(len(spans) - 1)]

    out_lines = []
    for i, (text, sp) in enumerate(zip(lines, spans)):
        words = text.split()
        weights = [len(norm(w)) + 1 for w in words]
        total = float(sum(weights))
        a, b = sp
        span = b - a
        t, acc = a, 0.0
        wl = []
        for w, wt in zip(words, weights):
            s = t
            acc += wt
            e = a + span * acc / total
            wl.append({"w": w, "s": round(s, 3), "e": round(e, 3)})
            t = e
        out_lines.append({"i": i + 1, "text": text, "t0": bounds[i], "t1": bounds[i + 1],
                          "dur": round(bounds[i + 1] - bounds[i], 3), "speech": [a, b], "words": wl})

    flat = [w for ln in out_lines for w in ln["words"]]
    tm = {"film": "wa_tg", "voice": "voice.wav", "dur": 57.84, "pauses": pauses,
          "turns": [[round((a + b) / 2, 3), round(b - a, 3)] for a, b in pauses],
          "lines": out_lines, "words": flat}
    json.dump(tm, open(HERE + "/timing.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d lines, %d words, %.2f s" % (len(out_lines), len(flat), tm["dur"]))
    for ln in out_lines:
        print("  %2d %6.2f-%6.2f  speech %6.2f-%6.2f  %s" % (ln["i"], ln["t0"], ln["t1"], ln["speech"][0],
                                                             ln["speech"][1], ln["text"][:44]))


if __name__ == "__main__":
    main()
