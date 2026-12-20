"""GATE no progress: no film shows a bar that reads as a progress bar or a length indicator.

The owner stopped the shopping film on 2026-12-12 with «كلو تمام بس شريط التقدم الي ف كل المشاهد م عايزو». What he
stopped on was the accent rule that crossed every object: on screen it is a thin flat bar whose length grows through
the beat, which is exactly what a viewer reads as a progress bar. It was not a styling problem, so the answer is not a
restyle: the device is gone from the films and from the template, and this gate keeps it gone.

Measured on the delivered frames, not on the source, because that is what the viewer sees. A bar is:

  * flat: one colour across its length, standing on a different colour above and below it (not a gradient, not the
    transition band between a card and its ground - a band that is merely the blend of its two neighbours is not a bar);
  * thin: two to eight pixels tall, at least 120 px long;
  * a progress device: it is present through most of its beat AND its length grows through the beat, monotonically.

That last clause is what separates a progress bar from everything else that is thin and changes: the caption's
current-word mark jumps from word to word and changes length with the word, so it is not monotonic and is not this
device. A bar that grows on 70% of the samples it appears in, by at least 30% of its first length, is.

    python3 gates/no_progress_gate.py --project projects/shopping3
    python3 gates/no_progress_gate.py --video fixtures/negative/progress_rail/rail.mp4   # must fail
"""
import glob
import json
import os
import re
import subprocess
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.path()

FPS_SAMPLE = 10       # samples a second: a progress bar grows smoothly, 10 points a second is plenty to see it
EDGE = 12             # a step of 12 in any channel is an edge between two surfaces
MIN_LEN = 120         # shorter than this is a dash or a word mark, not a bar across a scene
MAX_H = 8             # thin means thin: the rail measured 4 px
GAP = 3               # antialiasing leaves one- and two-pixel holes in an edge; bridge them
CONTRAST = 15         # a bar stands at least this far from the colour above and below it
CAPTION_TOP = 1330    # the caption band starts here: type that grows word by word is not a length indicator
COVER = 0.5           # present in at least half the beat's samples
GROWTH = 1.30         # its length must grow by 30% ...
MONOTONE = 0.70       # ... and grow on 70% of the steps, not jump around like a word mark
W, H = 1080, 1920

# the template side: a declared progress device is a failure even before it is rendered. Named by what it is, not by
# the word "rail": a 3 px vertical connector between two stages is called a rail too, and it is not this device.
DEVICE = re.compile(r'(id\s*=\s*"chapter"|class\s*=\s*"[^"]*(\bchapter-rule\b|progress))')


def dilate(m, g=GAP):
    out = m.copy()
    for k in range(1, g + 1):
        out[:, k:] |= m[:, :-k]
        out[:, :-k] |= m[:, k:]
    return out


def runs(row):
    idx = [int(v) for v in row.nonzero()[0]]
    if not idx:
        return []
    out, s, p = [], idx[0], idx[0]
    for x in idx[1:]:
        if x == p + 1:
            p = x
            continue
        out.append((s, p))
        s = p = x
    out.append((s, p))
    return out


def blend(c, up, dn):
    """True when c is only the transition between up and dn, not something drawn on top of both."""
    d = dn - up
    if abs(d).max() < 20:
        return False
    t = float(((c - up) * d).sum() / (d * d).sum())
    if not (0.02 <= t <= 0.98):
        return False
    return abs(c - (up + t * d)).max() <= 14


def bars(img):
    """[(y, height, x0, x1)] of every flat thin bar in one frame."""
    import numpy as np
    i = img.astype(np.int16)
    edge = np.abs(i[:-1] - i[1:]).max(axis=2) > EDGE
    ed = dilate(edge)
    out = []
    for y in range(H - 1):
        for (a, b) in runs(ed[y]):
            if b - a + 1 < MIN_LEN or edge[y, a:b + 1].mean() < 0.8:
                continue
            for h in range(2, MAX_H + 1):
                yy = y + h
                if yy >= H - 1:
                    break
                if edge[yy, a:b + 1].mean() < 0.8:
                    continue
                c = i[y + 1:yy, a:b + 1].reshape(-1, 3).mean(axis=0)
                up = i[max(0, y - 4), a:b + 1].reshape(-1, 3).mean(axis=0)
                dn = i[min(H - 1, yy + 4), a:b + 1].reshape(-1, 3).mean(axis=0)
                if min(abs(c - up).max(), abs(c - dn).max()) < CONTRAST or blend(c, up, dn):
                    break
                out.append((y + 1, h, a, b))
                break
    return out


def spans(mp4):
    """The film's own beats, so a bar is judged inside the beat it belongs to."""
    tl = os.path.join(PROJECT, "build", "timeline.json")
    if os.path.exists(tl):
        d = json.load(open(tl, encoding="utf-8"))
        out = [(s, s + du) for s, du in zip(d.get("starts", []), d.get("durs", []))]
        if out:
            return out
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                        "csv=p=0", mp4], capture_output=True, text=True)
    try:
        return [(0.0, float(r.stdout.strip()))]
    except ValueError:
        return []


def main():
    argv = _project.strip_project(sys.argv[1:])
    video = None
    if "--video" in argv:
        video = os.path.abspath(argv[argv.index("--video") + 1])
    else:
        mp4s = sorted(glob.glob(os.path.join(PROJECT, "*.mp4")) + glob.glob(os.path.join(PROJECT, "out", "*.mp4")))
        if mp4s:
            video = mp4s[-1]
    if not video or not os.path.exists(video):
        print("FAIL no-progress: no rendered film to measure in %s - a pass over nothing is not a pass"
              % _project.rel(PROJECT))
        return 1

    # the template: the device is not allowed to come back in the source either
    bad = []
    for f in ("film.html",):
        p = os.path.join(PROJECT, f)
        if os.path.exists(p):
            for m in DEVICE.finditer(open(p, encoding="utf-8").read()):
                bad.append("%s declares a progress device: %r" % (f, m.group(0)))
    for p in glob.glob(os.path.join(PROJECT, "scenes", "*.html")):
        for m in DEVICE.finditer(open(p, encoding="utf-8").read()):
            bad.append("%s declares a progress device: %r" % (os.path.basename(p), m.group(0)))

    import numpy as np
    sp = spans(video)
    print("measured on %s, %d beat(s)" % (os.path.basename(video), len(sp)))
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=%d" % FPS_SAMPLE,
                             "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    size = W * H * 3
    tracks = {}     # (span, y//8) -> {"y": y, "h": h, "lens": {t: longest segment}}
    n = 0
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        t = n / float(FPS_SAMPLE)
        n += 1
        k = 0
        for j, (s, e) in enumerate(sp):
            if s <= t < e:
                k = j
                break
        img = np.frombuffer(buf, dtype=np.uint8).reshape(H, W, 3)
        seen = {}
        for (y, h, a, b) in bars(img):
            # the caption is a line of type, not a bar: it sits at the bottom of the frame and its own width grows as
            # the words arrive, which is the engine working. Reading that as a progress bar is the gate punishing
            # something natural - the owner's rule is that the gate is what gets fixed in that case.
            if y >= CAPTION_TOP:
                continue
            key = (k, y // 8)
            # a bar is one object: a row of separate segments (a row of chips, say) is not a bar that grew, so
            # only the longest segment at a given height counts, and separate segments are never joined into one
            if b - a + 1 > seen.get(key, (0, 0))[0]:
                seen[key] = (b - a + 1, (y, h, a, b))
        for key, (ln, (y, h, a, b)) in seen.items():
            tr = tracks.setdefault(key, {"y": y, "h": h, "lens": {}})
            tr["lens"][t] = (a, b)
    proc.wait()
    if n < 10:
        print("FAIL no-progress: %d frames decoded from %s" % (n, os.path.basename(video)))
        return 1

    worst = []
    for (k, _), tr in sorted(tracks.items()):
        s, e = sp[k]
        total = max(1, int(round((e - s) * FPS_SAMPLE)))
        ts = sorted(tr["lens"])
        cover = len(ts) / float(total)
        if cover < COVER or len(ts) < 4:
            continue
        L = [tr["lens"][t][1] - tr["lens"][t][0] + 1 for t in ts]
        growth = max(L) / float(max(1, min(L)))
        up = sum(1 for a, b in zip(L, L[1:]) if b > a + 1)
        steps = sum(1 for a, b in zip(L, L[1:]) if abs(b - a) > 1)
        mono = up / float(steps) if steps else 0.0
        worst.append((growth, mono, cover, s, tr["y"], tr["h"], L[0], L[-1], k))
    worst.sort(key=lambda r: -r[0])
    for g, mo, cov, s, y, h, l0, l1, k in worst[:6]:
        print("  beat %d  y=%4d h=%d  len %d -> %d  (x%.2f, grows on %.0f%% of steps, present %.0f%%)"
              % (k + 1, y, h, l0, l1, g, mo * 100, cov * 100))

    for g, mo, cov, s, y, h, l0, l1, k in worst:
        if g >= GROWTH and mo >= MONOTONE:
            bad.append("beat %d: a %d px bar at y=%d grows %d -> %d px through the beat (x%.2f, %.0f%% of its steps "
                       "go up) - that is a progress bar" % (k + 1, h, y, l0, l1, g, mo * 100))
    if bad:
        print("\nFAIL no-progress: %d problem(s)" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("\nPASS no-progress: no bar in this film grows through its beat, and no scene declares one")
    return 0


if __name__ == "__main__":
    sys.exit(main())
