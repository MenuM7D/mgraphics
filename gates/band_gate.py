"""GATE band: every placed box sits inside the band the sheet gives it, inside the safe area, and on the type scale.

The reference reel is built on horizontal bands with fixed percentages, not a column grid (settled 2026-12-09), so a
beat is right when each element stays inside its own band. Reads real boxes out of the rendered DOM at 70% of each
beat (gates/grid_measure.mjs); nothing here reads CSS text. `--strict` fails the build.
"""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "engine"))
import _project, layout as lay_mod
PROJECT = _project.path()
pdir, lay, style = lay_mod.load(PROJECT)
comp = os.path.join(pdir, "build", "hf", "compositions")
tl = json.loads((pdir / "build" / "timeline.json").read_text(encoding="utf-8"))
TOL = 1.5
slots = lay["slots"]
sizes = {lay_mod.type_px(style, r) for r in ("hero", "small", "latin", "caption", "chip") if lay_mod.type_px(style, r)}
jobs = [{"scene": "scene-%02d.html" % i, "time": round(0.7 * d, 2)}
        for i, d in enumerate(tl["durs"], start=1)]
with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
    json.dump(jobs, fh); jobfile = fh.name
res = subprocess.run(["node", os.path.join(HERE, "grid_measure.mjs"), comp, jobfile], capture_output=True, text=True)
os.unlink(jobfile)
if res.returncode != 0:
    print("GATE band: FAIL - measurement failed\n" + res.stderr[-600:]); raise SystemExit(1)
data = json.loads(res.stdout)
bad = 0; checked = 0; size_bad = []
print("beat  element        band            inside  size")
for row in data:
    beat = int(row["scene"].split("-")[1].split(".")[0])
    place = (lay.get("beats", {}).get(str(beat), {}) or {}).get("place", {})
    for b in row["boxes"]:
        sel = b["sel"]
        if not sel.startswith("#") or sel in ("#root", "#headline span"):
            continue
        slot = slots.get(place.get(sel.lstrip("#"), sel.lstrip("#")))
        if not slot:
            continue
        checked += 1
        x0, x1 = b["x"], b["x"] + b["w"]; y0, y1 = b["y"], b["y"] + b["h"]
        sx0 = slot["px_left"]; sx1 = slot["px_right"]
        y_hi = slot["px_top"] + slot["px_h"] + TOL if slot.get("px_h") else 1e9
        inside = (x0 >= sx0 - TOL and x1 <= sx1 + TOL and y0 >= slot["px_top"] - TOL and y1 <= y_hi)
        fs = b.get("font") or 0
        ok_size = not b.get("text") or not sizes or any(abs(fs - t) <= 0.6 for t in sizes)
        if not ok_size: size_bad.append((beat, sel, fs, b.get("text")))
        if not inside: bad += 1
        print("%-5d %-14s %-15s %-7s %s" % (beat, sel, slot.get("note", "")[:15] or "slot",
              "yes" if inside else "NO", int(fs) if fs else "-"))
print("\n%d placed boxes checked, %d outside their band, %d off the type scale %s"
      % (checked, bad, len(size_bad), sorted(int(s) for s in sizes)))
strict = "--strict" in sys.argv
print("GATE band: %s" % ("FAIL" if (strict and (bad or size_bad)) else ("WARN" if (bad or size_bad) else "PASS")))
raise SystemExit(1 if (strict and (bad or size_bad)) else 0)
