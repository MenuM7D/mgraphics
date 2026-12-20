import json, os, signal, time, importlib.util
spec = importlib.util.spec_from_file_location('r', 'projects/wa_tg_sketch2/render.py')
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
HTML = os.path.abspath('projects/wa_tg_sketch2/film.html')
proc = R.launch(HTML, 1080, 1920)
try:
    c = R.CDP(); c.cmd('Page.enable')
    c.cmd('Emulation.setDeviceMetricsOverride', width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    c.cmd('Page.navigate', url='file://' + HTML); time.sleep(1.2)
    c.ev('(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true', await_promise=True)
    c.ev('window.setTime(23.9)')
    out = c.ev("""(() => {
      const sec = document.querySelector('section.on');
      const srf = sec.querySelector('.surface');
      const b = el => { const r = el.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
      const vfs = Array.from(sec.querySelectorAll('.vf')).map(v => ({cls: v.className, box: b(v), cs: getComputedStyle(v).display + '/' + getComputedStyle(v).opacity}));
      return JSON.stringify({surface: b(srf), surfaceOverflow: getComputedStyle(srf).overflow, brackets: vfs});
    })()""")
    print(json.dumps(json.loads(out), indent=1))
finally:
    try: os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except Exception: proc.terminate()
