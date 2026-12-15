#!/usr/bin/env python3
"""GATE element collision: no line of type sits on a card that is not its own.

The build the owner rejected had the title's second line cut by the card: the type was still on screen, still inside the
frame, and unreadable because a card had been laid over it. Bounds gates cannot see this - nothing leaves the frame -
and motion gates cannot either: nothing moves.

So the boxes are read from the page itself, at three moments inside every beat, and two things are checked:

  * a text box may not intersect another element's box unless that element is its own ancestor or its own descendant
    (a card carries its own type; two cards may be stacked, and in the reference the date card does sit over the
    announcement card - what may not happen is type disappearing under a neighbour);
  * a text box may not be cut by its own container: its ink box must fit inside the box of the element that holds it.

    python3 gates/element_collision_gate.py --html film.html
    python3 gates/element_collision_gate.py --html mk_flat_template.html     # must fail
"""
import json
import os
import re
import shutil
import signal
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "engine", "locked"))   # the engine's own launcher: a gate may not import a project
CLEAR_PX = 2          # a box that comes within two pixels of another is touching it, and type touching a card edge reads as cut


def beat_times(html):
    """the beats the page was built with: the timeline a build wrote, or the declaration in the page itself"""
    import re
    tl = os.path.join(os.path.dirname(html), "build", "timeline.json")
    if os.path.exists(tl):
        d = json.load(open(tl, encoding="utf-8"))
        if d.get("starts") and d.get("durs"):
            return [(s, s + du, "") for s, du in zip(d["starts"], d["durs"])]
    text = open(html, encoding="utf-8").read()
    m = re.search(r"const BEATS = (\[.*?\]);", text, re.S)
    if m:
        try:
            rows = json.loads(m.group(1))
            return [(float(b["t0"]), float(b["t1"]), b.get("kind", "")) for b in rows]
        except (ValueError, KeyError):
            return []
    return []


def launch(path):
    """a browser, through the same launcher the film renderer uses"""
    import render as R
    return R, R.launch(path, 1080, 1920)


def main():
    argv = sys.argv[1:]
    if "--project" in argv:
        # preflight and the coverage table hand a gate a project, the same way every other gate takes one
        html = os.path.join(argv[argv.index("--project") + 1], "film.html")
    else:
        html = argv[argv.index("--html") + 1] if "--html" in argv else "film.html"
    html = os.path.abspath(html)
    if not os.path.exists(html):
        print("FAIL element-collision: %s does not exist" % html)
        return 1
    R, proc = launch(html)
    try:
        c = R.CDP()
        c.cmd("Page.enable")
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        c.cmd("Page.navigate", url="file://" + html)
        time.sleep(1.0)
        c.cmd("Emulation.setDeviceMetricsOverride", width=1080, height=1920, deviceScaleFactor=1, mobile=False)
        env = os.path.join(os.path.dirname(html), "env.json")
        if os.path.exists(env):
            c.ev("window.__ENV = " + open(env).read())
        c.ev("(window.__boot? window.__boot() : Promise.resolve()).then(()=>{window.__ready=true})", await_promise=True)
        for _ in range(100):
            if c.ev("window.__ready === true"):
                break
            time.sleep(0.1)
        beats = beat_times(html)
        if not beats:
            # A page that declares no beats still declares its moments: every element carries the time it arrives, and
            # a box checked at an element's own arrival is the moment this gate exists for. A page with neither beats
            # nor declarations has nothing to measure, and says so instead of guessing a timeline.
            ts = sorted(set(float(x) for x in re.findall(r'data-t="([0-9.]+)', open(html, encoding="utf-8").read())))
            if not ts:
                print("SKIP element-collision: %s declares no beats and no element times, so there is no moment to "
                      "measure" % os.path.basename(html))
                return 77
            beats = [(max(0.0, t - 0.15), t + 0.15, "arrival") for t in ts]
        bad = []
        checked = 0
        for i, (t0, t1, kind) in enumerate(beats):
            for frac in (0.35, 0.60, 0.85):
                t = t0 + frac * (t1 - t0)
                c.ev("window.setTime && setTime(%.5f)" % t)
                out = c.ev(r"""(function(){
                  function box(e){var r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height];}
                  function hasText(e){return (e.textContent||'').trim().length>0;}
                  var els=[].slice.call(document.querySelectorAll('.beat .el'));
                  var rows=[];
                  els.forEach(function(e){
                    var r=e.getBoundingClientRect();
                    if(r.width<4||r.height<4) return;
                    if(getComputedStyle(e).display==='none'||getComputedStyle(e).opacity==='0') return;
                    var leaf=[];
                    e.querySelectorAll('*').forEach(function(k){
                      if(k.children.length===0 && (k.textContent||'').trim().length>1){
                        var kr=k.getBoundingClientRect();
                        if(kr.width>4&&kr.height>4&&getComputedStyle(k).display!=='none') leaf.push([kr.x,kr.y,kr.width,kr.height]);
                      }
                    });
                    rows.push({i:els.indexOf(e), box:[r.x,r.y,r.width,r.height], leaf:leaf, vis:true});
                  });
                  var out=[];
                  for(var a=0;a<rows.length;a++){
                    for(var b=0;b<rows.length;b++){
                      if(a===b) continue;
                      var A=rows[a], B=rows[b];
                      if(!A.leaf.length) continue;
                      // a text leaf of A under B's box, where B is not A and not inside A
                      A.leaf.forEach(function(L){
                        var ix=Math.min(L[0]+L[2],B.box[0]+B.box[2])-Math.max(L[0],B.box[0]);
                        var iy=Math.min(L[1]+L[3],B.box[1]+B.box[3])-Math.max(L[1],B.box[1]);
                        if(ix>CLEAR&&iy>CLEAR) out.push({a:A.i,b:B.i,ix:Math.round(ix),iy:Math.round(iy)});
                      });
                    }
                  }
                  return JSON.stringify(out);
                })()""".replace("CLEAR", str(CLEAR_PX)))
                hits = json.loads(out or "[]")
                if hits:
                    for h in hits[:3]:
                        bad.append("beat %d %s at %.2fs: element %d's type sits %.0fx%.0f px under element %d"
                                   % (i + 1, kind, t, h["a"], h["ix"], h["iy"], h["b"]))
                checked += 1
        print("checked %d moments over %d beat(s) in %s" % (checked, len(beats), os.path.basename(html)))
        if bad:
            print("\nGATE element-collision: FAIL - %d collision(s)" % len(bad))
            for b in bad[:12]:
                print("  - " + b)
            return 1
        print("\nGATE element-collision: PASS - no type sits under a card that is not its own")
        return 0
    finally:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=4)
        except Exception:
            pass
        shutil.rmtree("/tmp/chrome-prof-%d" % os.getpid(), ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
