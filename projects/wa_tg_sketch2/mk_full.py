#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Film two's page: the phone world, one section per beat, every cut on its measured word.

    python3 projects/wa_tg_sketch2/mk_full.py

Writes film.html. Picture only; the mix is muxed after. Nothing here is timed by character count: the shot and caption
times come from cut_table.json and caption_chunks.json, which come from the alignment of the take.

Beats 4 and 5 are held: the wall behind the phone is not built yet (main is settling the change with the owner), so they
render as the held page and are named as held in the declaration. Everything else is built.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
cuts = json.load(open(os.path.join(HERE, "cut_table.json"), encoding="utf-8"))
caps = json.load(open(os.path.join(HERE, "caption_chunks.json"), encoding="utf-8"))
DUR = cuts["film_end"]
ICONS = os.path.join(HERE, "assets", "icons")
GHOST = open(os.path.join(ICONS, "snapchat.svg"), encoding="utf-8").read()
TIKTOK = open(os.path.join(ICONS, "tiktok.svg"), encoding="utf-8").read()
FLIP = open(os.path.join(ICONS, "switch-camera.svg"), encoding="utf-8").read()
BEATS = cuts["beats"]
HELD = set()

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{--accent:#7C28E4;width:1080px;height:1920px;background:#FEFAF4;overflow:hidden}
#dots{display:none}
body{font-family:Kufi;color:#171211;-webkit-font-smoothing:antialiased}
@font-face{font-family:Kufi;src:url("assets/fonts/NotoKufiArabic-Bold.ttf");font-weight:700}
@font-face{font-family:Kufi;src:url("assets/fonts/NotoKufiArabic-Black.ttf");font-weight:900}
#handle{position:absolute;top:64px;left:0;right:0;padding-right:251px;text-align:right;font-weight:700;font-size:26px;color:#8C8681;z-index:9;direction:ltr}
#handle:before{content:"";position:absolute;right:171px;top:50%;margin-top:-1.5px;width:46px;height:3px;border-radius:2px;background:var(--accent,#7C28E4)}
section{position:absolute;inset:0;opacity:0}
section.on{opacity:1}
.head{position:absolute;left:0;right:0;top:210px;text-align:center;font-weight:900;font-size:88px;line-height:1.9;padding:0 40px}
.head .ac{color:var(--accent,#7C28E4)}
.cap{position:absolute;left:34px;right:34px;top:1385px;text-align:center;font-weight:700;font-size:38px;color:#171211}
/* the phone is an object on a surface, not a screenshot of an app: a body with an edge, a screen set inside it,
   and a shadow on the cream page so it sits on something */
.phone{position:absolute;left:180px;top:450px;width:720px;height:830px;border:6px solid #171211;border-radius:58px;overflow:hidden;
  background:#F6EFE3;box-shadow:0 38px 72px rgba(23,18,17,.14);}
.phone .screen{position:absolute;left:14px;top:14px;right:14px;bottom:14px;border-radius:46px;background:#FFFDF9;
  overflow:hidden;box-shadow:inset 0 0 0 2px rgba(23,18,17,.10)}
.phone .notch{position:absolute;left:50%;top:26px;margin-left:-75px;width:150px;height:26px;border-radius:13px;background:#171211;opacity:.9;z-index:4}
.phone .bar{position:absolute;left:0;right:0;top:44px;height:96px;border-bottom:2px solid rgba(23,18,17,.12)}
.phone .who{position:absolute;right:92px;top:72px;font-weight:700;font-size:34px}
.phone .av{position:absolute;right:18px;top:64px;width:60px;height:60px;border-radius:30px;background:#7C28E4;opacity:.16}
.phone .av i{position:absolute;left:18px;top:14px;width:24px;height:32px;border-radius:12px;background:#7C28E4;opacity:.55}
.row{position:absolute;left:26px;right:26px;height:104px;border-bottom:2px solid rgba(23,18,17,.10)}
.row .n{position:absolute;right:104px;top:26px;font-weight:700;font-size:36px}
.row .s{position:absolute;left:0;top:34px;font-size:24px;opacity:.40}
.row .b{position:absolute;right:0;top:24px;width:56px;height:56px;border-radius:28px;background:#7C28E4;opacity:.18}
.thread{position:absolute;left:26px;right:26px;top:170px;bottom:150px}
.inbar{position:absolute;left:18px;right:18px;bottom:20px;height:104px}
.inbar .field{position:absolute;left:96px;right:0;top:14px;height:76px;border-radius:38px;background:#F3ECE0;
  box-shadow:inset 0 0 0 2px rgba(23,18,17,.10)}
.inbar .ph{position:absolute;right:32px;top:0;height:76px;display:flex;align-items:center;font-size:28px;opacity:.34}
.typing{position:absolute;right:26px;display:flex;gap:10px;padding:16px 20px;border-radius:22px;background:#F1E7D8}
.typing i{width:14px;height:14px;border-radius:7px;background:#B8A992;display:block}
.typed{position:absolute;right:32px;top:0;height:76px;display:flex;align-items:center;gap:3px;font-weight:700;font-size:28px;line-height:1.4;color:#171211;text-shadow:none;letter-spacing:0}
.inbar .cur{display:inline-block;width:3px;height:30px;background:#7C28E4;border-radius:2px;opacity:0;margin-inline-start:2px}
.inbar .send{position:absolute;left:0;top:14px;width:76px;height:76px;border-radius:38px;background:#7C28E4;box-shadow:0 6px 14px rgba(124,40,228,.28)}
.inbar .send i{position:absolute;left:20px;top:26px;width:34px;height:26px;background:#FFFDF9;
  clip-path:polygon(0 40%,100% 0,60% 100%,46% 60%)}
.bub{position:absolute;max-width:470px;padding:24px 28px;border-radius:34px;font-weight:700;font-size:36px;line-height:1.5;box-shadow:0 10px 22px rgba(23,18,17,.10);transform-origin:50% 100%}
.bub.out{left:0;background:#7C28E4;color:#FFFDF9;border-bottom-left-radius:12px}
.bub.in{right:0;background:#F0EAE0;color:#171211;border-bottom-right-radius:12px}
.tick{position:absolute;left:14px;width:34px;height:16px;opacity:.55}
.tick i{position:absolute;top:6px;width:20px;height:3px;background:#7C28E4;transform:rotate(-45deg)}
.tick i:last-child{left:12px}
.held{position:absolute;inset:0;background:#FEFAF4}
.held .lbl{position:absolute;left:0;right:0;top:900px;text-align:center;font-size:34px;opacity:.35}
.fullflash{position:absolute;inset:0;background:#FFFFFF;opacity:0;z-index:9}
.carry{position:absolute;inset:0;pointer-events:none}
.wallwrap{position:absolute;inset:0;background:linear-gradient(180deg,#F8F1E3 0%,#EFE3D0 100%)}
.wl{position:absolute;inset:0;opacity:0;background-size:100% 100%;background-repeat:no-repeat}
.wl.warm{background-image:url("assets/light/warm.png")}
.wl.gold{background-image:url("assets/light/gold.png")}
.wl.amber{background-image:url("assets/light/amber.png")}
.wl.dim{background:linear-gradient(180deg,rgba(58,36,16,.0) 0%,rgba(58,36,16,.26) 100%)}
.wl.lamp{background-image:url("assets/light/lamp.png")}
.wsh{position:absolute;left:150px;top:430px;width:780px;height:910px;background:radial-gradient(56% 54% at 50% 50%,rgba(23,18,17,.17) 0%,rgba(23,18,17,.12) 44%,rgba(23,18,17,.05) 62%,rgba(23,18,17,0) 74%)}
.ph2{position:absolute;left:190px;top:455px;width:700px;height:820px;border:7px solid #171211;border-radius:60px;
  background:#FFFFFF;overflow:hidden;box-shadow:0 40px 80px rgba(23,18,17,.20)}
.ph2.tilt{transform:rotate(-5deg)}
.ph2 .scr{position:absolute;inset:0;background:#FFFFFF}
.ph2 .notch{position:absolute;left:50%;margin-left:-92px;top:16px;width:184px;height:34px;border-radius:18px;background:#171211;z-index:3}
.ph2 .stb{position:absolute;left:0;right:0;top:0;height:96px;background:#FFFFFF;z-index:2}
.ph2 .tkmark{position:absolute;left:50%;top:50%;margin:-90px 0 0 -90px;width:180px;height:180px;z-index:4}
.ph2 .tkmark svg{width:180px;height:180px;fill:#171211;opacity:.82}
.ph2 .sbar{position:absolute;left:0;right:0;top:96px;height:60px;z-index:2;background:linear-gradient(180deg,rgba(23,18,17,.12),rgba(23,18,17,0))}
.ph2 .feed{position:absolute;left:0;right:0;top:96px;bottom:0;background-image:url("assets/feed/strip.png");background-repeat:repeat-y;background-size:700px 1250px}
.frow{position:relative;height:250px;border-bottom:2px solid rgba(23,18,17,.07)}
.frow .fc{position:absolute;left:22px;top:22px;width:170px;height:206px;border-radius:18px;background:#E4D7C0}
.frow .fb{position:absolute;left:216px;height:15px;border-radius:8px;background:#D5C5AC}
.frow .fb.a{top:60px}
.frow .fb.b{top:96px}
.frow .pl{position:absolute;left:80px;top:104px;width:0;height:0;border-left:26px solid #171211;border-top:17px solid transparent;border-bottom:17px solid transparent;opacity:.5}
.snapcam{position:absolute;left:180px;top:450px;width:720px;height:830px;border:6px solid #171211;border-radius:58px;overflow:hidden;
  background:#FFFFFF;box-shadow:0 38px 72px rgba(23,18,17,.14)}
.snapcam .surface{position:absolute;left:14px;top:14px;right:14px;bottom:164px;border-radius:46px;background:#FFFFFF;overflow:hidden}
.snapcam .room{position:absolute;inset:0;background:radial-gradient(120% 70% at 72% 12%, rgba(255,255,255,.9), rgba(246,239,227,0) 62%)}
.snapcam .wall{position:absolute;left:0;right:0;top:0;bottom:0;background:linear-gradient(180deg,#FBF6EC 0%,#F4EBDC 62%,#EFE3CF 100%)}
.snapcam .floor{position:absolute;left:0;right:0;top:62%;bottom:0;
  background:linear-gradient(180deg,#DDCBA9 0%,#E7D6B6 34%,#F2E6CE 74%,#F8EFDD 100%)}
.snapcam .edge{position:absolute;left:0;right:0;top:62%;height:4px;background:rgba(23,18,17,.20);
  box-shadow:0 10px 18px rgba(23,18,17,.10)}
.snapcam .shade{position:absolute;left:0;bottom:0;width:100%;height:46%;background:linear-gradient(0deg, rgba(23,18,17,.20), rgba(23,18,17,0))}
.snapcam .grain{position:absolute;inset:0;opacity:.10;background-image:radial-gradient(rgba(23,18,17,.35) 1px, transparent 1px);background-size:7px 7px}
.vfg{position:absolute;inset:0}
.vf{position:absolute;width:64px;height:64px;border:5px solid #171211;opacity:.85;z-index:7}
.vf.tl{left:28px;top:28px;border-right:0;border-bottom:0;border-top-left-radius:10px}
.vf.tr{right:28px;top:28px;border-left:0;border-bottom:0;border-top-right-radius:10px}
.vf.bl{left:28px;bottom:180px;height:28px;border-right:0;border-top:0;border-bottom-left-radius:10px}
.vf.br{right:28px;bottom:180px;height:28px;border-left:0;border-top:0;border-bottom-right-radius:10px}
.focus{position:absolute;left:50%;top:200px;margin-left:-110px;width:220px;height:220px;border:4px solid #171211;opacity:.40;border-radius:8px}
.dock{position:absolute;left:0;right:0;bottom:0;height:314px;background:#FFFFFF;border-top:3px solid rgba(23,18,17,.16)}
.dock .flash{position:absolute;left:60px;top:89px;width:56px;height:56px;border-radius:14px;border:4px solid #171211;opacity:1}
.dock .flash i{position:absolute;left:14px;top:8px;width:22px;height:32px;background:#171211;clip-path:polygon(50% 0,100% 55%,58% 55%,62% 100%,0 42%,42% 42%)}
.dock .shutter{position:absolute;left:50%;top:102px;margin-left:-55px;width:110px;height:110px;border-radius:55px;
  border:6px solid #171211;background:#FFFDF9;box-shadow:0 0 0 9px rgba(23,18,17,.08)}
.dock .shutter svg{position:absolute;left:27px;top:24px;width:50px;height:50px;fill:#171211}
.dock .flip{position:absolute;right:60px;top:89px;width:56px;height:56px;border-radius:28px;border:4px solid #171211;opacity:1}
.dock .flip svg{position:absolute;left:12px;top:12px;width:26px;height:26px;stroke:#171211;fill:none;stroke-width:2.2}
"""

JS = """
const secs = Array.from(document.querySelectorAll('section'));
const T = __DUR__;
function seg(t,a,b){ return Math.max(0, Math.min(1, (t-a)/(b-a))); }
window.setTime = function(t){
  secs.forEach(function(s){
    const a = parseFloat(s.dataset.a), b = parseFloat(s.dataset.b);
    const on = t >= a - 0.001 && t < b - 0.001;
    s.classList.toggle('on', on);
    if(!on) return;
    // every element carries a life that cannot finish: a drift that runs the whole shot, never an entrance then a stop
    const u = Math.max(0, t - a);
    s.querySelectorAll('.drift').forEach(function(el){
      const k = parseFloat(el.dataset.k || '1'), ph = parseFloat(el.dataset.ph || '0');
      const rot = el.dataset.rot ? 'rotate(' + el.dataset.rot + 'deg) ' : '';
      el.style.transform = rot + 'translate(' + (Math.sin(u * k + ph) * 9).toFixed(2) + 'px,' + (Math.cos(u * k * 0.8 + ph) * 7).toFixed(2) + 'px)';
    });
    s.querySelectorAll('.rise').forEach(function(el){
      const d = parseFloat(el.dataset.d || '0');
      el.style.transform = 'translateY(' + (-u * d).toFixed(2) + 'px)';
    });
    s.querySelectorAll('.slide').forEach(function(el){
      const d = parseFloat(el.dataset.d || '40');
      el.style.transform = 'translateX(' + (Math.sin(u * 0.6) * d).toFixed(2) + 'px)';
    });
    s.querySelectorAll('.scroll').forEach(function(el){
      const v = parseFloat(el.dataset.v || '200'), per = parseFloat(el.dataset.period || '1250');
      el.style.backgroundPositionY = (-((u * v) % per)).toFixed(1) + 'px';
    });
    const carry = s.querySelector('.carry');
    if (carry) {
      const k = Math.max(0, Math.min(1, 1 - (t - a) / 0.40));
      carry.querySelectorAll('.wl').forEach(function(el, i){
        el.style.opacity = (k * 0.85).toFixed(3);
      });
    }
    const tk = s.querySelector('.tkmark');
    if (tk) {
      const d = t - a;
      tk.style.opacity = d < 0.55 ? '1' : (d < 0.78 ? (1 - (d - 0.55) / 0.23).toFixed(3) : '0');
      // the app is opening: the feed is not there yet, it arrives as the mark goes
      const fd = s.querySelector('.feed');
      if (fd) fd.style.opacity = d < 0.55 ? '0' : Math.max(0, Math.min(1, (d - 0.55) / 0.22)).toFixed(3);
    }
    if (s.querySelector('.wl')) {
      const uu = Math.max(0, Math.min(1, (t - __L0__) / (__L1__ - __L0__)));
      // two hours from afternoon lands in golden hour: the room gets warmer and dimmer, never colder
      const warm = Math.max(0, Math.min(1, 1 - uu / 0.38));
      const gold = Math.max(0, Math.min(1, Math.min(uu / 0.22, (0.72 - uu) / 0.26)));
      const amber = Math.max(0, Math.min(1, (uu - 0.42) / 0.30));
      const lamp = Math.max(0, Math.min(1, (uu - 0.68) / 0.32));
      [['warm', warm], ['gold', gold], ['amber', amber], ['lamp', lamp]].forEach(function(kv){
        s.querySelectorAll('.wl.' + kv[0]).forEach(function(el){ el.style.opacity = kv[1].toFixed(3); });
      });
    }
    const tb = s.querySelector('.typing');
    if (tb) {
      const un = parseFloat(tb.dataset.until || '1e9');
      tb.style.opacity = (u < un - 0.04) ? '1' : '0';
    }
    s.querySelectorAll('.typing i').forEach(function(d, i){
      const k = 0.5 + 0.5 * Math.sin((u - i * 0.16) * 7.5);
      d.style.opacity = (0.35 + 0.65 * k).toFixed(3);
      d.style.transform = 'translateY(' + (-3 * k).toFixed(2) + 'px)';
    });
    const fb = s.querySelector('.focus');
    if (fb) {
      const sc = 1 + 0.022 * Math.sin(u * 0.9);
      fb.style.transform = 'scale(' + sc.toFixed(4) + ')';
    }
    s.querySelectorAll('.typed').forEach(function(el){
      const txt = el.dataset.text || '', f0 = parseFloat(el.dataset.from || '0'), f1 = parseFloat(el.dataset.to || '1');
      const send = parseFloat(el.dataset.send || '1e9');
      const p = Math.max(0, Math.min(1, (u - f0) / Math.max(0.001, f1 - f0)));
      const typing = u < send;
      const n = typing ? Math.round(p * txt.length) : 0;
      const tx = el.querySelector('.tx');
      if (tx) tx.textContent = txt.slice(0, n);
      // the placeholder belongs to an empty field: it goes on the first letter and comes back only when the field is empty
      const fld = el.parentElement, ph = fld ? fld.querySelector('.ph') : null;
      if (ph) ph.style.opacity = (n > 0 ? '0' : '0.34');
      const cur = el.querySelector('.cur');
      if (cur) {
        const on = u < send && Math.floor(t * 3.4) % 2 === 0;
        cur.style.opacity = on ? '1' : '0';
      }
    });
    s.querySelectorAll('.send[data-press]').forEach(function(btn){
      const at = parseFloat(btn.dataset.press || '0');
      const d = u - at;
      const k = (d >= 0 && d < 0.14) ? 1 - 0.10 * Math.sin(Math.PI * (d / 0.14)) : 1;
      btn.style.transform = 'scale(' + k.toFixed(3) + ')';
    });
    const lr = s.querySelector('.listrun');
    if (lr) {
      const d = parseFloat(lr.dataset.d || '40');
      // a look down the list: it travels and settles, and never quite stops before the cut
      s.querySelectorAll('.row').forEach(function(row, i){
        row.style.marginTop = (-d * (1 - Math.exp(-u * 1.6)) + i * 0).toFixed(2) + 'px';
      });
    }
    const tr = s.querySelector('.threadrun');
    if (tr) {
      const at = parseFloat(tr.dataset.at || '0'), d = parseFloat(tr.dataset.d || '30');
      const k = Math.max(0, Math.min(1, (u - at) / 0.55));
      const th = s.querySelector('.thread');
      if (th) th.style.marginTop = (-d * k).toFixed(2) + 'px';
    }
    const ac = s.querySelector('.appclose');
    if (ac) {
      const k = Math.max(0, Math.min(1, (u - 0.35) / 0.75));
      ac.style.opacity = (1 - k).toFixed(3);
      ac.style.transform = 'scale(' + (1 - 0.04 * k).toFixed(4) + ')';
    }
    const hd = s.querySelector('.head'), cp = s.querySelector('.cap');
    if (cp && s.dataset.capdelay) {
      const cd = parseFloat(s.dataset.capdelay);
      cp.style.opacity = seg(t, a + cd, a + cd + 0.16).toFixed(3);
    }
    [hd, cp].forEach(function(el){
      if(!el) return;
      if(el === cp && s.dataset.capdelay) return;   // the delayed caption is set by its own rule
      const e = seg(t, a + 0.04, a + 0.30);
      // dim before spoken, not gone: a word at 0.3 opacity on cream disappears on a phone in daylight
      el.style.opacity = (0.62 + 0.38 * e).toFixed(3);
      el.style.transform = 'translateY(' + ((1 - e) * 18).toFixed(1) + 'px)';
    });
    s.querySelectorAll('.bub[data-in]').forEach(function(bb){
      const at = parseFloat(bb.dataset.in || '0');
      bb.style.opacity = seg(t, a + at, a + at + 0.14).toFixed(3);
    });
    s.querySelectorAll('.caret').forEach(function(cr){
      const until = parseFloat(cr.dataset.until || '0');
      const typing = (t - a) < until;
      cr.style.opacity = (typing && Math.floor(t * 3.2) % 2 === 0) ? '1' : '0';
    });
    s.querySelectorAll('.tick').forEach(function(tk){
      const d = parseFloat(tk.dataset.at || '0');
      tk.style.opacity = seg(t, a + d, a + d + 0.22).toFixed(3);
    });
    const fl = s.querySelector('.fullflash');
    if(fl){
      const ft = parseFloat(fl.dataset.at || '0');
      // a flash is white for a few frames, not a fade through white
      fl.style.opacity = (t >= a + ft && t <= a + ft + 0.05) ? '1' : '0';
    }
  });
};
window.setTime(0);
"""


def head(text):
    return '<div class="head">%s</div>' % text


def cap(text):
    return '<div class="cap">%s</div>' % text


def phone(inner, who="محمد", caret=None, ph="0.0", typed=None):
    # a caret is only ever drawn while he is actually typing, and it stops the instant the message leaves
    press = ('<div class="send" data-press="%.2f"><i></i></div>' % typed[3]) if typed and len(typed) > 3 else '<div class="send"><i></i></div>'
    field = ('<div class="inbar">' + press + '<div class="field">'
             '<div class="ph">رسالة</div>%s</div></div>'
             % (('<div class="typed" data-text="%s" data-from="%.2f" data-to="%.2f" data-send="%.2f">'
                 '<span class="tx"></span><i class="cur"></i></div>' % typed) if typed else '',
                ))
    return ('<div class="phone drift" data-k="0.45" data-ph="%s"><div class="screen"><div class="notch"></div><div class="bar"></div>' % ph +
            '<div class="av drift" data-k="0.9"><i></i></div><div class="who">%s</div>%s%s</div></div>'
            % (who, inner, field))


def section(n, a, b, body):
    return ('<section class="q%d" data-a="%.3f" data-b="%.3f">%s</section>' % (n, a, b, body))


def beat1(c):
    # a chat list before the conversation: a name and when it was last spoken to. Nothing that has not happened yet.
    rows = ('<div class="row drift" data-k="0.7" data-ph="0.4"><div class="b"></div><div class="n">محمد</div>'
            '<div class="s">أمس</div></div>'
            '<div class="row drift" data-k="0.5" data-ph="2.1" style="top:104px"><div class="b"></div>'
            '<div class="n">محمد</div><div class="s">الأسبوع اللي فات</div></div>'
            # the list is being looked down: it travels and settles, and the two timestamps lean against each other
            '<div class="listrun" data-d="46"></div>')
    inner = '<div class="thread">%s</div>' % rows
    return head('محمد <span class="ac">×</span> محمد') + cap(c) + phone(inner)


def beat2(c):
    # the action is the sentence: «أهلا» is typed letter by letter, the caret rides its end, then it is sent
    inner = ('<div class="thread">'
             '<div class="bub out drift" data-in="1.06" data-k="0.6" data-ph="1.1" style="top:120px">أهلا'
             '<span class="tick" data-at="1.10"><i></i><i></i></span></div></div>')
    return head('أهلا') + cap(c) + phone(inner, caret=1.04, typed=("أهلا", 0.24, 1.02, 1.06), ph="0.4")


def beat3(c):
    inner = ('<div class="thread">'
             '<div class="bub out drift" data-k="0.5" data-ph="0.3" style="top:40px">أهلا</div>'
             '<div class="bub in drift" data-in="1.06" data-k="0.55" data-ph="2.4" style="top:190px">أهلا يا محمد<br>عامل إيه</div>'
             '<div class="typing" data-until="1.06" style="top:300px"><i></i><i></i><i></i></div></div>')
    return head('عامل <span class="ac">إيه</span>') + cap(c) + phone(inner, ph="1.1")


def wall():
    # the light is the clock: warm afternoon, then the cold of a screen in a dark room, then lamplight
    return ('<div class="wallwrap"><div class="wl warm"></div><div class="wl gold"></div><div class="wl amber"></div><div class="wl lamp"></div>'
            '<div class="wsh drift" data-k="0.25" data-ph="1.2"></div></div>')


def feed(rows=12, cycle=5):
    # the strip is one baked image scrolled by background-position; nothing in the DOM moves
    return ''


def beat4(c):
    # WhatsApp closed, TikTok open: the mark names the app as it comes up, then the feed takes over and the light
    # on the wall carries the two hours
    scr = ('<div class="feed scroll" data-v="210" data-period="1250">' + feed() + '</div>'
           '<div class="stb"></div><div class="notch"></div><div class="sbar"></div>'
           '<div class="tkmark">' + TIKTOK + '</div>')
    inner = '<div class="ph2 drift" data-k="0.35" data-ph="0.6" data-rot="-5"><div class="scr">' + scr + '</div></div>'
    return wall() + head('قفل <span class="ac">وفتح</span>') + cap(c) + inner


def beat5(c):
    # the two hours are over: the phone has come back to the front and the scroll is still running under it,
    # while the light finishes what it started - lamplight, carried, not reset
    inner = ('<div class="ph2 drift" data-k="0.3" data-ph="2.4"><div class="scr">'
             '<div class="feed scroll" data-v="95" data-period="1250">%s</div>'
             '<div class="stb"></div><div class="notch"></div><div class="sbar"></div>'
             '</div></div>' % feed())
    return wall() + head('ساعتين') + cap(c) + inner


def beat6(c):
    # the lamplight from the two hours comes into this beat and falls back to the film's cream: the room is arrived
    # in, not switched to
    inner = ('<div class="thread">'
             '<div class="bub out drift" data-k="0.45" data-ph="0.2" style="top:40px">أهلا</div>'
             '<div class="bub in drift" data-k="0.5" data-ph="1.8" style="top:190px">أهلا يا محمد<br>عامل إيه</div>'
             '</div>')
    return ('<div class="carry"><div class="wl lamp"></div></div>'
            + head('لسه <span class="ac">ما ردّش</span>') + cap(c) + phone(inner, caret=9.0, ph="2.2"))


def beat7(c):
    # the punchline is typed the same way the first message was: dry, letter by letter, and then it goes
    inner = ('<div class="thread">'
             '<div class="bub out drift" data-k="0.4" data-ph="0.6" style="top:40px">أهلا</div>'
             '<div class="bub in drift" data-k="0.45" data-ph="2.0" style="top:190px">أهلا يا محمد<br>عامل إيه</div>'
             '<div class="bub out drift" data-in="1.52" data-k="0.5" data-ph="3.2" style="top:420px">الحمدلله'
             '<span class="tick" data-at="1.56"><i></i><i></i></span></div>'
             '<div class="threadrun" data-d="34" data-at="1.52"></div></div>')
    return head('الحمد<span class="ac">لله</span>') + cap(c) + phone(inner, caret=1.50, typed=("الحمدلله", 0.34, 1.46, 1.52), ph="1.7")


def beat8(c):
    # the action is closing: the thread goes out of the app and the screen empties behind it
    inner = ('<div class="thread appclose">'
             '<div class="bub out drift" data-k="0.4" data-ph="0.6" style="top:10px">أهلا</div>'
             '<div class="bub in drift" data-k="0.45" data-ph="2.0" style="top:160px">أهلا يا محمد<br>عامل إيه</div>'
             '<div class="bub out drift" data-k="0.5" data-ph="3.2" style="top:390px">الحمدلله</div></div>')
    return head('قفل') + cap(c) + phone(inner, ph="2.9")


def beat9(c):
    cam = ('<div class="snapcam drift" data-k="0.42" data-ph="1.9"><div class="surface">'
           '<div class="room"></div><div class="wall"></div><div class="floor"></div><div class="edge"></div>'
           '<div class="shade"></div>'
           '<div class="grain"></div>'
           '<div class="vfg drift" data-k="0.5" data-ph="0.4"><div class="vf tl"></div><div class="vf tr"></div></div>'
           '<div class="vfg drift" data-k="0.5" data-ph="0.4"><div class="vf bl"></div><div class="vf br"></div></div>'
           '<div class="focus drift" data-k="0.8"></div>'
           '</div><div class="dock"><div class="flash"><i></i></div><div class="shutter drift" data-k="0.9">' + GHOST + '</div>'
           '<div class="flip drift" data-k="0.7" data-ph="1.4">' + FLIP + '</div></div>'
           '</div><div class="fullflash" data-at="1.05"></div>')
    return head('سيلفي') + cap(c) + cam


BUILD = {1: beat1, 2: beat2, 3: beat3, 4: beat4, 5: beat5, 6: beat6, 7: beat7, 8: beat8, 9: beat9}

sections = []
for b in BEATS:
    n = b["beat"]
    c = next(x for x in caps if x["beat"] == n)
    a, bb = b["t0"], b["t1"]
    if n == 1:
        a = 0.0
    if n in HELD:
        body = ('<div class="held"><div class="lbl">held - the wall is not built</div></div>'
                + head(c["headline"]) + cap(c["text"]))
    else:
        body = BUILD[n](c["text"])
    body = body if n != 2 else body
    sections.append(section(n, a, bb, body).replace('data-a="%.3f"' % a, 'data-a="%.3f" data-capdelay="0.30"' % a) if n == 2
                    else section(n, a, bb, body))

# The page declares its beats, the way the rest of the repo's films do. The gates that read a film's own words -
# the approved-strings gate above all - can then measure this film instead of passing over nothing.
_caps = {c["beat"]: c for c in caps}
BLOCK = {"div", "section", "p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol", "td", "tr", "table"}


def _lines(sec):
    """The words this beat puts on screen, one line of type per entry.

    A line of type is the text of the innermost block that holds it: a word split by an inline span stays one word,
    and a block that only wraps other blocks does not repeat what they say. Lines are then separated by a character
    the approved-strings gate's own pattern breaks on - it joins its fields with a space and strips tags to newlines,
    so anything softer would read a whole screen as one string and the check would mean nothing.
    """
    from html.parser import HTMLParser

    class _G(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack = []          # [tag, parts, has_block_child]
            self.out = []

        def handle_starttag(self, tag, attrs):
            if tag == "br":
                # a break inside a bubble is a line of type ending, not two words meeting
                if self.stack:
                    self.stack[-1][1].append("|")
                return
            if self.stack and tag in BLOCK:
                self.stack[-1][2] = True
            self.stack.append([tag, [], False])

        def handle_endtag(self, tag):
            while self.stack:
                t, buf, has_block = self.stack.pop()
                txt = " ".join("".join(buf).split())
                if txt:
                    if t in BLOCK and not has_block:
                        self.out.append(txt)
                    if self.stack:
                        self.stack[-1][1].append(txt)
                        if t in BLOCK:
                            self.stack[-1][2] = True
                if t == tag:
                    break

        def handle_data(self, data):
            if self.stack:
                self.stack[-1][1].append(data)

    g = _G()
    g.feed(sec)
    g.close()
    out = []
    for ln in g.out:
        if ln and ln not in out:
            out.append(ln)
    return "|".join(out)


BEATS_DECL = "const BEATS = " + json.dumps(
    [{"t0": float(b["t0"]), "t1": float(b["t1"]), "hl": [], "html": _lines(sec)}
     for b, sec in zip(BEATS, sections)], ensure_ascii=False) + ";\n"

html = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>wa_tg_sketch2</title>'
        '<style>' + CSS + '</style></head><body><div id="handle">@mesh3arf.official</div>'
        + "\n".join(sections) + '<script>' + BEATS_DECL + JS.replace('__DUR__', '%.2f' % DUR).replace('__L0__', '%.2f' % 8.36).replace('__L1__', '%.2f' % 13.68) + '</script></body></html>')
open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(html)
print("film.html: %d sections, %.2f s, held %s" % (len(sections), DUR, sorted(HELD)))
