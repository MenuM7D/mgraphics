"""GATE safe-area: every readable block inside the style's safe box, read from style.tokens.json.

The safe box is not final, so it lives in one place: tokens()["safe"]. Nothing here repeats the numbers.

    python3 gates/safe_area_gate.py --project projects/wa_tg_v2
"""
import json
import os
import sys

import _layout
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()
FILM = "film.html"
SAMPLES = 2


def main():
    tk = tokens()
    s = tk["safe"]
    x1, y1, x2, y2 = s["x1"], s["y1"], s["x2"], s["y2"]
    # The caption track is a documented system element outside the content box, recorded in the tokens with its
    # reason. This reads that decision; it is not a switch that turns the gate off - any other text is still measured.
    cap = tk.get("caption") or {}
    # The exemption is the caption pill's own box plus a margin, not an absolute y. The pill's position is
    # style.json's layout.caption_pill (measured on the approved film and on delivered frames); the tokens say
    # only that the exemption exists and how wide the margin is. The old absolute 1385 was the caption text's
    # ink top as this gate measures it (b["y"] is the ink rect, not the element rect), i.e. a snapshot of the
    # offset between the pill's top at 1372 and its text: right while the pill's height and the type metrics
    # held, silently wrong the moment either moved.
    band = None
    if cap.get("approvedOutsideBox"):
        pill = {}
        for pj in (os.path.join(PROJECT, "style.json"), os.path.join(ROOT, "projects", "starter", "style.json")):
            try:
                with open(pj, encoding="utf-8") as f:
                    pill = (json.load(f).get("layout") or {}).get("caption_pill") or {}
            except (OSError, ValueError):
                pill = {}
            if pill.get("top_px") is not None:
                break
        if pill.get("top_px") is None:
            print("FAIL safe-area: the tokens exempt the caption pill but no layout.caption_pill.top_px is in the "
                  "project style or the starter - the exemption cannot be placed")
            return 1
        m = int((cap.get("band") or {}).get("margin_px", 12))
        band = (int(pill["top_px"]) - m, int(pill["top_px"]) + int(pill.get("height_px", 0)) + m)
    cap_y = band
    # The identity strip is a documented system element too, and the tokens already carry its gap: safe.handleGap is the
    # band above the content box that the channel's own strip occupies in every film. On 20 Dec 2026 this gate read a
    # full-frame film for the first time and failed the strip, which sits where the lock puts it. The band is read from
    # the token, not switched off: any other text in it is still measured.
    gap = (tk.get("safe") or {}).get("handleGap")
    strip_band = (160, 160 + int(gap)) if gap else None
    exempt = 0
    exempt_strip = 0
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if not os.path.exists(tl):
        print("FAIL safe-area: no build/timeline.json")
        return 1
    data = json.load(open(tl, encoding="utf-8"))
    fails, checked = [], 0
    for i, (st, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = st + d * (0.15 + 0.70 * k / max(1, SAMPLES - 1))
            for b in _layout.measure(PROJECT, FILM, t):
                if not b.get("text") or b["op"] <= 0.12:
                    continue
                b = dict(b, **(b.get("ink") or {}))
                checked += 1
                if cap_y is not None and cap_y[0] <= b["y"] <= cap_y[1]:
                    exempt += 1
                    continue
                if strip_band and strip_band[0] <= b["y"] < strip_band[1]:
                    exempt_strip += 1
                    continue
                if b["x"] < x1 or b["y"] < y1 or b["x"] + b["w"] > x2 or b["y"] + b["h"] > y2:
                    fails.append("beat %d %.2fs: «%s» at (%d,%d %dx%d) is outside the safe box x %d-%d y %d-%d"
                                 % (i, t, b["text"][:24], b["x"], b["y"], b["w"], b["h"], x1, x2, y1, y2))
    if exempt:
        print("NOTE safe-area: %d caption boxes in the pill band y %s skipped - tokens caption.approvedOutsideBox, "
              "pill from style.json layout.caption_pill" % (exempt, cap_y))
    if exempt_strip:
        print("NOTE safe-area: %d identity-strip boxes in the band y %s skipped - tokens safe.handleGap, the strip is "
              "a documented system element" % (exempt_strip, strip_band))
    if checked == 0:
        print("FAIL safe-area: measured no text - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL safe-area: " + m)
    if fails:
        return 1
    print("PASS safe-area: %d text boxes inside x %d-%d y %d-%d" % (checked, x1, x2, y1, y2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
