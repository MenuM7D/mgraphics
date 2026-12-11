"""GATE empty-region: how much of each beat is bare ground.

style.json has carried this rule since the start (`checks.empty_region`: at most 60% of columns without substantial
content, at most a 96 px dead strip at either edge) and every beat in this project declared the same waiver, so the
rule has never run on this film. This gate measures it on the rendered master: one frame at 70% of each beat, the
ground colour taken from the frame itself, a column counted as content when at least 1% of its pixels differ from the
ground. It reports; `--strict` fails.

    python3 gates/empty_region.py projects/mesh3arf_reel_achird
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import _project  # noqa: E402
from PIL import Image  # noqa: E402

PROJECT = _project.path()
pdir = PROJECT if os.path.isabs(PROJECT) else os.path.join(ROOT, PROJECT)
style = json.loads(open(os.path.join(pdir, "style.json"), encoding="utf-8").read())
cfg = json.loads(open(os.path.join(pdir, "config.json"), encoding="utf-8").read())
tl = json.loads(open(os.path.join(pdir, "build", "timeline.json"), encoding="utf-8").read())
limits = (style.get("checks") or {}).get("empty_region") or {}
max_share = limits.get("max_share", 0.6)
max_strip = limits.get("max_strip", 96)
master = os.path.join(pdir, "out", "master.mp4")
if not os.path.exists(master):
    print("GATE empty-region: FAIL - no out/master.mp4 to measure")
    raise SystemExit(1)

THRESH = 18          # a channel this far from the ground is content, not compression noise
MIN_PX = 19          # 1% of a column's height
tmp = tempfile.mkdtemp()
print("limits from style.json: empty columns <= %.0f%%, dead edge strip <= %dpx"
      % (max_share * 100, max_strip))
print("beat   at      empty columns        edge strip   verdict")
rows = []
bad = 0
for i, dur in enumerate(tl["durs"], start=1):
    t = tl["starts"][i - 1] + 0.7 * dur
    png = os.path.join(tmp, "b%02d.png" % i)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "%.3f" % t, "-i", master, "-frames:v", "1", png],
                   check=True)
    im = Image.open(png).convert("RGB")
    w, h = im.size
    px = im.load()
    counts = {}
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            counts[px[x, y]] = counts.get(px[x, y], 0) + 1
    ground = max(counts.items(), key=lambda kv: kv[1])[0]
    content_cols = []
    for x in range(w):
        n = 0
        for y in range(0, h, 2):
            r, g, b = px[x, y]
            if max(abs(r - ground[0]), abs(g - ground[1]), abs(b - ground[2])) > THRESH:
                n += 1
                if n >= MIN_PX // 2:
                    break
        content_cols.append(n >= MIN_PX // 2)
    empty = sum(1 for c in content_cols if not c)
    share = empty / w
    left = 0
    while left < w and not content_cols[left]:
        left += 1
    right = 0
    while right < w and not content_cols[w - 1 - right]:
        right += 1
    strip = max(left, right)
    waiver = (cfg["scenes"][i - 1] or {}).get("empty_region_ok")
    over = share > max_share or strip > max_strip
    if over and not waiver:
        bad += 1
    rows.append((i, t, share, strip, over, bool(waiver)))
    print("%-6d %-7.2f %-19s %-12s %s" % (i, t, "%.0f%% (%d cols)" % (share * 100, empty),
                                          "%dpx %s" % (strip, "L" if left >= right else "R"),
                                          ("OVER" if over else "ok") + (" (waived)" if waiver else "")))
strict = "--strict" in sys.argv
over_all = [r for r in rows if r[4]]
print("\n%d of %d beats are over the rule, %d of them carry a waiver"
      % (len(over_all), len(rows), sum(1 for r in over_all if r[5])))
worst = max(rows, key=lambda r: r[2])
print("worst beat: %d at %.2fs, %.0f%% empty columns" % (worst[0], worst[1], worst[2] * 100))
verdict = "FAIL" if (strict and bad) else "WARN" if bad else "PASS"
print("GATE empty-region: %s - %d unwaived beat(s) over the rule%s"
      % (verdict, bad, "" if strict else " (warning only; --strict fails the build)"))
raise SystemExit(1 if (strict and bad) else 0)
