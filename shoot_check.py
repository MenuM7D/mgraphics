"""A visual check of the page at a few times: not a delivery render, writes no provenance, commits nothing."""
import base64
import os
import signal
import sys
import time

sys.path.insert(0, 'projects/wa_tg_sketch2')
import importlib.util

spec = importlib.util.spec_from_file_location('r', 'projects/wa_tg_sketch2/render.py')
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

HTML = os.path.abspath('projects/wa_tg_sketch2/film.html')
TIMES = [1.60, 8.90, 11.20, 12.60, 15.20]
OUT = '/downloads/sk2'
os.makedirs(OUT, exist_ok=True)

proc = R.launch(HTML, 1080, 1920)
try:
    c = R.CDP()
    c.cmd('Page.enable')
    c.cmd('Emulation.setDeviceMetricsOverride', width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    c.cmd('Page.navigate', url='file://' + HTML)
    time.sleep(1.2)
    c.ev('(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true', await_promise=True)
    for t in TIMES:
        c.ev('window.setTime(%.3f)' % t)
        shot = c.cmd('Page.captureScreenshot', format='png', clip={'x': 0, 'y': 0, 'width': 1080, 'height': 1920, 'scale': 1})
        p = os.path.join(OUT, 'sk2_%05.2f.png' % t)
        open(p, 'wb').write(base64.b64decode(shot['data']))
        print('wrote', p)
finally:
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception:
        proc.terminate()
