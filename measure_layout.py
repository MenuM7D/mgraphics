"""Measure the layout the way the film will see it: the real boxes, from the live page."""
import json
import os
import signal
import sys
import time
import importlib.util

spec = importlib.util.spec_from_file_location('r', 'projects/wa_tg_sketch2/render.py')
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

HTML = os.path.abspath('projects/wa_tg_sketch2/film.html')
proc = R.launch(HTML, 1080, 1920)
try:
    c = R.CDP()
    c.cmd('Page.enable')
    c.cmd('Emulation.setDeviceMetricsOverride', width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    c.cmd('Page.navigate', url='file://' + HTML)
    time.sleep(1.2)
    c.ev('(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true', await_promise=True)
    c.ev('window.setTime(5.9)')
    out = c.ev("""(() => {
      const sec = document.querySelector('section.on');
      const r = el => { const b = el.getBoundingClientRect(); return {l:Math.round(b.left), r:Math.round(b.right), t:Math.round(b.top), b:Math.round(b.bottom)}; };
      const f = sec.querySelector('.field'), p = sec.querySelector('.ph'), s = sec.querySelector('.send');
      const cap = sec.querySelector('.cap'), head = sec.querySelector('.head');
      const cs = getComputedStyle(p);
      return JSON.stringify({
        field: r(f), placeholder: r(p), send: r(s), cap: r(cap), head: r(head),
        placeholder_inset_from_field_right: Math.round(f.getBoundingClientRect().right - p.getBoundingClientRect().right),
        placeholder_inset_from_field_left: Math.round(p.getBoundingClientRect().left - f.getBoundingClientRect().left),
        dir: cs.direction, align: cs.textAlign,
        field_dir: getComputedStyle(f).direction,
        cap_width_px: Math.round(cap.getBoundingClientRect().width),
        head_width_px: Math.round(head.getBoundingClientRect().width)
      });
    })()""")
    print(json.dumps(json.loads(out), indent=1))
finally:
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        proc.terminate()
