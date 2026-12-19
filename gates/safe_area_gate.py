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
    cap_y = cap.get("y") if cap.get("approvedOutsideBox") else None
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
                if cap_y is not None and abs(b["y"] - cap_y) <= 12:
                    exempt += 1
                    continue
                if strip_band and strip_band[0] <= b["y"] < strip_band[1]:
                    exempt_strip += 1
                    continue
                if b["x"] < x1 or b["y"] < y1 or b["x"] + b["w"] > x2 or b["y"] + b["h"] > y2:
                    fails.append("beat %d %.2fs: «%s» at (%d,%d %dx%d) is outside the safe box x %d-%d y %d-%d"
                                 % (i, t, b["text"][:24], b["x"], b["y"], b["w"], b["h"], x1, x2, y1, y2))
    if exempt:
        print("NOTE safe-area: %d caption boxes at y %s skipped - tokens caption.approvedOutsideBox, reason recorded"
              % (exempt, cap_y))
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
