"""GATE fill: no shot leaves a dead band at the top or the bottom, and every shot touches at least two edges.

Frame 0 shipped as a headline with a card-shaped hole under it. A shot is full when its ink reaches the frame, not
when its boxes fit inside it. Measured on the rendered frames: the empty rows above the first ink and below the last
must stay under tokens()["safe"]["deadBand"], and ink must reach at least two of the four edges.

    python3 gates/fill_gate.py --project projects/wa_tg_v2
"""
import json
import os
import subprocess
import sys
import time

import _decl
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine.style_tokens import tokens          # noqa: E402

PROJECT = _project.path()
SAMPLES = 4
TOL = 26        # a pixel this close to the paper colour is background, not ink


def gray(p, w=108, h=192):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", "scale=%d:%d,format=gray" % (w, h), "-f", "rawvideo", "-"],
                       capture_output=True)
    import numpy as np
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(h, w).astype(int)


def main():
    dead = tokens()["safe"]["deadBand"]
    tl = os.path.join(PROJECT, "build", "timeline.json")
    frames = os.path.join(PROJECT, "frames")
    if not os.path.exists(tl):
        print("FAIL fill: no build/timeline.json")
        return 1
    if not os.path.isdir(frames):
        print("FAIL fill: no frames to measure - the shot has not been rendered")
        return 1
    # Stale frames are not evidence. This gate passed a shot with a 770 px dead band because the frames it measured
    # predated the film it was measuring; it now refuses to measure a render older than the film.
    film = os.path.join(PROJECT, "film.html")
    if os.path.exists(film):
        newest = max((os.path.getmtime(os.path.join(frames, f)) for f in os.listdir(frames) if f.endswith(".png")), default=0)
        if newest < os.path.getmtime(film):
            print("FAIL fill: the frames are older than film.html - re-render before measuring (measured frames: %s)"
                  % time.strftime("%H:%M:%S", time.localtime(newest)))
            return 1
    import numpy as np
    tk = tokens()
    safe = tk["safe"]
    cap = tk.get("caption") or {}
    # The frame is measured inside the content area: from the top safe inset down to the platform-UI line, which is where
    # the app's own chrome begins on a 9:16 short. The band below that line is reserved on purpose and is not emptiness
    # to fill (main, 20 Dec 2026). The line is read from the tokens, not decided here, and it is printed with the band it
    # excluded so the exclusion is visible in every run.
    y1 = int(safe["y1"])
    ui = int(cap["y"]) if cap.get("approvedOutsideBox") else int(safe["y2"])
    data = json.load(open(tl, encoding="utf-8"))
    # A beat declares whether it is a scene or a title. The edge clause exists to catch a subject stranded in air; a title
    # is centred by form, so the clause does not apply to it. The kind is read from the film's own declaration and printed
    # on every run, so no film can quietly reclassify a weak scene as a title: a beat that declares no kind fails here
    # rather than being guessed (main, 20 Dec 2026).
    decl = {x["shot"]: x.get("kind") or "" for x in (_decl.shots(PROJECT) or [])}
    fails, checked = [], 0
    print("fill: measuring y %d to %d (platform-UI line from tokens.caption.y); the band below %d is excluded"
          % (y1, ui, ui))
    for i, (s, d) in enumerate(zip(data["starts"], data["durs"]), start=1):
        for k in range(SAMPLES):
            t = s + d * (0.20 + 0.60 * k / max(1, SAMPLES - 1))
            f = os.path.join(frames, "f%05d.png" % int(round(t * 60)))
            if not os.path.exists(f):
                continue
            a = gray(f)
            h, w = a.shape
            paper = int(np.median(a[0:8, 0:8]))
            ink = np.abs(a - paper) > TOL
            r1, r2 = int(y1 / 1920 * h), int(ui / 1920 * h)
            band = ink[r1:r2, :]
            rows = np.where(band.any(axis=1))[0]
            cols = np.where(band.any(axis=0))[0]
            if len(rows) == 0:
                fails.append("beat %d %.2fs: the content area is empty" % (i, t))
                continue
            checked += 1
            top_px = rows[0] / h * 1920
            bot_px = (band.shape[0] - 1 - rows[-1]) / h * 1920
            edges = sum([cols[0] <= 2, cols[-1] >= w - 3, rows[0] <= 1, rows[-1] >= band.shape[0] - 2])
            if top_px > dead or bot_px > dead:
                fails.append("beat %d %.2fs: empty band top %.0f px / bottom %.0f px (limit %d)"
                             % (i, t, top_px, bot_px, dead))
            kind = decl.get(i, "") if decl else ""
            clause = "empty-band only" if kind == "title" else "empty-band + two-edges"
            print("beat %d %.2fs: kind=%s, clause=%s, edges=%d" % (i, t, kind or "UNDECLARED", clause, edges))
            if not kind:
                fails.append("beat %d: no declared kind (scene or title) - fill does not guess" % i)
            elif kind not in ("scene", "title"):
                fails.append("beat %d: kind %r is neither scene nor title" % (i, kind))
            elif kind == "scene" and edges < 2:
                fails.append("beat %d %.2fs: ink touches %d edge(s), a scene needs 2" % (i, t, edges))
    if checked == 0:
        print("FAIL fill: measured no frame - a pass over nothing is not a pass")
        return 1
    for m in fails:
        print("FAIL fill: " + m)
    if fails:
        return 1
    print("PASS fill: %d frames inside y %d-%d, no dead band over %d px and two edges touched" % (checked, y1, ui, dead))
    return 0


if __name__ == "__main__":
    sys.exit(main())
