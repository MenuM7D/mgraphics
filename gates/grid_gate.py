"""GATE grid: are the boxes on the column grid and the baseline, and are the type sizes on the channel scale.

Warning-level for now (`--strict` makes it fail): the tokens in layout.json and style.json are still the film's own
rows, not the measured system sheet, so a beat that misses the grid is information, not yet a defect.

Reads real boxes out of the rendered DOM (gates/grid_measure.mjs) at 70% of each beat, so an entry tween has run and
the box is where the viewer sees it. Nothing here reads CSS text.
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
PROJECT = _project.path()

sys.path.insert(0, os.path.join(ROOT, "engine"))
import layout as lay_mod  # noqa: E402

TOL = 1.0
pdir, lay, style = lay_mod.load(PROJECT)
comp = os.path.join(pdir, "build", "hf", "compositions")
timeline = json.loads((pdir / "build" / "timeline.json").read_text(encoding="utf-8"))
cw = lay_mod.col_width(lay)
base = lay["baseline_px"]
frame_w = lay["frame"]["w"]
edges = [lay["safe"]["left"] + k * (cw + lay["columns"]["gutter"]) for k in range(lay["columns"]["count"] + 1)]
tokens = {v for v in (lay_mod.type_px(style, r) for r in ("hero", "small", "latin", "caption")) if v}

jobs = []
for i, dur in enumerate(timeline["durs"], start=1):
    jobs.append({"scene": "scene-%02d.html" % i, "time": round(timeline["starts"][i - 1] - timeline["starts"][0]
                                                              + 0.7 * dur, 2)})
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
    json.dump(jobs, fh)
    jobfile = fh.name
res = subprocess.run(["node", os.path.join(HERE, "grid_measure.mjs"), comp, jobfile],
                     capture_output=True, text=True)
os.unlink(jobfile)
if res.returncode != 0:
    print("GATE grid: FAIL - measurement failed\n" + res.stderr[-800:])
    raise SystemExit(1)
data = json.loads(res.stdout)


def near(v, targets, tol=TOL):
    return any(abs(v - t) <= tol for t in targets)


total = on = 0
off_boxes = []
size_bad = []
print("beat  boxes  on-grid  worst offender")
for row in data:
    beat = int(row["scene"].split("-")[1].split(".")[0])
    b_on = 0
    worst = None
    for b in row["boxes"]:
        placed = b["sel"].startswith("#") and not (b["w"] >= frame_w - 0.5 and b["h"] >= lay["frame"]["h"] - 0.5)
        if not placed:
            # only a placed block sits on the grid; text flows inside its block and is checked against the type scale
            if b.get("text") and tokens and not near(b["font"], tokens, 0.5):
                size_bad.append((beat, b["sel"], b["font"], b["text"]))
            continue
        total += 1
        dx = min(abs(b["x"] - e) for e in edges) if b["x"] < frame_w else 0
        dr = min(abs(b["x"] + b["w"] - e) for e in edges)
        dy = abs(b["y"] / base - round(b["y"] / base)) * base
        ok = dx <= TOL and dr <= TOL and dy <= TOL
        if ok:
            b_on += 1
            on += 1
        else:
            off_boxes.append((beat, b["sel"], dx, dr, dy))
            score = max(dx, dr, dy)
            if worst is None or score > worst[1]:
                worst = (b["sel"], score, dx, dr, dy)
        if b.get("text") and tokens and not near(b["font"], tokens, 0.5):
            size_bad.append((beat, b["sel"], b["font"], b["text"]))
    print("%-5d %-6d %-8d %s" % (beat, len(row["boxes"]), b_on,
                                 "-" if not worst else "%s off by %.0fpx (l %.0f / r %.0f / y %.0f)"
                                 % (worst[0], worst[1], worst[2], worst[3], worst[4])))

print("\n%d of %d boxes sit on the grid (columns of %gpx, baseline %dpx)"
      % (on, total, cw, base))
if size_bad:
    seen = {}
    for beat, sel, font, text in size_bad:
        seen.setdefault((round(font), text[:16]), []).append(beat)
    print("%d text boxes use a size that is not a style.json token %s:"
          % (len(size_bad), sorted(int(t) for t in tokens)))
    for (font, text), beats in sorted(seen.items())[:12]:
        print("   %3dpx  x%-2d  %s" % (font, len(beats), text))
strict = "--strict" in sys.argv
verdict = "PASS" if not off_boxes and not size_bad else ("FAIL" if strict else "WARN")
print("\nGATE grid: %s - %d box(es) off the grid, %d text box(es) off the type scale%s"
      % (verdict, len(off_boxes), len(size_bad), " (warning only; --strict fails the build)" if not strict else ""))
raise SystemExit(1 if (strict and (off_boxes or size_bad)) else 0)
