#!/usr/bin/env python3
"""Capture stills at given times from film.html through Chrome (same CDP path as render.py, no preflight)."""
import base64, json, os, sys, time, urllib.request, importlib.util
spec = importlib.util.spec_from_file_location("r", "/tmp/mgr/projects/muse/render.py")
r = importlib.util.module_from_spec(spec); spec.loader.exec_module(r)
P = "/tmp/mgr/projects/muse"
times = [float(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [0.5]
out = P + "/build/stills"; os.makedirs(out, exist_ok=True)
proc = r.launch(P + "/film.html", 1080, 1920)
try:
    c = r.CDP(); c.cmd("Page.enable")
    c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    c.cmd("Page.navigate", url="file://" + P + "/film.html")
    time.sleep(1.2)
    c.ev("(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true", await_promise=True)
    for t in times:
        c.ev("window.setTime(%f)" % t)
        shot = c.cmd("Page.captureScreenshot", format="png", clip={"x":0,"y":0,"width":1080,"height":1920,"scale":1})
        open("%s/s%06.2f.png" % (out, t), "wb").write(base64.b64decode(shot["data"]))
        print("still", t)
finally:
    try:
        import signal; os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception: proc.terminate()
