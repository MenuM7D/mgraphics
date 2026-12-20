#!/usr/bin/env python3
"""Frame-exact renderer for this film: Chrome over CDP, deterministic time per frame.

    python3 render.py --html film.html --dur 47.62 --fps 60 --out build/frames

This is the project's only renderer, and it is the only thing that may write build/render-provenance.json. That record
is what deliverable_gate reads to decide a file is a film and not a measurement: a delivery run writes it, an --eval
run writes nothing, and an encode cannot write it at all. The full film of 20 Dec 2026 was rendered by a script that
was never in the repo, so the film that shipped had no record of how its frames were made and the gate could only
refuse it. That is why this file exists.
"""
import argparse, base64, json, os, shutil, signal, signal, subprocess, sys, time, urllib.request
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
            "--force-device-scale-factor=1", "--disable-lcd-text", "--font-render-hinting=none",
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

    # No render starts with a red gate (docs/RULES.md 4). There is no flag to skip this: a red gate means the film
    # does not ship, so the frames are not worth spending.
    # A measurement run is not a render: --eval only samples the DOM for a gate, and the gates that sample are part of
    # preflight. Running preflight from here on an --eval run re-entered the gate that called us (gate -> render ->
    # preflight -> gate), which is how one phrase_gate run once left 249 browsers behind. Only a run that produces
    # frames is refused when the gates are red.
    if not a.eval:
        import subprocess as _sp
        _pf = _sp.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "gates", "preflight.py"),
                       "--project", os.path.dirname(os.path.abspath(__file__))], cwd=os.path.dirname(os.path.abspath(__file__)))
        if _pf.returncode != 0:
            sys.exit("RENDER REFUSED: preflight is red. Fix the gate; there is no override.")

    if a.eval:
        # An eval run measures the DOM for a gate. It is not a render: it may not write frames and it may not touch
        # the delivery directory, so nothing it produces can ever be mistaken for a film that ships.
        if a.stills or (a.dur or 0) > 0 or a.end:
            sys.exit("REFUSED: --eval is a measurement; it does not render frames (drop --dur/--stills/--end)")
        if os.path.abspath(a.out).startswith(os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))):
            sys.exit("REFUSED: --eval may not write into out/ - that is where a delivered film lives")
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
        # the page lays out with its own fonts: a frame taken before they load is a frame in the fallback face
        c.ev("(document.fonts && document.fonts.ready) ? document.fonts.ready.then(()=>true) : true", await_promise=True)
        if not c.ev("typeof window.setTime === 'function'"):
            raise RuntimeError("this page cannot be seeked: it defines no window.setTime")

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
        if not a.eval:
            # provenance for deliverable_gate: only a delivery render writes this, so a file with no record - or a
            # record that says eval - is not a film that ships.
            prov = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "render-provenance.json")
            os.makedirs(os.path.dirname(prov), exist_ok=True)
            json.dump({"mode": "delivery", "frames": n, "html": a.html,
                       "at": time.strftime("%Y-%m-%dT%H:%M:%S")}, open(prov, "w", encoding="utf-8"), indent=1)
    finally:
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
        except Exception:
            proc.terminate()


if __name__ == "__main__":
    main()
