"""Measure the film's real boxes, colours and clip ancestors in the running page.

The three defects the owner caught by eye (a headline crossing into a card, a grey line on a black card, a grid row
cut by its own card) are all measurable - but not from pixels alone: you need to know which box is text, what colour it
is, what is behind it, and which ancestor would cut it. This module asks the page itself, once, and the three gates
read the answer.

    boxes = layout.measure(project_dir, "film.html", 20.0)
"""
import json
import os
import subprocess
import sys


def _js(t):
    return (
        "(function(){var T=%s;if(window.setTime)setTime(T);var out=[];"
        "function alpha(c){var m=/rgba?\\(([^)]+)\\)/.exec(c);if(!m)return 1;var p=m[1].split(',');return p.length>3?parseFloat(p[3]):1;}"
        "function eff(e){var a=1,p=e;while(p&&p!==document.documentElement){a*=parseFloat(getComputedStyle(p).opacity||'1');p=p.parentElement;}return a;}"
        "function clsOf(e){var c=e.getAttribute?e.getAttribute('class'):'';return (c||'').slice(0,40);}"
        "function pathOf(e){var parts=[],q=e;while(q&&q!==document.documentElement){var t=q.tagName.toLowerCase();"
        "var cl=q.getAttribute?q.getAttribute('class'):'';if(cl)t+='.'+cl.trim().split(/\\s+/)[0];"
        "var p=q.parentElement;if(p){var i=1,s=q;while((s=s.previousElementSibling)){i++;}t+=':nth-child('+i+')';}"
        "parts.unshift(t);if(parts.length>=4)break;q=q.parentElement;}return parts.join('>');}"
        "var HTMLNS='http://www.w3.org/1999/xhtml';"
        "var all=[].slice.call(document.querySelectorAll('#root *'));all.forEach(function(e,k){e.__i=k;});"
        "all.forEach(function(e){"
        "if(e.namespaceURI!==HTMLNS&&e.tagName.toLowerCase()!=='svg')return;"
        "var r=e.getBoundingClientRect();"
        "if(r.width<2||r.height<2)return;var cs=getComputedStyle(e);"
        "var own=[].slice.call(e.childNodes).filter(function(n){return n.nodeType===3&&n.textContent.trim();})"
        ".map(function(n){return n.textContent.trim();}).join(' ');"
        "var bg='rgba(0, 0, 0, 0)',p=e;while(p&&p!==document.documentElement){var c=getComputedStyle(p).backgroundColor;"
        "if(c&&alpha(c)>0.5){bg=c;break;}p=p.parentElement;}"
        "var clip=null,q=e.parentElement;while(q&&q!==document.body){var s=getComputedStyle(q);"
        "var ox=s.overflowX||s.overflow,oy=s.overflowY||s.overflow;"
        "if(ox!=='visible'||oy!=='visible'){var cr=q.getBoundingClientRect();"
        "clip={x:cr.x,y:cr.y,w:cr.width,h:cr.height,cls:clsOf(q),path:pathOf(q)};break;}q=q.parentElement;}"
        "var par=e.parentElement?clsOf(e.parentElement):'';"
        "var anc=[];var q2=e.parentElement;while(q2&&q2!==document.documentElement){if(q2.__i!==undefined)anc.push(q2.__i);q2=q2.parentElement;}"
        "out.push({i:e.__i,anc:anc,ownBg:cs.backgroundColor,tag:e.tagName,cls:clsOf(e),path:pathOf(e),par:par,x:Math.round(r.x),y:Math.round(r.y),"
        "w:Math.round(r.width),h:Math.round(r.height),color:cs.color,bg:bg,op:eff(e),text:own.slice(0,40),"
        "font:parseFloat(cs.fontSize),weight:cs.fontWeight,clip:clip});});"
        "return JSON.stringify(out);})()"
    ) % json.dumps(float(t))


def measure(project, film, t):
    cmd = [sys.executable, os.path.join(project, "render.py"), "--html", film, "--dur", "0", "--fps", "60",
           "--out", "/tmp/layout_gate", "--env", os.path.join(project, "env.json"), "--eval", _js(t)]
    r = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=180)
    for line in r.stdout.splitlines():
        if line.startswith("EVAL: "):
            return json.loads(line[6:])
    sys.stderr.write((r.stdout or "")[-800:] + (r.stderr or "")[-800:])
    raise SystemExit("layout: the page did not answer")


def rgb(c):
    import re
    m = re.findall(r"[0-9.]+", c or "")
    if len(m) < 3:
        return (0, 0, 0, 1)
    a = float(m[3]) if len(m) > 3 else 1.0
    return (float(m[0]), float(m[1]), float(m[2]), a)


def lum(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(fg, bg, op=1.0):
    """WCAG ratio of a text colour over the colour actually behind it, with the element's effective opacity applied."""
    f, b = rgb(fg), rgb(bg)
    a = op * f[3]
    mixed = tuple(f[i] * a + b[i] * (1 - a) for i in range(3))
    l1, l2 = lum(mixed), lum(b)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)
