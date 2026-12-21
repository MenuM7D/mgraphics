"""Measure the film's real boxes, colours and clip ancestors in the running page.

The three defects the owner caught by eye (a headline crossing into a card, a grey line on a black card, a grid row
cut by its own card) are all measurable - but not from pixels alone: you need to know which box is text, what colour it
is, what is behind it, and which ancestor would cut it. This module asks the page itself, once, and the three gates
read the answer.

    boxes = layout.measure(project_dir, "film.html", 20.0)

The reader measures from #root when a film has one, and from body when it does not: a film composed full frame has no
wrapper element, and on 20 December 2026 that made every text gate measure nothing at all and fail a film for being
structured differently rather than for being wrong.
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
        "var all=[].slice.call((document.getElementById('root')||document.body).querySelectorAll('*'));"
        "all.forEach(function(e,k){e.__i=k;});"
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
        "var ink=null;try{if(own.trim()){var rg=document.createRange();rg.selectNodeContents(e);var rr=rg.getBoundingClientRect();if(rr.width>0&&rr.height>0)ink={x:Math.round(rr.x),y:Math.round(rr.y),w:Math.round(rr.width),h:Math.round(rr.height)};}}catch(err){}"
        "out.push({i:e.__i,anc:anc,ink:ink,ownBg:cs.backgroundColor,tag:e.tagName,cls:clsOf(e),path:pathOf(e),par:par,x:Math.round(r.x),y:Math.round(r.y),"
        "w:Math.round(r.width),h:Math.round(r.height),color:cs.color,bg:bg,op:eff(e),text:own.slice(0,40),"
        "sw:e.scrollWidth,cw:e.clientWidth,sh:e.scrollHeight,ch:e.clientHeight,ov:cs.overflow,"
        "font:parseFloat(cs.fontSize),weight:cs.fontWeight,clip:clip});});"
        "return JSON.stringify(out);})()"
    ) % json.dumps(float(t))


def measure(project, film, t):
    """The same measurement, cached per (page bytes, instant).

    Every text gate asks the page once per sampled instant, and one sample costs a browser launch. A 72 s film sampled
    four times a shot is 156 launches, which is longer than a single check should take and made the gates hard to run
    again after a change. The page's own bytes are part of the key: a changed film misses the cache, so nothing stale is
    ever read back, and a gate re-run on an unchanged page is instant. This is a cache of a measurement, not a shortcut
    around one.
    """
    import hashlib
    page = os.path.join(project, film)
    try:
        h = hashlib.sha1(open(page, "rb").read()).hexdigest()[:16]
    except OSError:
        h = "nopage"
    cdir = os.path.join(project, "build", "layout_cache")
    cpath = os.path.join(cdir, "%s_%.3f.json" % (h, float(t)))
    if os.path.exists(cpath):
        try:
            with open(cpath, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            pass
    boxes = _measure_live(project, film, t)
    try:
        os.makedirs(cdir, exist_ok=True)
        tmp = cpath + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(boxes, f)
        os.replace(tmp, cpath)
    except OSError:
        pass
    return boxes


def _measure_live(project, film, t):
    # a project built on the locked engine has no render.py of its own and no env.json: measure it with the engine's
    # renderer, which is the same one the film was drawn with
    renderer = os.path.join(project, "render.py")
    if not os.path.exists(renderer):
        renderer = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "engine", "locked", "render.py")
    cmd = [sys.executable, renderer, "--html", film, "--dur", "0", "--fps", "60",
           "--out", "/tmp/layout_gate", "--eval", _js(t)]
    env = os.path.join(project, "env.json")
    if os.path.exists(env):
        cmd += ["--env", env]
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

# One page, every check, all the times: a gate that samples a beat twice misses what happens between the samples, and
# a gate that spawns a browser per sample cannot afford to sample often. So the page itself walks the times and returns
# only what is wrong, at the size of a report instead of the size of the DOM.
_CHECKS = (
    "(function(){var TIMES=%s;var W=1080,H=1920;var EDGE=2,PARENT=10,CARD=8;var out=[];"
    "function alpha(c){var m=/rgba?\\(([^)]+)\\)/.exec(c);if(!m)return 1;var p=m[1].split(',');return p.length>3?parseFloat(p[3]):1;}"
    "function eff(e){var a=1,p=e;while(p&&p!==document.documentElement){a*=parseFloat(getComputedStyle(p).opacity||'1');p=p.parentElement;}return a;}"
    "function clsOf(e){var c=e.getAttribute?e.getAttribute('class'):'';return (c||'').slice(0,32);}"
    "function painted(e){var p=e;while(p&&p!==document.documentElement){var c=getComputedStyle(p).backgroundColor;"
    "if(c&&alpha(c)>0.5)return true;p=p.parentElement;}return false;}"
    "function ownText(e){return [].slice.call(e.childNodes).filter(function(n){return n.nodeType===3&&n.textContent.trim();})"
    ".map(function(n){return n.textContent.trim();}).join(' ').slice(0,32);}"
    "var HTMLNS='http://www.w3.org/1999/xhtml';"
    "TIMES.forEach(function(T){ if(window.setTime) setTime(T);"
    "var all=[].slice.call(document.querySelectorAll('#root *')).filter(function(e){"
    "if(e.namespaceURI!==HTMLNS&&e.tagName.toLowerCase()!=='svg')return false;var r=e.getBoundingClientRect();"
    "return r.width>=2&&r.height>=2&&eff(e)>0.12;});"
    "var boxes=all.map(function(e){var r=e.getBoundingClientRect();var cs=getComputedStyle(e);"
    # the card an element lives in is its nearest ancestor that paints a background: absolute positioning inside a
    # plain container is how every beat is laid out, so an immediate parent says nothing about being cut
    "var par=e.parentElement,q=e.parentElement;while(q&&q!==document.documentElement){"
    "var bgc=getComputedStyle(q).backgroundColor;if(bgc&&alpha(bgc)>0.5){par=q;break;}q=q.parentElement;}"
    "var pr=par?par.getBoundingClientRect():null;"
    "return {e:e,cls:clsOf(e),tag:e.tagName,text:ownText(e),x:r.x,y:r.y,w:r.width,h:r.height,"
    "px:pr?pr.x:0,py:pr?pr.y:0,pw:pr?pr.width:0,ph:pr?pr.height:0,"
    "ov:cs.overflow,sw:e.scrollWidth,cw:e.clientWidth,sh:e.scrollHeight,ch:e.clientHeight,"
    "inl:cs.display,op:eff(e),card:par,painted:alpha(cs.backgroundColor)>0.5,selfp:alpha(cs.backgroundColor)>0.5,beat:(function(){var q=e;while(q&&q.classList){for(var i=0;i<q.classList.length;i++){var c=q.classList[i];if(c.length>1&&c.charAt(0)==='b'&&!isNaN(Number(c.slice(1))))return c;}q=q.parentElement;}return '';})(),anc:(function(){var q=par,a=[];while(q){a.push(q);q=q.parentElement;}return a;})()};});"
    "/* how much of the lane the composition uses: a small block in an empty lane passes every geometry check */"
    "/* the lane itself and its background are not content: exclude the scene and anything that is not a real box */"
    "var vis=boxes.filter(function(b){return b.op>0.01&&b.w>0&&b.h>0&&!(b.e.classList&&(b.e.classList.contains('scene')||b.e.classList.contains('live')));});"
    "/* the lane is the scene that holds most of these boxes, never the page */"
    "var scn=[],cnt={};vis.forEach(function(b){var q=b.e;while(q&&!(q.classList&&q.classList.contains('scene')))q=q.parentElement;if(!q)return;var k=scn.indexOf(q);if(k<0){scn.push(q);k=scn.length-1;cnt[k]=0;}cnt[k]++;b.sc=k;});"
    "var best=-1,bc=0;scn.forEach(function(q,i){if((cnt[i]||0)>bc){bc=cnt[i];best=i;}});"
    "if(best>=0&&bc>1){var lane=scn[best],lr=lane.getBoundingClientRect(),laneA=lr.width*lr.height;"
    "var k=lr.width/(lane.offsetWidth||lr.width);if(!isFinite(k)||k<=0)k=1;"
    "var BAND0=0.10*H,BANDH=0.62*H;"
    "/* the headline is content too: the reference measures every ink row in the band, so this does the same */"
        # a card that fills the lane is content, not the lane: only a box that covers the whole lane (a background, a
    # plate painted edge to edge) is dropped, so a hero card with one number centred in it is measured, not ignored
    "var own=vis.filter(function(b){return b.w*b.h<0.97*laneA&&(b.y+b.h)>BAND0&&b.y<(BAND0+BANDH);});"
    "if(own.length>1){var tp=1e9,bt=-1e9;own.forEach(function(b){tp=Math.min(tp,Math.max(b.y,BAND0));bt=Math.max(bt,Math.min(b.y+b.h,BAND0+BANDH));});"
    "var ext=(bt-tp)/BANDH,iv=own.map(function(b){return [Math.max(b.y,BAND0),Math.min(b.y+b.h,BAND0+BANDH)];}).sort(function(x,y){return x[0]-y[0];}),en=-1e9,worst=0;"
    "iv.forEach(function(r){if(r[0]>en)worst=Math.max(worst,r[0]-Math.max(en,tp));en=Math.max(en,r[1]);});"
    "if(ext<0.70)out.push({t:T,kind:'extent',cls:'scene',x:Math.round(ext*100)});"
    "if(worst/BANDH>0.25)out.push({t:T,kind:'gap',cls:'scene',x:Math.round(worst/BANDH*100)});}}"
        "/* nothing may run into the caption band: it is drawn above the scene and would collide with the words */"
    "var capEl=document.getElementById('capwrap');var capTop=capEl?capEl.getBoundingClientRect().top:1e9;"
    "boxes.forEach(function(b){if(capEl&&capEl.contains(b.e))return;if(b.e.classList&&(b.e.classList.contains('scene')||b.e.classList.contains('live')))return;if(b.op>0.12&&b.w*b.h<0.6*W*H&&(b.y+b.h)>capTop+2)out.push({t:T,kind:'cap',cls:b.cls||b.tag,text:b.text,x:Math.round(b.y+b.h-capTop)});});"
"boxes.forEach(function(b){"
    # an element still fading in is in transit: it may come from outside the frame, that is how it enters. Once it is
    # settled (opacity 1) it has to be inside.
    "if(b.op<0.95)return;"
    # and an element still sliding or scaling in is in transit too: its computed transform is not the identity yet
    "var ct=getComputedStyle(b.e).transform;"
    "if(ct&&ct!=='none'){var nv=ct.slice(ct.indexOf('(')+1,ct.indexOf(')')).split(',').map(Number);"
    "if(Math.abs(nv[0]-1)>0.01||Math.abs(nv[3]-1)>0.01||Math.abs(nv[4])>2||Math.abs(nv[5])>2)return;}"
    "if((b.x<-EDGE||b.y<-EDGE||b.x+b.w>W+EDGE||b.y+b.h>H+EDGE)&&!(b.text===''&&(b.w>=W-2||b.w*b.h>=0.3*W*H))) out.push({t:T,kind:'frame',cls:b.cls||b.tag,"
    "text:b.text,x:Math.round(b.x),y:Math.round(b.y),w:Math.round(b.w),h:Math.round(b.h)});"
    "if(b.pw>2&&b.pw*b.ph<0.4*W*H&&b.inl!=='inline'&&(b.x<b.px-PARENT||b.y<b.py-PARENT||b.x+b.w>b.px+b.pw+PARENT||b.y+b.h>b.py+b.ph+PARENT))"
    " out.push({t:T,kind:'parent',cls:b.cls||b.tag,text:b.text,inpar:clsOf(b.card||b.e),inb:(b.card&&b.card.className)||'',"
    "x:Math.round(b.x-b.px),y:Math.round(b.y-b.py),w:Math.round(b.x+b.w-(b.px+b.pw)),h:Math.round(b.y+b.h-(b.py+b.ph)),"
    "me:Math.round(b.x)+','+Math.round(b.y)+' '+Math.round(b.w)+'x'+Math.round(b.h),"
    "card:Math.round(b.px)+','+Math.round(b.py)+' '+Math.round(b.pw)+'x'+Math.round(b.ph)});"
    # the safe area: 72 px each side is where the platforms put their own chrome, and the owner's rule is that the
    # widest thing the camera leans in on still fits inside it - 936 px of visible width, never a letter on the edge
    "if(b.op>=0.95&&b.w<0.9*W&&b.w*b.h<0.4*W*H&&(b.x<72-2||b.x+b.w>W-72+2))"
    " out.push({t:T,kind:'safe',cls:b.cls||b.tag,text:b.text,x:Math.round(b.x),y:Math.round(b.x+b.w)});"
    "if(!(b.e.classList&&b.e.classList.contains('scene'))&&b.ov!=='visible'&&b.ov!=='clip'&&(b.sw>b.cw+2||b.sh>b.ch+2))"
    " out.push({t:T,kind:'cut',cls:b.cls||b.tag,text:b.text,sw:b.sw,cw:b.cw,sh:b.sh,ch:b.ch});});"
    "for(var i=0;i<boxes.length;i++){for(var j=i+1;j<boxes.length;j++){var a=boxes[i],b=boxes[j];"
    "if(!a.painted||!b.painted)continue;"
    "if(!a.selfp||!b.selfp)continue;if(a.w*a.h<8000||b.w*b.h<8000)continue;if(a.card===b.card)continue;if(a.beat!==b.beat)continue;"
    # two cards only collide when they belong to the same beat: across beats they are never on screen together
    "if(!a.anc||!b.anc||a.anc.indexOf(b.card)<0&&b.anc.indexOf(a.card)<0)continue;"
    "if(a.w*a.h>=0.4*W*H||b.w*b.h>=0.4*W*H)continue;"
    # two boxes in the same card are that card's own composition (keys, trackpad, hands on a clock): the defect is a
    # box from one card landing on another card
    "if(a.card&&a.card===b.card)continue;"
    # something fading out is leaving the frame, not covering it
    "if(a.op<0.5||b.op<0.5)continue;if(a.anc.indexOf(b.e)>=0||b.anc.indexOf(a.e)>=0)continue;"
    "if(a.text&&b.text)continue;"
    "var ox=Math.min(a.x+a.w,b.x+b.w)-Math.max(a.x,b.x),oy=Math.min(a.y+a.h,b.y+b.h)-Math.max(a.y,b.y);"
    "if(ox>CARD&&oy>CARD) out.push({t:T,kind:'over',cls:(a.cls||a.tag),cls2:(b.cls||b.tag),beat:a.beat,"
    "text:(a.text||b.text||''),x:Math.round(ox),y:Math.round(oy)});}}});"
    "return JSON.stringify(out);})()"
)


def checks(project, film, times):
    """every check at every time, run inside the page: the answer is the list of defects, not the DOM"""
    js = _CHECKS % json.dumps([round(float(t), 3) for t in times])
    cmd = [sys.executable, os.path.join(project, "render.py"), "--html", film, "--dur", "0", "--fps", "60",
           "--out", "/tmp/layout_gate", "--env", os.path.join(project, "env.json"), "--eval", js]
    r = subprocess.run(cmd, cwd=project, capture_output=True, text=True, timeout=900)
    for line in r.stdout.splitlines():
        if line.startswith("EVAL: "):
            return json.loads(line[6:])
    sys.stderr.write((r.stdout or "")[-1200:] + (r.stderr or "")[-1200:])
    raise SystemExit("layout: the page did not answer")
