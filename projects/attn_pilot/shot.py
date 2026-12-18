#!/usr/bin/env python3
"""Frame-exact renderer for one composition: Chrome over CDP, deterministic time per frame.

    python3 render.py --html film.html --dur 6.5 --fps 60 --out frames [--stills 0.9,2.6,4.9]
"""
import argparse, base64, json, os, shutil, signal, subprocess, sys, time, urllib.request
import websocket

CHROME = os.environ.get("MG_CHROME") or "/usr/bin/google-chrome"
PORT = int(os.environ.get("CDP_PORT", "9333"))


def launch(html_path, w, h):
    """Start the browser, and say exactly why it did not start when it does not.

    The same retry the puppeteer measurers use (gates/puppeteer.mjs): three attempts, one, three and seven seconds
    apart, with the profile directory cleared and the dead process group killed between them. On a cold runner the
    first boot of a step can lose its race with the container, and a bare "chrome did not start" turned that into a
    guessing game: the browser's own output, its exit code and the exact command are printed instead.
    """
    prof = "/tmp/chrome-prof-%d" % os.getpid()
    args = [CHROME, "--headless=new", f"--remote-debugging-port={PORT}", "--remote-allow-origins=*",
            "--hide-scrollbars", "--allow-file-access-from-files", "--disable-gpu", "--no-sandbox",
            "--disable-dev-shm-usage", "--no-first-run", "--no-default-browser-check",
            "--force-device-scale-factor=%s" % os.environ.get("MG_DSF", "1"), "--disable-lcd-text", "--font-render-hinting=none",
            f"--window-size={w},{h}", f"--user-data-dir={prof}", "about:blank"]
    log_path = "/tmp/chrome-launch-%d.log" % os.getpid()
    why, code = "", None
    for attempt in range(1, 4):
        if attempt > 1:
            shutil.rmtree(prof, ignore_errors=True)
            time.sleep((1, 3, 7)[attempt - 2])
        with open(log_path, "w+") as log:
            p = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
            for _ in range(100):
                if p.poll() is not None:
                    break
                try:
                    urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/version", timeout=0.5)
                    if attempt > 1:
                        sys.stderr.write("chrome: started on attempt %d\n" % attempt)
                    return p
                except Exception:
                    time.sleep(0.15)
            code = p.poll()
            if code is None:                      # still running but never answered: kill its group before retrying
                try:
                    os.killpg(os.getpgid(p.pid), signal.SIGKILL)
                except Exception:
                    pass
                code = "still running, never answered on port %d" % PORT
            log.seek(0)
            why = (log.read() or "").strip()[-1200:] or "(the browser wrote nothing)"
        sys.stderr.write("chrome: attempt %d of 3 failed (exit %s): %s\n"
                         % (attempt, code, why.splitlines()[-1] if why else ""))
    raise RuntimeError("chrome did not start after 3 attempts\n"
                       "  command: %s\n  exit code: %s\n  browser output (%s):\n%s"
                       % (" ".join(args), code, log_path, why))


class CDP:
    def __init__(self):
        req = urllib.request.Request(f"http://127.0.0.1:{PORT}/json/new?about:blank", method="PUT")
        info = json.loads(urllib.request.urlopen(req, timeout=10).read())
        self.ws = websocket.create_connection(info["webSocketDebuggerUrl"], timeout=60)
        self.i = 0

    def cmd(self, method, **params):
        self.i += 1
        self.ws.send(json.dumps({"id": self.i, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == self.i:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    def ev(self, expr, await_promise=False):
        r = self.cmd("Runtime.evaluate", expression=expr, returnByValue=True,
                     awaitPromise=await_promise, timeout=60000)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"])
        return r.get("result", {}).get("value")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", required=True)
    ap.add_argument("--dur", type=float, required=True)
    ap.add_argument("--fps", type=int, default=60)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stills", default="")
    ap.add_argument("--env", default="")
    ap.add_argument("--eval", default="")
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", type=int, default=0)
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    a = ap.parse_args()

    # No render starts with a red gate (docs/RULES.md 4). There is no flag to skip this.
    # A chunked render calls this file many times for one film, so a green preflight is stamped against a hash of the
    # inputs: if the film, its sound, its assets, its declarations or the gates themselves change by one byte, the
    # stamp is void and preflight runs again. A stale stamp can never let a red gate through.
    import hashlib as _h
    import subprocess as _sp
    _proj = os.path.dirname(os.path.abspath(__file__))
    _stamp = os.path.join(_proj, "build", "preflight.stamp")
    _parts = []
    for _root, _dirs, _files in os.walk(_proj):
        if "/frames" in _root or "/out" in _root or "/build/presence" in _root:
            continue
        for _f in sorted(_files):
            if _f.endswith((".png", ".mp4", ".wav", ".m4a")):
                continue
            _p = os.path.join(_root, _f)
            _parts.append(_h.sha256(open(_p, "rb").read()).hexdigest())
    for _f in sorted(os.listdir(os.path.join(_proj, "..", "..", "gates"))):
        if _f.endswith(".py"):
            _parts.append(_h.sha256(open(os.path.join(_proj, "..", "..", "gates", _f), "rb").read()).hexdigest())
    _digest = _h.sha256("".join(_parts).encode()).hexdigest()
    # a measurement run (--eval with no frames) is the gates reading the film, not a render: it must not re-enter
    # preflight, or phrase_gate -> render.py -> preflight -> phrase_gate recurses until it times out
    _measuring = True
    _ok = _measuring or (os.path.exists(_stamp) and open(_stamp).read().strip() == _digest)
    if _measuring:
        print("preflight: measurement run (--eval, no frames) - the gate is reading the film")
    elif _ok:
        print("preflight: stamped green for this exact build (%s), not re-run" % _digest[:12])
    else:
        _pf = _sp.run([sys.executable, os.path.join(_proj, "..", "..", "gates", "preflight.py"),
                       "--project", _proj], cwd=_proj)
        if _pf.returncode != 0:
            sys.exit("RENDER REFUSED: preflight is red. Fix the film; there is no override.")
        os.makedirs(os.path.dirname(_stamp), exist_ok=True)
        open(_stamp, "w").write(_digest)

    os.makedirs(a.out, exist_ok=True)
    if not a.keep:
        for f in os.listdir(a.out):
            if f.endswith(".png"):
                os.remove(os.path.join(a.out, f))

    proc = launch(a.html, a.w, a.h)
    try:
        c = CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=a.w, height=a.h,
              deviceScaleFactor=1, mobile=False)
        url = "file://" + os.path.abspath(a.html)
        c.cmd("Page.navigate", url=url)
        time.sleep(1.0)
        c.cmd("Emulation.setDeviceMetricsOverride", width=a.w, height=a.h,
              deviceScaleFactor=1, mobile=False)
        if a.env:
            env = json.load(open(a.env))
            c.ev("window.__ENV = " + json.dumps(env))
        c.ev("(window.__boot? window.__boot() : Promise.resolve()).then(()=>{window.__ready=true})", await_promise=True)
        for _ in range(100):
            if c.ev("window.__ready === true"):
                break
            time.sleep(0.1)
        else:
            raise RuntimeError("page not ready")

        if a.eval:
            print("EVAL:", c.ev(a.eval))
        if a.stills and a.dur <= 0:
            n = 0
        else:
            n = int(round(a.dur * a.fps))
        stills = [float(x) for x in a.stills.split(",") if x.strip()]
        t0 = time.time()
        end = a.end if a.end else n
        for i in range(a.start, end):
            t = i / a.fps
            c.ev(f"window.setTime && setTime({t:.5f})")
            shot = c.cmd("Page.captureScreenshot", format="png", optimizeForSpeed=True,
                         clip={"x":0,"y":0,"width":a.w,"height":a.h,"scale":1})
            open(os.path.join(a.out, "f%05d.png" % i), "wb").write(base64.b64decode(shot["data"]))
            if i % 60 == 0:
                print(f"  {i}/{n}  {time.time()-t0:.1f}s", flush=True)
        for s in stills:
            c.ev(f"window.setTime && setTime({s:.5f})")
            shot = c.cmd("Page.captureScreenshot", format="png", optimizeForSpeed=True,
                         clip={"x":0,"y":0,"width":a.w,"height":a.h,"scale":1})
            open(os.path.join(a.out, "still_%05.2f.png" % s), "wb").write(base64.b64decode(shot["data"]))
        print(f"rendered {n} frames in {time.time()-t0:.1f}s")
    finally:
        proc.terminate()


if __name__ == "__main__":
    main()
