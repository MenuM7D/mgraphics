"""Layer-bounds gate: the card sits on its band, nothing inside it escapes,
gaps stay clear, and the card is not mostly empty."""
import json, subprocess, sys, tempfile, pathlib

COMP = pathlib.Path("projects/pilot_20s/build/hf/compositions")
H = 1920.0
CARD_TOP, CARD_H = 0.22 * H, 0.48 * H
INSIDE = ("div.voice", "div.say", "div.link", "div.play", "div.wave", "div.bar", "div.shot")
GAPS = (("#chip", "#headline", 24.0), ("#headline", "#content", 40.0), ("#content", "#caption", 40.0))

def measure(scene, t):
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump([{"scene": scene, "time": t}], f); f.close()
    out = subprocess.run(["node", "gates/grid_measure.mjs", str(COMP), f.name],
                         capture_output=True, text=True)
    return {b["sel"]: b for b in json.loads(out.stdout)[0]["boxes"]}

fails = []
for scene in ("scene-01.html", "scene-02.html", "scene-03.html", "scene-04.html"):
    b = measure(scene, 2.80)
    c = b["#content"]
    if abs(c["y"] - CARD_TOP) > 1.0 or abs(c["h"] - CARD_H) > 1.0:
        fails.append("%s card at %.1f h%.1f, band is %.1f h%.1f" % (scene, c["y"], c["h"], CARD_TOP, CARD_H))
    for sel in INSIDE:
        if sel not in b: continue
        v = b[sel]
        if v["x"] < c["x"] - 0.5 or v["x"] + v["w"] > c["x"] + c["w"] + 0.5 or v["y"] < c["y"] - 0.5 or v["y"] + v["h"] > c["y"] + c["h"] + 0.5:
            fails.append("%s %s escapes the card: %.1f,%.1f %.1fx%.1f" % (scene, sel, v["x"], v["y"], v["w"], v["h"]))
    for a, z, need in GAPS:
        gap = b[z]["y"] - (b[a]["y"] + b[a]["h"])
        if gap < need - 0.5:
            fails.append("%s gap %s->%s is %.1f, needs %.0f" % (scene, a, z, gap, need))
    tops = [b[s] for s in ("div.voice", "div.say", "div.link", "div.shot") if s in b]
    y0, y1 = min(v["y"] for v in tops), max(v["y"] + v["h"] for v in tops)
    dead = 1 - (y1 - y0) / c["h"]
    if dead >= 0.25:
        fails.append("%s dead space inside the card is %.0f%%" % (scene, dead * 100))
    print("%s card %.1f..%.1f  dead %.0f%%  gaps %.0f/%.0f/%.0f" % (
        scene, c["y"], c["y"] + c["h"], dead * 100,
        b["#headline"]["y"] - (b["#chip"]["y"] + b["#chip"]["h"]),
        c["y"] - (b["#headline"]["y"] + b["#headline"]["h"]),
        b["#caption"]["y"] - (c["y"] + c["h"])))

for f in fails: print("FAIL", f)
print("card_bounds:", "FAIL %d" % len(fails) if fails else "PASS")
sys.exit(1 if fails else 0)
