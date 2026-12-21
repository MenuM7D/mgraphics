#!/usr/bin/env python3
"""Every moment the film changes, numbered, with the frames either side of it.

The owner reviews the film frame by frame and finds what the gates cannot name. The point of this tool is that he
should never have to hunt: the page declares when its states change, so the build can list them, and every entry is
rendered three times - just before, at, and just after - so a state that overlaps or a glyph that clips is visible in
one pass instead of one hundred.

    python3 tools/review_frames.py --project projects/wa_tg_sketch2            # the list
    python3 tools/review_frames.py --project projects/wa_tg_sketch2 --render   # and the frames
"""
import argparse
import base64
import glob
import json
import os
import re
import signal
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEFORE, AFTER = 0.12, 0.12   # wide enough that each labelled moment brackets its change, not straddles it


def transitions(src):
    out = []
    for m in re.finditer(r'<section class="q(\d+)"([^>]*)>(.*?)</section>', src, re.S):
        beat, attrs, html = int(m.group(1)), m.group(2), m.group(3)
        a = float(re.search(r'data-a="([\d.]+)"', attrs).group(1))
        b = float(re.search(r'data-b="([\d.]+)"', attrs).group(1))
        for kind, pat in (("arrives", r'class="bub [^"]*"[^>]*data-in="([\d.]+)"'),
                          ("typing ends", r'class="typing"[^>]*data-until="([\d.]+)"'),
                          ("typed from", r'class="typed"[^>]*data-from="([\d.]+)"'),
                          ("sent", r'class="typed"[^>]*data-send="([\d.]+)"'),
                          ("tick", r'class="tick"[^>]*data-at="([\d.]+)"'),
                          ("press", r'class="send"[^>]*data-press="([\d.]+)"')):
            for v in re.findall(pat, html):
                out.append({"beat": beat, "t": round(a + float(v), 3), "what": kind})
        out.append({"beat": beat, "t": round(a, 3), "what": "beat starts"})
        out.append({"beat": beat, "t": round(b, 3), "what": "beat ends"})
    out.sort(key=lambda x: (x["t"], x["what"]))
    for i, e in enumerate(out, 1):
        e["n"] = i
        e["before"] = round(max(0.0, e["t"] - BEFORE), 3)
        e["after"] = round(e["t"] + AFTER, 3)
    return out


def render(project, entries, w=1080, h=1920):
    import importlib.util
    spec = importlib.util.spec_from_file_location("render", os.path.join(ROOT, project, "render.py"))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    html = os.path.join(ROOT, project, "film.html")
    out = os.path.join(ROOT, project, "build", "review")
    os.makedirs(out, exist_ok=True)
    proc = R.launch(html, w, h)
    try:
        c = R.CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + os.path.abspath(html))
        time.sleep(1.0)
        c.ev("(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true", await_promise=True)
        for e in entries:
            for tag, t in (("before", e["before"]), ("at", e["t"]), ("after", e["after"])):
                c.ev("window.setTime(%f)" % t)
                shot = c.cmd("Page.captureScreenshot", format="png", optimizeForSpeed=True,
                             clip={"x": 0, "y": 0, "width": w, "height": h, "scale": 1})
                name = "%03d_%06.2fs_beat%d_%s_%s.png" % (e["n"], t, e["beat"], e["what"].replace(" ", "-"), tag)
                open(os.path.join(out, name), "wb").write(base64.b64decode(shot["data"]))
    finally:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:
            proc.terminate()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--render", action="store_true")
    a = ap.parse_args()
    src = open(os.path.join(ROOT, a.project, "film.html"), encoding="utf-8").read()
    entries = transitions(src)
    if not entries:
        print("FAIL review: the page declares no transitions")
        return 1
    dst = os.path.join(ROOT, a.project, "build", "change_frames.json")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    json.dump(entries, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d change(s) written to %s" % (len(entries), os.path.relpath(dst, ROOT)))
    for e in entries:
        print("  %03d  beat %d  %6.2f s  %s" % (e["n"], e["beat"], e["t"], e["what"]))
    if a.render:
        render(a.project, entries)
        n = len(glob.glob(os.path.join(ROOT, a.project, "build", "review", "*.png")))
        print("rendered %d frame(s) into %s" % (n, os.path.join(a.project, "build", "review")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
