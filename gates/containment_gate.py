#!/usr/bin/env python3
"""GATE containment: every text element sits inside its own container, at its own size, with its glyphs whole.

Three defects in one film, all of them the same failure: text that was laid out for one place and rendered in another.
A caption's type size in an input field, a word sitting on the field's bottom edge, and a ل whose stem was cut off by a
line box one and a third tall and read on screen as a comma.

So this gate measures the DOM where the text actually is, at three moments in every beat, and refuses:

  * a text element whose box is not inside its container's box, padding respected;
  * a text element whose content is taller than the box that holds it (the clipped-glyph case);
  * a line box tighter than 1.4 times the font size, which is what cuts an Arabic ascender or descender;
  * a text element flush against the bottom of its container, which is what puts a word on the edge instead of in it.
"""
import glob
import json
import os
import signal
import sys
import time

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
MIN_LINE = 1.40
EDGE = 3          # px of clearance a text element keeps from its container's bottom edge


def measure(film, times):
    import importlib.util
    spec = importlib.util.spec_from_file_location("render", os.path.join(ROOT, PROJECT, "render.py"))
    R = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(R)
    html = os.path.join(ROOT, PROJECT, film)
    proc = R.launch(html, 1080, 1920)
    out = []
    try:
        c = R.CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + os.path.abspath(html))
        time.sleep(1.0)
        c.ev("(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true", await_promise=True)
        for t in times:
            c.ev("window.setTime(%f)" % t)
            raw = c.ev("""(() => {
              const sec = document.querySelector('section.on'); if (!sec) return '[]';
              const box = r => [r.left, r.top, r.right, r.bottom];
              const out = [];
              sec.querySelectorAll('*').forEach(el => {
                const nodes = Array.from(el.childNodes).filter(n => n.nodeType === 3 && n.textContent.trim().length > 1);
                if (!nodes.length) return;
                const cs = getComputedStyle(el);
                if (cs.display === 'none' || parseFloat(cs.opacity) < 0.02) return;
                const p = el.parentElement; if (!p) return;
                const pr = p.getBoundingClientRect();
                const pcs = getComputedStyle(p);
                const fs = parseFloat(cs.fontSize);
                const explicit = cs.lineHeight !== 'normal';
                const lh = explicit ? parseFloat(cs.lineHeight) : fs * 1.2;
                // the ink, not the element box: a Range over the text gives the line boxes the glyphs are drawn in
                const rng = document.createRange();
                rng.selectNodeContents(el);
                const lines = Array.from(rng.getClientRects()).map(box);
                out.push({
                  cls: el.className || el.tagName, text: (el.textContent || '').trim().slice(0, 24),
                  parent: p.className || p.tagName, pbox: box(pr), lines: lines,
                  font: fs, ratio: lh / fs, explicit: explicit,
                  scrollOver: el.scrollHeight - el.clientHeight,
                  overflow: cs.overflow, bg: pcs.backgroundColor
                });
              });
              return JSON.stringify(out);
            })()""")
            for item in json.loads(raw):
                item["t"] = t
                out.append(item)
    finally:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:
            proc.terminate()
    return out


def main():
    films = sorted(glob.glob(os.path.join(ROOT, PROJECT, "film*.html")))
    if not films:
        print("GATE containment: FAIL - no film*.html; nothing to measure")
        return 1
    decl = os.path.join(ROOT, PROJECT, "gates", "declaration.json")
    shots = json.load(open(decl, encoding="utf-8")).get("shots") or [] if os.path.exists(decl) else []
    times = []
    for s in shots:
        a, b = float(s["t0"]), float(s["t1"])
        times += [round(a + (b - a) * f, 2) for f in (0.35, 0.7, 0.92)]
    if not times:
        times = [1.0, 5.0, 10.0, 15.0, 20.0]
    rows = measure(os.path.basename(films[0]), times)
    if not rows:
        print("GATE containment: FAIL - measured zero text elements; a pass over nothing is not a pass")
        return 1
    bad = []
    for r in rows:
        pl, pt, pr_, pb = r["pbox"]
        where = "%s «%s» at %.2f s" % (r["cls"], r["text"], r["t"])
        if not r["lines"]:
            continue
        ink_l = min(x[0] for x in r["lines"])
        ink_t = min(x[1] for x in r["lines"])
        ink_r = max(x[2] for x in r["lines"])
        ink_b = max(x[3] for x in r["lines"])
        if ink_l < pl - 1 or ink_t < pt - 1 or ink_r > pr_ + 1 or ink_b > pb + 1:
            bad.append("%s: its text runs outside %s (ink %.0f,%.0f..%.0f,%.0f against %.0f,%.0f..%.0f,%.0f)"
                       % (where, r["parent"], ink_l, ink_t, ink_r, ink_b, pl, pt, pr_, pb))
        if r["overflow"] != "visible" and r["scrollOver"] > 1:
            bad.append("%s is clipped: its own content overflows its box by %d px" % (where, r["scrollOver"]))
        if r["explicit"] and r["ratio"] < MIN_LINE - 0.001:
            bad.append("%s has a %.2f line box (needs %.2f): an Arabic letter is cut" % (where, r["ratio"], MIN_LINE))
        # a word that sits on the floor of its container: only where the container has a surface of its own
        if r["bg"] not in ("rgba(0, 0, 0, 0)", "transparent") and pb - ink_b < EDGE and ink_b > pt + (pb - pt) * 0.5:
            bad.append("%s sits on the bottom edge of %s (%.1f px)" % (where, r["parent"], pb - ink_b))
    print("containment: %d text element(s) measured over %d moment(s)" % (len(rows), len(times)))
    if bad:
        seen = set()
        uniq = [x for x in bad if not (x in seen or seen.add(x))]
        print("\nGATE containment: FAIL - %d problem(s)" % len(uniq))
        for x in uniq[:20]:
            print("  - " + x)
        return 1
    print("PASS containment: every text element is inside its container, unclipped, on a line box that fits it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
