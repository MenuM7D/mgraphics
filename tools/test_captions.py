#!/usr/bin/env python3
"""The caption chunker, tested where the bug lives: a break at a space chosen by length.

    python3 tools/test_captions.py

Measured 2026-12-07 on the Ergo build: a 46-character cap broke a spoken question at an arbitrary space and dropped
the rest, and the last beat shipped as "...الذكاء الاصطناعي بيبني" with no ؟ while every metadata check passed. So the
chunker breaks only at punctuation, the chunks rejoin to the line exactly, and a long line with no punctuation is
returned whole rather than cut.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.captions import BREAK, chunk_line  # noqa: E402

LONG = ('الذكاء الاصطناعي بيبني حاجات كتير، وده اللي بيخلي الشغل أسرع. '
        'بس إحنا لسه محتاجين نسأل: هل ده كفاية؟')
UNBROKEN = ' '.join(['الذكاء الاصطناعي'] * 12)


def main():
    fails = []
    chunks = chunk_line(LONG)
    if ' '.join(chunks) != LONG:
        fails.append('the chunks do not rejoin to the line: a chunk dropped or reordered text')
    for c in chunks:
        if not c.endswith(BREAK):
            fails.append(f'a chunk ends mid-phrase, not at punctuation: ...{c[-28:]!r}')
    if len(chunks) < 2:
        fails.append('a three-sentence line came back as one chunk')
    if not chunks[-1].endswith('؟'):
        fails.append(f'the question lost its ؟: the last chunk is ...{chunks[-1][-28:]!r}')
    whole = chunk_line(UNBROKEN)
    if whole != [UNBROKEN]:
        fails.append(f'a line with no punctuation was cut anyway: {whole}')
    if chunk_line('') != []:
        fails.append('an empty line should give no chunks')
    if fails:
        print(f'CAPTIONS: {len(fails)} failure(s)')
        for f in fails:
            print('  ✗', f)
        return 1
    print(f'captions ok: {len(chunks)} chunks for {len(LONG)} characters, every one closing at punctuation, '
          f'the line rejoined exactly')
    return 0


if __name__ == '__main__':
    sys.exit(main())
