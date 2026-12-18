#!/usr/bin/env python3
"""Write docs/LINE_MAP.md from the built film and the measured take, so the map cannot drift from the build."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
html = open(os.path.join(HERE, "film.html"), encoding="utf-8").read()
i = html.index("const BEATS = ")
j = html.index(";\nconst WORDS", i)
beats = json.loads(html[i + len("const BEATS = "):j])
tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
WORDS = {round(w["s"], 3): w["w"] for w in tm["words"]}
out = ["# Line map: WhatsApp / Telegram", "",
       "One row per spoken line: the caption it carries, the object the line puts on the band, and the word each of",
       "the object's own motions waits for. The film is built from this map.",
       "", "| line | time | what is said | object | what moves, on which word |",
       "| --- | --- | --- | --- | --- |"]
for k, (b, ln) in enumerate(zip(beats, tm["lines"]), start=1):
    parts = []
    for role, t in sorted(b["roles"].items(), key=lambda kv: kv[1]):
        parts.append("`%s` «%s» %.2f" % (role, WORDS.get(round(t, 3), "?"), t))
    for cue, t in sorted(b["c"].items(), key=lambda kv: kv[1]):
        parts.append("*%s* «%s» %.2f" % (cue, WORDS.get(round(t, 3), "?"), t))
    out.append("| %d | %.2f-%.2f | %s | %s | %s |" % (k, b["t0"], b["t1"], ln["text"], b["kind"], " · ".join(parts)))
open(os.path.join(HERE, "docs", "LINE_MAP.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print("wrote docs/LINE_MAP.md, %d lines" % len(beats))
