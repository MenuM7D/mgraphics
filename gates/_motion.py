"""Sample a declared element in the running film. Shared by the motion gates.

A declaration lives in <project>/gates/motion.json:

    {"film": "film12.html",
     "decls": [
       {"beat": 1, "selector": ".b1 .vb .wave i", "t0": 0.0,
        "trigger": 2.657, "trigger_name": "play press", "active_end": 4.37,
        "why": "the waveform must be still until the press and ride the voice after it"}
     ]}

Two questions are asked of every declaration, and each has its own gate:
  still_before()  - the element does not change one bit before its trigger
  moves_during()  - the element is in motion across the phrase, not only at its end

The film is sampled through the project's own renderer, so the gate measures the
same DOM the render measures, at exact times.
"""
import contextlib, fcntl, json, os, signal, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def decls(project):
    p = os.path.join(project, "gates", "motion.json")
    if not os.path.isfile(p):
        return None
    return json.load(open(p, encoding="utf-8"))


SLOTS = int(os.environ.get("MG_RENDER_SLOTS", "1"))


@contextlib.contextmanager
def _slot():
    """A cross-process cap on how many films are rendered at once. Each slot is an flock'd file, so two gates running
    side by side queue instead of both starting a browser."""
    os.makedirs("/tmp/mg-render-slots", exist_ok=True)
    deadline = time.time() + float(os.environ.get("MG_SLOT_WAIT", "120"))
    while True:
        if time.time() > deadline:
            sys.stderr.write("warning: no render slot free after the wait, running anyway\n")
            yield
            return
        for i in range(SLOTS):
            f = open("/tmp/mg-render-slots/slot-%d" % i, "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close()
                continue
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
                f.close()
            return
        time.sleep(0.2)


def sample_many(project, film, requests, timeout=600):
    """Every declaration in one browser run: requests = [(selector, times, prop), ...] -> a list of value lists.

    One film, one render, one browser. The previous shape opened a browser per declaration, which on a 13-declaration
    film left 249 chrome processes behind when the gate was interrupted. The child is killed by its process group in
    the finally below, whatever happens, so nothing outlives the gate."""
    payload = [{"sel": sel, "ts": [round(float(t), 4) for t in times], "prop": prop}
               for sel, times, prop in requests]
    js = (
        "(function(){var reqs=%s;var out=[];"
        "reqs.forEach(function(r){var vals=[];r.ts.forEach(function(t){setTime(t);"
        "var e=document.querySelector(r.sel);if(!e){vals.push('missing');return;}"
        "var s=getComputedStyle(e);vals.push(r.prop==='opacity'?s.opacity:(e.style.transform||s.transform));});"
        "out.push(vals);});return JSON.stringify(out);})()"
    ) % json.dumps(payload)
    project = os.path.abspath(project)
    cmd = [sys.executable, os.path.join(project, "render.py"),
           "--html", film, "--dur", "0", "--fps", "60",
           "--out", os.path.join("/tmp", "motion_gate_%d" % os.getpid()),
           "--env", os.path.join(project, "env.json"), "--eval", js]
    with _slot():
        p = subprocess.Popen(cmd, cwd=project, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             start_new_session=True)
        try:
            out, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            raise SystemExit("the renderer did not answer in %d s" % timeout)
        finally:
            # the browser lives in the renderer's process group: kill the group, not just the parent
            try:
                os.killpg(os.getpgid(p.pid), signal.SIGKILL)
            except Exception:
                pass
            if p.poll() is None:
                p.kill()
            p.communicate()
    for line in (out or "").splitlines():
        if line.startswith("EVAL: "):
            return json.loads(line[6:])
    sys.stderr.write(out or "")
    tail = [l for l in (out or "").strip().splitlines() if l.strip()][-12:]
    raise SystemExit("could not sample the film - the renderer said:\n  " +
                     ("\n  ".join(tail) if tail else "(nothing at all)"))


def sample(project, film, selector, times, prop="transform"):
    """One declaration, one render."""
    return sample_many(project, film, [(selector, times, prop)])[0]


def distinct(vals):
    seen, out = set(), []
    for v in vals:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out
