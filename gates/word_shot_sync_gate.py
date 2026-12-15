#!/usr/bin/env python3
"""GATE word and shot sync: the caption and the shot land on the word, measured on the delivered film.

The reference film settles the number. Its captions were measured against its own take and every caption swap landed
inside one frame of the acoustic model (the signed lags read 0, -20, -20, -20, -15, -15, -15, +5 ms). A rendered film
can only be as exact as its own frame interval, so the bar is

    tolerance = 20 ms (the reference's measured lag, one model frame) + one frame of the delivered film

Two things are checked, both read out of the pixels:

  1. the caption lands on its word - for every caption line, the nearest change in the caption band must fall within
     the tolerance of the line's first measured word;
  2. the shot lands on its word - for every element the build declares (data-t in film.html), the nearest change in
     the scene band must fall within the tolerance of that declared time. data-t is only ever the name of the thing
     that was supposed to move: the evidence is the picture.

A failure names the offset it measured and its sign (+250 ms late, -250 ms early), because a gate that only says
"does not change within the tolerance" cannot show which way the film drifted.

A directory with no alignment.json is not a delivered film and is skipped by name; a film with no mp4 has nothing to
measure. Neither is a pass.

    python3 gates/word_shot_sync_gate.py --project projects/gpt63_astra
"""
import array
import glob
import json
import os
import re
import subprocess
import sys

import _project

PROJECT = _project.path()
W, H, FPS = 64, 114, 50
CAPTION_BAND = (0.70, 0.79)
SCENE_BAND = (0.22, 0.62)
REFERENCE_LAG_MS = 20.0
# The reference film's own declared elements land on their moment with |lag| = 20 ms at the median, 40 at p90, 55 at
# p95 and 75 at the worst of its 44. A delivered film is held to that worst: the bar is the reference, not a number
# that happens to suit one film.
SCENE_TOL_MS = 75.0
# Measured on the reference film itself (gemini_transcribe_synced_v8), 4191 sampled frames: on the frames that are not
# a change the caption band reads 0.00 at the median and 0.08 at p90, while a caption swap reads 0.58 at p10 and 0.90 at
# the median of its 199 caption changes. The floor is six times that background, so it sits well under the quietest real
# swap and far above the noise. It is not three times: the negative case showed a 250 ms-late line slipping through on a
# 0.35 background change that fell inside the tolerance window, and the reference's own quietest swap still reads 0.58. The scene band carries the whole composition and never rests (p90 0.59 even away from an onset), so its floor
# is the reference's own median change, not a multiple of it.
CAPTION_FLOOR = 0.50
SCENE_FLOOR = 0.10
# A word of type is small: a 130x44 leaf changing from nothing to visible moves the whole scene band by 0.005, which no
# entrance can lift over the band floor. So a declared element that cannot be seen at band scale is measured where it
# lives instead - inside its own box, read from the page that declares it - and the floor there is what a word arriving
# in its own box changes. Calibrated on the reference film with the same boxes: see ELEMENT_FLOOR below.
ELEMENT_FLOOR = 0.05
# When nothing changes inside the tolerance the failure has to say how far off the film is, and in which direction:
# "does not change within 57 ms" cannot tell a film that is 250 ms late from one that is 250 ms early. So a failed
# moment is searched again over a span wide enough to hold any plausible drift, and the signed offset it finds is what
# the report names. The pass test is still the tolerance window alone.
DIAG_SPAN_S = 0.60


def frame_rate(mp4):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate", "-of", "csv=p=0", mp4], capture_output=True, text=True)
    parts = (r.stdout.strip().split("/") + ["1"])[:2]
    try:
        return float(parts[0]) / float(parts[1] or 1)
    except (ValueError, ZeroDivisionError):
        return 60.0


def bands(mp4):
    cmd = ["ffmpeg", "-v", "error", "-i", mp4, "-vf", "fps=%d,scale=%d:%d,format=gray" % (FPS, W, H),
           "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = W * H
    cy0, cy1 = int(CAPTION_BAND[0] * H), int(CAPTION_BAND[1] * H)
    sy0, sy1 = int(SCENE_BAND[0] * H), int(SCENE_BAND[1] * H)
    prev, cap, scn = None, [], []
    while True:
        buf = p.stdout.read(n)
        if len(buf) < n:
            break
        cur = array.array("h", bytes(2 * n))
        for i in range(n):
            cur[i] = buf[i]
        if prev is not None:
            c = s = 0
            for y in range(H):
                if cy0 <= y < cy1 or sy0 <= y < sy1:
                    base = y * W
                    for x in range(W):
                        d = abs(cur[base + x] - prev[base + x])
                        if cy0 <= y < cy1:
                            c += d
                        else:
                            s += d
            cap.append(c / float((cy1 - cy0) * W))
            scn.append(s / float((sy1 - sy0) * W))
        prev = cur
    p.wait()
    return cap, scn


def onsets(sig, floor=0.5, thin=0.30):
    """local maxima above a floor: the moments the band actually changed, used to measure a film against itself"""
    out = []
    for i in range(1, len(sig) - 1):
        if sig[i] >= floor and sig[i] >= sig[i - 1] and sig[i] >= sig[i + 1]:
            t = i / float(FPS)
            if not out or t - out[-1] >= thin:
                out.append(t)
    return out


def near(sig, at, span_s):
    """the strongest change over a wider span, so a failure can name the offset it actually measured"""
    i0 = max(0, int((at - span_s) * FPS))
    i1 = min(len(sig) - 1, int((at + span_s) * FPS))
    if i1 <= i0:
        return 0.0, at
    best = max(range(i0, i1 + 1), key=lambda k: sig[k])
    return sig[best], best / float(FPS)


def caption_lines(project, alignment):
    path = os.path.join(project, "caption_chunks.json")
    if os.path.exists(path):
        d = json.load(open(path, encoding="utf-8"))
        items = d if isinstance(d, list) else (d.get("chunks") or d.get("lines") or [])
        if items and "start" in items[0]:
            return [(float(c["start"]), c.get("text", "")) for c in items]
    return [(min(w["s"] for w in ln["words"]), ln.get("text", "")) for ln in alignment.get("lines", [])
            if ln.get("words")]


def element_boxes(html, times=None):
    """where each declared element sits on the frame, read from the page at its own declared moment"""
    import json as _json
    import shutil as _sh
    import signal as _sig
    import time as _time
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                    "projects", "gpt63_astra"))
    import render as R
    html = os.path.abspath(html)
    proc = R.launch(html, 1080, 1920)
    out = {}
    try:
        c = R.CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + html)
        _time.sleep(1.0)
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        env = os.path.join(os.path.dirname(html), "env.json")
        if os.path.exists(env):
            c.ev("window.__ENV = " + open(env).read())
        c.ev("(window.__boot? window.__boot() : Promise.resolve()).then(()=>{window.__ready=true})", await_promise=True)
        for _ in range(100):
            if c.ev("window.__ready === true"):
                break
            _time.sleep(0.1)
        # one seek per element, with a frame in between: a page measured in one synchronous sweep lays out only the
        # beat it happens to be showing, which is why the first attempt found five elements instead of ninety-five
        wanted = times if times else sorted(set(float(x) for x in re.findall(r'data-t=\\?"([0-9.]+)',
                                                                           open(html, encoding="utf-8").read())))
        for t in wanted:
            c.ev("window.setTime && setTime(%.5f)" % (t + 0.30))
            _time.sleep(0.05)
            box = _json.loads(c.ev(r"""(function(t){
              var hit=null;
              document.querySelectorAll('[data-t]').forEach(function(e){
                if(hit) return;
                if(Math.abs(parseFloat(e.dataset.t||'0')-t)<0.002){
                  var r=e.getBoundingClientRect();
                  if(r.width>4&&r.height>4) hit=[Math.round(r.x),Math.round(r.y),Math.round(r.width),Math.round(r.height)];
                }
              });
              return JSON.stringify(hit);
            })(%.5f)""" % t) or "null")
            if box:
                out[round(float(t), 3)] = box
    finally:
        try:
            os.killpg(proc.pid, _sig.SIGTERM)
            proc.wait(timeout=4)
        except Exception:
            pass
        _sh.rmtree("/tmp/chrome-prof-%d" % os.getpid(), ignore_errors=True)
    return out


def box_change(mp4, at, box, span=0.075):
    """the strongest change inside one element's own box, sampled like the band"""
    x, y, w, h = box
    x = max(0, x - 8); y = max(0, y - 8)
    w = min(1080 - x, w + 16); h = min(1920 - y, h + 16)
    t0 = max(0.0, at - span)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % t0, "-t", "%.3f" % (2 * span + 0.2), "-i", mp4,
                        "-vf", "fps=%d,crop=%d:%d:%d:%d,scale=48:48,format=gray" % (FPS, w, h, x, y),
                        "-f", "rawvideo", "-"], capture_output=True)
    n = 48 * 48
    data = r.stdout
    frames = [data[i:i + n] for i in range(0, len(data) - n + 1, n)]
    best, when = 0.0, at
    for k in range(1, len(frames)):
        d = sum(abs(frames[k][i] - frames[k - 1][i]) for i in range(n)) / float(n)
        if d > best:
            best, when = d, t0 + k / float(FPS)
    return best, when


def main():
    align = os.path.join(PROJECT, "alignment.json")
    if not os.path.exists(align):
        print("SKIP word-shot-sync: %s is not a delivered film (no alignment.json)" % os.path.relpath(PROJECT))
        return 77
    mp4s = sorted(glob.glob(os.path.join(PROJECT, "*.mp4"))) + sorted(glob.glob(os.path.join(PROJECT, "out", "*.mp4")))
    if not mp4s:
        print("SKIP word-shot-sync: no mp4 in %s - there is no delivered picture to measure" % os.path.relpath(PROJECT))
        return 77
    mp4 = max(mp4s, key=os.path.getmtime)
    fps = frame_rate(mp4)
    # the tolerance is the reference's own measured lag, plus one frame of the delivered film, plus one interval of the
    # sampling grid: the band is read at FPS, so a real change can land up to half a sample either side of where it
    # happened, and a gate that ignores its own sampling error fails a film that is in sync
    tol = (REFERENCE_LAG_MS + 1000.0 / fps + 1000.0 / FPS) / 1000.0
    scene_tol = max(tol, SCENE_TOL_MS / 1000.0)
    alignment = json.load(open(align, encoding="utf-8"))
    lines = caption_lines(PROJECT, alignment)
    if not lines:
        print("FAIL word-shot-sync: alignment.json has no measured words")
        return 1
    cap, scn = bands(mp4)
    if len(cap) < FPS * 5:
        print("FAIL word-shot-sync: %d frame pairs decoded from %s" % (len(cap), os.path.basename(mp4)))
        return 1
    def peak(sig, at, tol_s):
        """the change that belongs to this moment.

        The strongest change in the window is not always the element's own: a neighbour's tail can peak four samples
        before the word and out-shout it, which reads as "-80 ms early" on four elements that are in fact on time. So
        the arrival window is looked at first (+-40 ms): a change there that carries at least half of the window's
        strongest change is the element's own, and it is what the test uses."""
        i0 = max(0, int((at - tol_s) * FPS))
        i1 = min(len(sig) - 1, int((at + tol_s) * FPS))
        if i1 <= i0:
            return 0.0, at
        best = max(range(i0, i1 + 1), key=lambda k: sig[k])
        j0 = max(0, int((at - 0.040) * FPS))
        j1 = min(len(sig) - 1, int((at + 0.040) * FPS))
        if j1 > j0:
            near_best = max(range(j0, j1 + 1), key=lambda k: sig[k])
            if sig[near_best] >= 0.5 * sig[best]:
                return sig[near_best], near_best / float(FPS)
        return sig[best], best / float(FPS)

    print("measured on %s: %d frames at %d fps, tolerance %.0f ms (%.0f ms reference lag + one %.0f fps frame + one "
          "%d fps sample)" % (os.path.basename(mp4), len(cap), FPS, tol * 1000, REFERENCE_LAG_MS, fps, FPS))
    print("  caption band %d%%-%d%% (floor %.1f)   scene band %d%%-%d%% (floor %.1f)"
          % (CAPTION_BAND[0] * 100, CAPTION_BAND[1] * 100, CAPTION_FLOOR,
             SCENE_BAND[0] * 100, SCENE_BAND[1] * 100, SCENE_FLOOR))

    fails = []
    for start, text in lines:
        got, when = peak(cap, start, tol)
        if got < CAPTION_FLOOR:
            far, at_far = near(cap, start, DIAG_SPAN_S)
            if far >= CAPTION_FLOOR:
                lag = (at_far - start) * 1000
                fails.append("caption %r starts at %.2f s, the caption band changes at %.2f s: %+.0f ms %s, "
                             "outside the %.0f ms tolerance"
                             % (text[:32], start, at_far, lag, "late" if lag > 0 else "early", tol * 1000))
            else:
                fails.append("caption %r starts at %.2f s and the caption band does not change within %.0f ms "
                             "(strongest change %.2f at %.2f s)" % (text[:32], start, tol * 1000, got, when))
        else:
            lag = (when - start) * 1000
            if abs(lag) > tol * 1000 + 0.5:
                fails.append("caption %r starts at %.2f s, the picture changes at %.2f s: %+.0f ms %s"
                             % (text[:32], start, when, lag, "late" if lag > 0 else "early"))
    boxes = {}
    if "--html" in sys.argv:
        import json as _json
        boxes = element_boxes(os.path.join(PROJECT, "film.html"))
    page = os.path.join(PROJECT, "film.html")
    declared = []
    if os.path.exists(page):
        declared = sorted(set(float(x) for x in re.findall(r'data-t=\\?"([0-9.]+)', open(page, encoding="utf-8").read())))
    off = 0
    for t in declared:
        got, when = peak(scn, t, scene_tol)
        if got < SCENE_FLOOR and t in boxes:
            # too small to move the scene band: measure the change where the element lives. Box-first for every element
            # was tried and is worse - the box peaks on the tail of the entrance (18 failures against 5), because the
            # translate settles over 0.34 s after the word. The band sees the arrival; the box sees a small element.
            local, at_local = box_change(mp4, t, boxes[t])
            if local >= ELEMENT_FLOOR:
                lag = (at_local - t) * 1000
                if abs(lag) > scene_tol * 1000 + 0.5:
                    off += 1
                    if off <= 6:
                        fails.append("element declared at %.2f s, its own box changes at %.2f s: %+.0f ms %s"
                                     % (t, at_local, lag, "late" if lag > 0 else "early"))
                continue
        if got < SCENE_FLOOR:
            off += 1
            far, at_far = near(scn, t, DIAG_SPAN_S)
            if off <= 6:
                if far >= SCENE_FLOOR:
                    lag = (at_far - t) * 1000
                    fails.append("element declared at %.2f s, the picture changes at %.2f s: %+.0f ms %s, outside "
                                 "the %.0f ms tolerance" % (t, at_far, lag, "late" if lag > 0 else "early",
                                                             scene_tol * 1000))
                else:
                    fails.append("element declared at %.2f s never changes the picture within %.0f ms "
                                 "(strongest %.2f)" % (t, tol * 1000, got))
        else:
            lag = (when - t) * 1000
            if abs(lag) > scene_tol * 1000 + 0.5:
                off += 1
                if off <= 6:
                    fails.append("element declared at %.2f s, the picture changes at %.2f s: %+.0f ms %s"
                                 % (t, when, lag, "late" if lag > 0 else "early"))
    if off > 6:
        fails.append("... and %d more declared elements are off their own moment" % (off - 6))
    print("  caption lines %d, declared elements %d" % (len(lines), len(declared)))
    if fails:
        for f in fails[:12]:
            print("FAIL word-shot-sync: " + f)
        return 1
    print("PASS word-shot-sync: every caption line and every declared element lands on its measured word within %.0f ms"
          % (tol * 1000))
    return 0


if __name__ == "__main__":
    sys.exit(main())
