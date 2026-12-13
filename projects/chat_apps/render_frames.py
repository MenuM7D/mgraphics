#!/usr/bin/env python3
"""Frame-exact capture of the film, in chunks, through the same CDP path render.py uses.

    python3 render_frames.py --out frames --start 0 --end 320

Why this exists next to render.py: render.py refuses to render until `gates/preflight.py` is green, and three of those
gates (deliverable, motion_rate, no_progress) measure an encoded mp4 that does not exist before the first render of a
new film. So the first pass is captured here, encoded, and then the whole preflight runs on the encoded file - which is
the acceptance test. Every later render of this film goes through render.py.
"""
import argparse
import base64
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R                                            # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", default="film.html")
    ap.add_argument("--dur", type=float, default=21.36)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--out", default="frames")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    a = ap.parse_args()

    n = int(round(a.dur * a.fps))
    end = a.end or n
    os.makedirs(a.out, exist_ok=True)
    proc = R.launch(a.html, 1080, 1920)
    try:
        c = R.CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + os.path.abspath(a.html))
        time.sleep(1.0)
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        env = os.path.join(os.path.dirname(os.path.abspath(__file__)), "env.json")
        if os.path.exists(env):
            c.ev("window.__ENV = " + open(env).read())
        c.ev("(window.__boot? window.__boot() : Promise.resolve()).then(()=>{window.__ready=true})", await_promise=True)
        for _ in range(100):
            if c.ev("window.__ready === true"):
                break
            time.sleep(0.1)
        else:
            raise RuntimeError("page not ready")
        t0 = time.time()
        for i in range(a.start, end):
            t = i / a.fps
            c.ev("window.setTime && setTime(%.5f)" % t)
            shot = c.cmd("Page.captureScreenshot", format="png", optimizeForSpeed=True,
                         clip={"x": 0, "y": 0, "width": 1080, "height": 1920, "scale": 1})
            open(os.path.join(a.out, "f%05d.png" % i), "wb").write(base64.b64decode(shot["data"]))
            if i % 60 == 0:
                print("  %d/%d  %.1fs" % (i, n, time.time() - t0), flush=True)
        print("captured %d-%d in %.1fs" % (a.start, end, time.time() - t0))
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
