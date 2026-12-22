#!/usr/bin/env python3
"""Render the film in order, resuming from disk. Chrome is restarted every BATCH frames: one long-lived page
degrades to under a frame a second, a fresh one holds three."""
import base64, glob, os, re, sys, time, importlib.util, signal
spec = importlib.util.spec_from_file_location("r", "/tmp/mgr/projects/muse/render.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
P = "/tmp/mgr/projects/muse"; OUT = os.environ.get("OUT_DIR") or (P + "/frames"); os.makedirs(OUT, exist_ok=True)
TOTAL = int(round(97.28 * 60)); BATCH = 90; QUAL = int(os.environ.get("JQ", "94"))
budget = float(sys.argv[1]) if len(sys.argv) > 1 else 100.0
t0 = time.time(); made = 0

def next_index():
    """the first frame missing from disk, so a hole anywhere is filled before moving on"""
    i = 0
    while os.path.exists(os.path.join(OUT, "j%05d.jpg" % i)):
        i += 1
    return i

while time.time() - t0 < budget:
    nxt = next_index()
    if nxt >= TOTAL: break
    end = min(nxt + BATCH, TOTAL)
    proc = r.launch(P + "/film.html", 1080, 1920)
    try:
        c = r.CDP(); c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + P + "/film.html"); time.sleep(0.8)
        c.ev("(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true", await_promise=True)
        for i in range(nxt, end):
            if time.time() - t0 > budget: break
            c.ev("window.setTime(%f)" % (i / 60.0))
            shot = c.cmd("Page.captureScreenshot", format="jpeg", quality=QUAL,
                         clip={"x":0,"y":0,"width":1080,"height":1920,"scale":1})
            open(os.path.join(OUT, "j%05d.jpg" % i), "wb").write(base64.b64decode(shot["data"]))
            made += 1
    finally:
        try: os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception: proc.terminate()
print("rendered %d frames in %.0fs; %d/%d done" % (made, time.time()-t0, next_index(), TOTAL))
