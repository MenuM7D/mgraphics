#!/usr/bin/env python3
"""GATE caption-line: every caption sits on one wide line, measured with the caption's own font.

The owner's layout rule, from the 12 s film he praised: one wide caption line, never a wrapped one. A wrapped line is
not a reading-time question and it is not a taste question, so it is measured rather than eyeballed:

    python3 gates/caption_line_gate.py --project projects/wa_tg_full

The measurement is the caption's own typeface at the caption's own size (assets/fonts/NotoKufiArabic-Bold.ttf at 38 px,
shaped, through Pillow with raqm), against the caption band's real width (1080 minus the band's own 34 px insets). A
caption over the band fails and says by how much; the fix belongs in the caption table, not in the stylesheet, because
shrinking the type to fit a long line is how a style starts to drift.
"""
import argparse, json, os, sys

BAND = 1080 - 2 * 34
SIZE = 38
FONT_REL = os.path.join("assets", "fonts", "NotoKufiArabic-Bold.ttf")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.environ.get("MG_PROJECT", ""))
    a = ap.parse_args()
    proj = a.project or "."
    p = os.path.join(proj, "caption_chunks.json")
    if not os.path.exists(p):
        print("SKIP - not measured: %s has no caption_chunks.json" % proj)
        return 77
    caps = json.load(open(p, encoding="utf-8"))
    if not caps:
        print("FAIL caption-line: the caption table is empty - a pass over nothing is not a pass")
        return 1
    from PIL import ImageFont
    fpath = os.path.join(proj, FONT_REL)
    if not os.path.exists(fpath):
        print("FAIL caption-line: no font at %s, so the line width cannot be measured" % fpath)
        return 1
    font = ImageFont.truetype(fpath, SIZE)
    bad, widest = [], (0.0, "")
    for i, c in enumerate(caps):
        t = c.get("text") or ""
        w = float(font.getlength(t))
        if w > widest[0]:
            widest = (w, t)
        if w > BAND:
            words = max(1, len(t.split()))
            bad.append("caption %d is %.0f px on a %d px band (%.0f over, %.0f px a word): «%s»"
                       % (i + 1, w, BAND, w - BAND, w / words, t[:40]))
    for b in bad:
        print("FAIL caption-line: " + b)
    print("caption-line: %d captions measured with %s at %d px against a %d px band, widest %.0f px (%.0f%% of the band)"
          % (len(caps), os.path.basename(FONT_REL), SIZE, BAND, widest[0], 100.0 * widest[0] / BAND))
    if bad:
        return 1
    print("PASS caption-line: every caption fits its band on one line")
    return 0


if __name__ == "__main__":
    sys.exit(main())
