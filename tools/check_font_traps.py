#!/usr/bin/env python3
"""List words in a built HTML file that carry a known Arabic font trap.

Reports candidates for a human to read at final size; it does not judge the
rendering. See docs/ARABIC_FONT_TRAPS.md.

    python3 tools/check_font_traps.py projects/reel_ref_clone/film8.html
"""
import html
import re
import sys

AR = "\u0600-\u06FF"
TRAPS = [
    ("haa_loop", re.compile("[\u0647]"),
     "Cairo Black draws ه as a loop that reads as م"),
    ("nun_medial_yaa", re.compile("\u0646(?=\u064A)"),
     "Cairo Black draws medial ن before ي with two dots, reads as ت"),
]


def words(text):
    text = html.unescape(text)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.findall("[" + AR + r"]+(?:[" + AR + r"]| )*", text)


def main(path):
    raw = open(path, encoding="utf-8").read()
    hits = {}
    for chunk in words(raw):
        for w in re.split(r"\s+", chunk):
            if not w or not re.search("[" + AR + "]", w):
                continue
            for name, rx, why in TRAPS:
                if rx.search(w):
                    hits.setdefault(w, []).append((name, why))
    if not hits:
        print("no trapped joins found in", path)
        return 0
    for w in sorted(hits):
        names = sorted({n for n, _ in hits[w]})
        print(f"{w:24s} {', '.join(names)}")
    print()
    print("read these words at final size before the line is approved:")
    for name, _, why in TRAPS:
        print(f"  {name}: {why}")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "film8.html"))
