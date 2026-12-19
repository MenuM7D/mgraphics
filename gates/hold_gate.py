"""GATE hold: every line stays on screen for its reading time.

A caption that leaves before the eye has read it is a caption nobody read. The hold is computed from the token file
(holdBase + holdPerWord x words, never under holdMin), so the number moves in one place.

    python3 gates/hold_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()


def main():
    txt = tokens()["text"]
    p = os.path.join(PROJECT, "caption_chunks.json")
    if not os.path.exists(p):
        print("FAIL hold: no caption_chunks.json")
        return 1
    chunks = json.load(open(p, encoding="utf-8"))
    if not chunks:
        print("FAIL hold: the caption list is empty")
        return 1
    ends = [c["start"] for c in chunks[1:]] + [None]
    fails, checked = [], 0
    for c, end in zip(chunks, ends):
        words = len((c.get("text") or " ".join(c.get("w") or [])).split())
        need = max(txt["holdMin"], txt["holdBase"] + txt["holdPerWord"] * words)
        if end is None:
            continue
        got = end - c["start"]
        checked += 1
        if got < need - 0.02:
            fails.append("«%s» holds %.2f s, needs %.2f s for %d words"
                         % ((c.get("text") or " ".join(c.get("w") or []))[:26], got, need, words))
    for f in fails:
        print("FAIL hold: " + f)
    if fails:
        return 1
    print("PASS hold: %d lines, every one held for its reading time" % checked)
    return 0


if __name__ == "__main__":
    sys.exit(main())
