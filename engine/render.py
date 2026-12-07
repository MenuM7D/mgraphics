"""Headless-Chrome frame renderer. Worker: python -m engine.render BUILD_DIR A B STEP OUT_DIR
Renders frames A..B-1 (every STEP-th) of BUILD_DIR/video.html to OUT_DIR/fNNNNN.jpg by calling window.draw(T).
Identical consecutive frames (same DOM signature) are copied instead of re-captured. Existing frames are skipped (resume)."""
import base64, hashlib, json, os, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

def worker(build, a, b, step, out):
    import websocket
    build = Path(build).resolve(); out = Path(out); out.mkdir(parents=True, exist_ok=True)
    tl = json.loads((build / 'timeline.json').read_text()); FPS = tl['fps']
    port = 9300 + (os.getpid() % 600)
    prof = build / f'.chrome{port}'
    p = subprocess.Popen(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                          f'--remote-debugging-port={port}', f'--user-data-dir={prof}', '--allow-file-access-from-files',
                          '--force-device-scale-factor=1', 'about:blank'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    tabs = None
    for _ in range(60):
        try: tabs = json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json')); break
        except Exception: time.sleep(0.3)
    ws = websocket.create_connection([t for t in tabs if t['type'] == 'page'][0]['webSocketDebuggerUrl'], max_size=None)
    mid = [0]
    def call(m, **pr):
        mid[0] += 1; ws.send(json.dumps({'id': mid[0], 'method': m, 'params': pr}))
        while True:
            r = json.loads(ws.recv())
            if r.get('id') == mid[0]: return r
    call('Emulation.setDeviceMetricsOverride', width=1080, height=1920, deviceScaleFactor=1, mobile=False)
    call('Page.navigate', url=(build / 'video.html').as_uri()); time.sleep(2.5)
    # wait for every preloaded face patch (the pose set grows, so a fixed sleep is not enough)
    call('Runtime.evaluate', expression="Promise.all((typeof _FPRE!=='undefined'?_FPRE:[]).map(i=>i.decode().catch(()=>0))).then(()=>1)", awaitPromise=True, returnByValue=True)
    last = lastfile = None
    for f in range(a, b, step):
        fn = out / f'f{f:05d}.jpg'
        if fn.exists() and fn.stat().st_size > 1000: continue
        r = call('Runtime.evaluate', expression=f'draw({f / FPS});document.getElementById("root").innerHTML.length+":"+document.getElementById("root").innerHTML.split("").reduce((h,c)=>(h*31+c.charCodeAt(0))|0,7)', returnByValue=True)
        if 'result' not in r or 'value' not in r['result']['result']:
            print('ERR', r, flush=True); break
        sig = r['result']['result']['value']
        if sig == last and lastfile: shutil.copyfile(lastfile, fn)
        else:
            s = call('Page.captureScreenshot', format='jpeg', quality=92)
            fn.write_bytes(base64.b64decode(s['result']['data'])); last = sig; lastfile = fn
    p.terminate(); shutil.rmtree(prof, ignore_errors=True)
    print('done', a, b, flush=True)

if __name__ == '__main__':
    a = sys.argv
    worker(a[1], int(a[2]), int(a[3]), int(a[4]), a[5])

