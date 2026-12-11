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
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def decls(project):
    p = os.path.join(project, "gates", "motion.json")
    if not os.path.isfile(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def sample(project, film, selector, times, prop="transform"):
    """One browser run, one JSON answer: the property string of `selector` at each time."""
    times = [round(float(t), 4) for t in times]
    js = (
        "(function(){var out=[];var ts=%s;var sel=%s;var prop=%s;"
        "ts.forEach(function(t){setTime(t);var e=document.querySelector(sel);"
        "if(!e){out.push('missing');return;}var s=getComputedStyle(e);"
        "out.push(prop==='opacity'?s.opacity:(e.style.transform||s.transform));});"
        "return JSON.stringify(out);})()"
    ) % (json.dumps(times), json.dumps(selector), json.dumps(prop))
    cmd = [sys.executable, os.path.join(project, "render.py"),
           "--html", film, "--dur", "0", "--fps", "60",
           "--out", os.path.join("/tmp", "motion_gate_%d" % os.getpid()),
           "--env", os.path.join(project, "env.json"), "--eval", js]
    r = subprocess.run(cmd, cwd=project, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        if line.startswith("EVAL: "):
            return json.loads(line[6:])
    sys.stderr.write(r.stdout + r.stderr)
    raise SystemExit("could not sample %s" % selector)


def distinct(vals):
    seen, out = set(), []
    for v in vals:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out
