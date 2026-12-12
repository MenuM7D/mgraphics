#!/usr/bin/env python3
"""Build film.html for the chat-apps film: seven beats, two apps, 21.36 seconds.

The world is a choice between two chat apps rather than a product page: the two marks are real and vendored, and every
beat is its own object - a pair of tiles, a balance, the people you know, a search that finds nobody, and at the end
the two tiles again, level. Nothing is drawn that stands for an app; the marks are the apps' own files.

    python3 timing.py voice.wav     # writes timing.json
    python3 mk.py                   # writes film.html from that timing
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(ROOT, "projects", "reel_ref_clone", "film12.html")
ICONS = os.path.join(HERE, "assets", "icons")

KINDS = ["pair", "scale", "people", "search_tg", "search_wa", "safe", "both"]

HEADLINES = [
    ["تليجرام", 'ولا <span class="accent">واتساب</span>'],
    ['اللي <span class="kf">محتاجه</span>', '<span class="accent">أكتر</span>'],
    ["شوف صحابك", 'بيستخدموا <span class="accent">إيه</span>'],
    ["تخش تليجرام", '<span class="accent">مفيش حد</span>'],
    ["ولا واتساب", '<span class="accent">مفيش حد</span>'],
    ['<span class="accent">المضمون</span>', "اللي بيحبو"],
    ["الاتنين", '<span class="accent">بيرفكت</span>'],
]

# the object's own height and the top of the band it sits in, so every object is optically centred on 890 px
BAND = [(740, 300), (730, 320), (675, 430), (675, 384), (675, 384), (710, 360), (716, 348)]


def icon(name, cls="ic", w=None):
    s = open(os.path.join(ICONS, "%s.svg" % name), encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<(title|desc|metadata)\b.*?</\1>", "", s, flags=re.S | re.I)
    m = re.search(r"<svg\b[^>]*>", s)
    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0)).replace("<svg", '<svg class="%s"' % cls, 1)
    out = re.sub(r"\s+", " ", s[:m.start()] + tag + s[m.end():]).strip()
    if w:
        out = out.replace('<svg class="%s"' % cls, '<svg class="%s" style="width:%dpx"' % (cls, w), 1)
    return out


def _cls(parts):
    return " ".join(p for p in parts if p)


def el(role, word, inner, cls=""):
    """an element that arrives on a word: mk.py replaces data-w with the word's measured time"""
    return '<div class="%s" data-w="%s">%s</div>' % (_cls(["el", role, cls]), word, inner)


def leaf(role, word, inner, cls=""):
    """content that is on screen pale from the object's arrival and comes up on its own word"""
    return '<div class="%s" data-w="%s">%s</div>' % (_cls(["lf", role, cls]), word, inner)


NAMES = {"tg": "تليجرام", "wa": "واتساب"}

MARKUP = [
    # 1  the question: the two marks come down, the word between them is the whole film
    ('<div class="b1"><div class="pair">'
     + el("tg", "تليجرام", '<div class="tile"><span class="mk">' + icon("telegram", "ic", 170) + '</span>'
                           '<span class="nm">تليجرام</span></div>')
     + el("mid", "ولا", '<span class="or"></span>')
     + el("wa", "واتساب", '<div class="tile"><span class="mk">' + icon("whatsapp", "ic", 196) + '</span>'
                          '<span class="nm">واتساب</span></div>')
     + '</div></div>'),

    # 2  the balance: what you need more tips it, and the answer is that it comes back level
    ('<div class="b2"><div class="scale">'
     + el("box", "استخدم", '<span class="post"></span><span class="base"></span>'
           '<div class="arm"><span class="bar"></span><span class="pivot"></span>'
           '<span class="hanger a"><i class="rope"></i><span class="dish">'
           + icon("telegram", "ic", 74) + '</span></span>'
           '<span class="hanger b"><i class="rope"></i><span class="dish">'
           + icon("whatsapp", "ic", 84) + '</span></span></div>')
     + '</div></div>'),

    # 3  your people, as dots that end up on one side of the panel
    ('<div class="b3"><div class="ppl">'
     + '<span class="ring"></span>'
     + el("g1", "صحابك", "".join(
         '<span class="dot" data-sx="%d" data-sy="%d" data-ex="%d" data-ey="%d">%s</span>'
         % (sx, sy, ex, ey, ch) for sx, sy, ex, ey, ch in
         [(52, 60, 300, 40, "أ"), (168, 150, 396, 40, "م"), (36, 246, 492, 40, "ك")]))
     + el("g2", "وقرايبك", "".join(
         '<span class="dot" data-sx="%d" data-sy="%d" data-ex="%d" data-ey="%d">%s</span>'
         % (sx, sy, ex, ey, ch) for sx, sy, ex, ey, ch in
         [(120, 40, 300, 144, "س"), (222, 274, 396, 144, "ن")]))
     + el("g3", "والناس", "".join(
         '<span class="dot" data-sx="%d" data-sy="%d" data-ex="%d" data-ey="%d">%s</span>'
         % (sx, sy, ex, ey, ch) for sx, sy, ex, ey, ch in
         [(268, 86, 492, 144, "ر"), (66, 306, 300, 248, "ه"), (306, 200, 396, 248, "ط")]))
     + '</div></div>'),

    # 4  the search that finds nobody: the Telegram sheet, full of its own content, with one answer
    ('<div class="b4"><div class="sheet">'
     + el("box", "تليجرام", '<div class="hd"><span class="mk">' + icon("telegram", "ic", 56) + '</span>'
           '<span class="nm">تليجرام</span><span class="tag">بحث</span></div>'
           + leaf("fld", "وتلاقي", '<div class="fld">' + icon("search", "ic", 34)
                  + '<span class="q">صحابك</span></div>')
           + leaf("res", "مفيش", '<div class="res"><span class="slot"></span><span class="t">مفيش حد</span></div>'))
     + '</div></div>'),

    # 5  the same search on the other app, and the same answer
    ('<div class="b5"><div class="sheet">'
     + el("box", "واتساب", '<div class="hd"><span class="mk">' + icon("whatsapp", "ic", 62) + '</span>'
           '<span class="nm">واتساب</span><span class="tag">بحث</span></div>'
           + leaf("fld", "وتلاقي", '<div class="fld">' + icon("search", "ic", 34)
                  + '<span class="q">قرايبك</span></div>')
           + leaf("res", "مفيش", '<div class="res"><span class="slot"></span><span class="t">مفيش حد</span></div>'))
     + '</div></div>'),

    # 6  the safe one is the one that already has your people in it
    ('<div class="b6"><div class="safe">'
     + el("box", "استخدم", '<div class="col"><span class="av">'
           '<span class="d">أ</span><span class="d">م</span><span class="d">ك</span><span class="d">س</span>'
           '</span><span class="ttl">المضمون</span><span class="sub">الناس اللي حواليك</span></div>')
     + '<span class="chk">' + icon("check", "ic", 56) + '</span>'
     + '</div></div>'),

    # 7  the two of them again, level, at the same size: as chat apps both are perfect
    ('<div class="b7">'
     + el("pair", "هما", '<div class="tile"><span class="mk">' + icon("telegram", "ic", 170) + '</span>'
                          '<span class="nm">تليجرام</span></div>'
                          '<div class="tile"><span class="mk">' + icon("whatsapp", "ic", 196) + '</span>'
                          '<span class="nm">واتساب</span></div>')
     + '<div class="chips">'
     + '<span class="chip sh">شات</span><span class="chip tw">تواصل</span></div></div>'),
]

SUBJECTS_ALL = [
    {"name": "Telegram", "kind": "LOGO", "file": "assets/icons/telegram.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/8/82/Telegram_logo.svg",
     "licence": "trademark, shown as the mark itself", "date": "2026-12-12"},
    {"name": "WhatsApp", "kind": "LOGO", "file": "assets/icons/whatsapp.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg",
     "licence": "trademark, shown as the mark itself; the decorative drop shadow removed, the mark unchanged",
     "date": "2026-12-12"},
]

CSS = """
/* the film's accent: the top strip's dash, the accent word and the divider all read from here */
html, body { --accent: #7C28E4; }
.hl .accent { color:#7C28E4; }
.el { opacity:0; }
.lf { opacity:0; }

/* the caption is one wide line on the ground, with a shadow instead of a pill: no box, no padding, no fill */
#capwrap { top:1372px; height:97px; }
#pill { width:1080px !important; background:transparent !important; box-shadow:none !important; border:0 !important;
  border-radius:0 !important; overflow:visible !important; }

/* 1  the two marks, and the word between them */
.b1 { position:absolute; left:16px; right:16px; top:900px; height:300px; display:flex; align-items:center;
  justify-content:center; }
.b1 .pair { display:flex; align-items:center; gap:34px; }
.tile { width:300px; height:300px; border-radius:76px; background:#FEFBFA; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:12px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.tile .mk { display:flex; align-items:center; justify-content:center; height:178px; }
.tile .mk svg { display:block; height:auto; }
.tile .nm { font-family:"Kufi",sans-serif; font-weight:700; font-size:34px; color:#3B322B; }
.or { display:block; width:5px; height:152px; border-radius:3px; background:#7C28E4; }

/* 2  the balance: a beam with the two marks as its weights, and the answer is that it comes back level */
.b2 { position:absolute; left:16px; right:16px; top:880px; height:320px; display:flex; align-items:center;
  justify-content:center; }
.scale { position:relative; width:800px; height:320px; }
.scale .base { position:absolute; left:50%; margin-left:-120px; bottom:0; width:240px; height:16px;
  border-radius:8px; background:#B9A38C; }
.scale .post { position:absolute; left:50%; margin-left:-10px; bottom:14px; width:20px; height:248px;
  border-radius:10px; background:#B9A38C; }
.scale .arm { position:absolute; left:0; right:0; top:58px; height:18px; transform-origin:50% 50%; }
.scale .bar { position:absolute; left:0; right:0; top:0; height:18px; border-radius:9px; background:#171211; }
.scale .pivot { position:absolute; left:50%; margin-left:-17px; top:-9px; width:34px; height:34px;
  border-radius:17px; background:#7C28E4; }
/* the two dishes hang from the ends of the beam on their own ropes, and each stays upright as the beam turns */
.scale .hanger { position:absolute; top:9px; width:184px; display:flex; flex-direction:column; align-items:center;
  transform-origin:50% 0; }
.scale .hanger.a { left:-34px; }
.scale .hanger.b { right:-34px; }
.scale .rope { display:block; width:4px; height:54px; border-radius:2px; background:#B9A38C; }
.scale .dish { display:flex; align-items:flex-end; justify-content:center; width:184px; height:88px;
  padding-bottom:13px; border-radius:10px 10px 92px 92px / 10px 10px 64px 64px; background:#FEFBFA;
  box-shadow:0 18px 40px rgba(120,78,48,0.15), inset 0 0 0 2px rgba(24,30,20,0.07); }
.scale .dish svg { display:block; height:auto; }

/* 3  your people: eight of them, scattered, and the ones you know end up on one side */
.b3 { position:absolute; left:16px; right:16px; top:800px; height:400px; display:flex; align-items:center;
  justify-content:center; }
.ppl { position:relative; width:660px; height:400px; border-radius:44px; background:#FEFBFA;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.ppl .el { position:absolute; inset:0; }
.ppl .dot { position:absolute; width:96px; height:96px; border-radius:48px; background:#F7F0E7;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.07); display:flex; align-items:center; justify-content:center;
  font-family:"Cairo",sans-serif; font-weight:900; font-size:34px; color:#3B322B; }
.ppl .ring { position:absolute; left:276px; top:16px; width:336px; height:352px; border-radius:60px;
  box-shadow:0 0 0 4px rgba(124,40,228,0.45); opacity:0; }

/* 4 and 5  the search that finds nobody: the sheet is full of its own content, and the answer is the row */
.b4, .b5 { position:absolute; left:16px; right:16px; top:870px; height:330px; display:flex; align-items:center;
  justify-content:center; }
.sheet { position:relative; width:700px; height:330px; border-radius:40px; background:#FEFBFA;
  padding:26px 30px; display:flex; flex-direction:column; gap:18px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.sheet .hd { display:flex; align-items:center; gap:14px; height:66px; }
.sheet .hd .mk { width:62px; height:62px; display:flex; align-items:center; justify-content:center; }
.sheet .hd .mk svg { display:block; height:auto; }
.sheet .hd .nm { font-family:"Cairo",sans-serif; font-weight:900; font-size:36px; color:#171211; }
.sheet .hd .tag { margin-inline-start:auto; font-family:"Kufi",sans-serif; font-weight:700; font-size:24px;
  color:#6E625A; background:#F1E9E0; padding:8px 18px; border-radius:18px; }
.sheet .fld { height:74px; border-radius:26px; background:#F7F0E7; display:flex; align-items:center; gap:12px;
  padding:0 22px; }
.sheet .fld svg { color:#8A7C70; display:block; }
.sheet .fld .q { font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; color:#3B322B; }
.sheet .res { height:96px; border-radius:26px; background:#F7F0E7; display:flex; align-items:center; gap:16px;
  padding:0 22px; }
.sheet .res .slot { width:54px; height:54px; border-radius:27px; box-shadow:inset 0 0 0 3px rgba(110,98,90,0.32); }
.sheet .res .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:32px; color:#8A7C70; }

/* 6  the safe one: the people you already have, and the check lands on it */
.b6 { position:absolute; left:16px; right:16px; top:840px; height:360px; display:flex; align-items:center;
  justify-content:center; }
.safe { position:relative; width:720px; height:360px; border-radius:52px; background:#FEFBFA;
  display:flex; align-items:center; gap:26px; padding:0 44px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.safe .col { display:flex; flex-direction:column; gap:10px; align-items:flex-start; }
.safe .av { display:flex; align-items:center; }
.safe .d { width:76px; height:76px; border-radius:38px; background:#F7F0E7; margin-inline-start:-18px;
  display:flex; align-items:center; justify-content:center; font-family:"Cairo",sans-serif; font-weight:900;
  font-size:30px; color:#3B322B;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.07), 0 0 0 4px #FEFBFA; }
.safe .av .d:first-child { margin-inline-start:0; }
.safe .ttl { font-family:"Cairo",sans-serif; font-weight:900; font-size:48px; color:#171211; }
.safe .sub { font-family:"Kufi",sans-serif; font-weight:700; font-size:27px; color:#6E625A; }
.safe .chk { margin-inline-start:auto; width:112px; height:112px; border-radius:56px; background:#7C28E4;
  display:flex; align-items:center; justify-content:center; opacity:0; }

/* 7  the two of them again, level and at the same size */
.b7 { position:absolute; left:16px; right:16px; top:852px; height:348px; display:flex; flex-direction:column;
  align-items:center; justify-content:center; }
.b7 .el.pair { display:flex; gap:60px; align-items:center; }
.b7 .chips { display:flex; gap:14px; margin-top:24px; }
.b7 .chip { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#3B322B; background:#F7F0E7;
  padding:10px 24px; border-radius:20px; opacity:0; }
"""

APPLY = r"""
function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i], c = b.c || {};
  const q = function(s){ return iRoot.querySelector(s); };
  const qa = function(s){ return Array.from(iRoot.querySelectorAll(s)); };

  /* every .el is an object or a group of them, and it arrives on the word that names it */
  qa(".el").forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const a = easeOut(seg(t, at, 0.32));
    e.style.opacity = a.toFixed(3);
    e.style.transform = b.reserve ? "none" : "translateY(" + ((1-a)*-46).toFixed(1) + "px)";
  });
  /* .lf is content the object carries from its first frame: real, pale, and up to full strength on its own word */
  qa(".lf").forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const a = easeOut(seg(t, at, 0.30));
    e.style.opacity = (0.78 + 0.22*a).toFixed(3);
  });

  if(b.kind === "scale"){
    const arm = q(".arm");
    if(arm){
      const tip = easeOut(seg(t, c.tip, 0.30));
      const back = easeOut(seg(t, c.back, 0.44));
      const over = Math.sin(Math.PI*seg(t, c.back, 0.44));
      const ang = -6.5*tip + 6.5*back + 1.1*over;
      arm.style.transform = "rotate(" + ang.toFixed(3) + "deg)";
      qa(".hanger").forEach(function(h){ h.style.transform = "rotate(" + (-ang).toFixed(3) + "deg)"; });
    }
  }

  if(b.kind === "people"){
    const gt = c.gather, st = c.settle;
    qa(".dot").forEach(function(d, n){
      const g = easeOut(seg(t, gt + n*0.05, 0.80));
      const x = (+d.dataset.sx) + ((+d.dataset.ex) - (+d.dataset.sx))*g;
      const y = (+d.dataset.sy) + ((+d.dataset.ey) - (+d.dataset.sy))*g;
      const dip = 7*Math.sin(Math.PI*seg(t, st, 0.34));
      d.style.left = x.toFixed(1) + "px";
      d.style.top = (y + dip).toFixed(1) + "px";
    });
    const ring = q(".ring");
    if(ring){ ring.style.opacity = (0.85*easeOut(seg(t, st, 0.34))).toFixed(3); }
  }

  if(b.kind === "safe"){
    const chk = q(".chk");
    if(chk){
      const p = easeOut(seg(t, c.check, 0.34));
      chk.style.opacity = p.toFixed(3);
      chk.style.transform = "scale(" + (0.55 + 0.45*p).toFixed(3) + ")";
    }
  }

  if(b.kind === "both"){
    const pair = q(".pair");
    if(pair){ pair.style.gap = (60 - 24*easeOut(seg(t, c.level, 0.40))).toFixed(1) + "px"; }
    [["sh", c.chip0], ["tw", c.chip1]].forEach(function(kv){
      const ch = q(".chip." + kv[0]);
      if(!ch) return;
      const a = easeOut(seg(t, kv[1], 0.28));
      ch.style.opacity = a.toFixed(3);
      ch.style.transform = "translateY(" + ((1-a)*18).toFixed(1) + "px)";
    });
    const pf = easeOut(seg(t, c.perfect, 0.36));
    qa(".tile").forEach(function(tl){
      tl.style.transform = "translateY(" + (-10*pf).toFixed(1) + "px)";
      tl.style.boxShadow = "0 0 0 " + (4.5*pf).toFixed(1) + "px rgba(124,40,228," + (0.55*pf).toFixed(2) +
        "), 0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06)";
    });
  }
}
"""

# the word each special motion happens on, per beat
CUES = {
    2: {"tip": "محتاجه", "back": "أكتر"},
    3: {"gather": "بيستخدموا", "settle": "واستقر"},
    6: {"check": "المضمون"},
    7: {"chip0": "شات", "chip1": "وتواصل", "level": "الاتنين", "perfect": "بيرفكت"},
}
# beat 2 fades rather than drops: a transform on the wrapper makes it the containing block for the
# balance stand, which would put the base and the stem at the top of the object instead of under it
RESERVE = {1: False, 2: True, 3: False, 4: True, 5: True, 6: True, 7: False}
# where each beat's push starts. It is the beat's own camera move; the times are placed so the cue it takes from the
# table (a tail, +120 ms) never lands within 0.1 s of another cue.
PUSH = [0.60, 3.315, 5.38, 10.245, 13.415, 15.43, 18.53]


def words_global(tm):
    """timing.json holds one entry per script line; the film wants one flat word list and one span per line"""
    words, beats = [], []
    for ln in tm["lines"]:
        first = len(words)
        for w in ln["words"]:
            words.append({"w": w["w"], "s": w["s"], "e": w["e"]})
        beats.append({"i": ln["i"] - 1, "t0": ln["t0"], "t1": ln["t1"],
                      "first_word": first, "last_word": len(words) - 1})
    return words, beats


def chunks_for(tm):
    """caption lines: a new line at every measured pause of 0.20 s or more, three to six words a line"""
    words = tm["words"]
    pauses = tm["pauses"]
    lines, start = [], 0
    for s, e in pauses:
        cut = None
        for k in range(start, len(words) - 1):
            if words[k]["e"] <= s and words[k + 1]["s"] >= e:
                cut = k + 1
                break
        if cut is None or cut <= start:
            continue
        lines.append((start, cut))
        start = cut
    lines.append((start, len(words)))
    out = []
    for a, b in lines:
        n = b - a
        parts = 1 if n <= 6 else 2 if n <= 11 else 3
        k, per = a, -(-n // parts)
        while k < b:
            j = min(b, k + per)
            out.append({"first": k, "start": words[k]["s"], "w": [w["w"] for w in words[k:j]]})
            k = j
    return out


ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")
TRAP_HAA = re.compile("[\u0647]")
TRAP_NUN = re.compile("\u0646(?=\u064A)")


def write_config(beats, lines):
    """Declare the film to the sourcing gate: one scene per beat, its script, its composition, its image decisions."""
    scenes = []
    for k, b in enumerate(beats):
        n = k + 1
        line = lines[k] if k < len(lines) else ""
        scenes.append({"beat": n, "kind": b["kind"], "comp": "scenes/beat_%d.html" % n,
                       "text": " ".join(HEADLINES[k]) + " " + line.strip(), "subjects": SUBJECTS_ALL})
    json.dump({"film": "film.html", "image_policy": "smart", "scenes": scenes},
              open(os.path.join(HERE, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def write_declarations(beats, tm, lines):
    for d in ("build", "content", "scenes"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    starts = [round(b["t0"], 3) for b in beats]
    durs = [round(b["t1"] - b["t0"], 3) for b in beats]
    json.dump({"fps": 60, "starts": starts, "durs": durs, "lead": [0.0] * len(beats),
               "total": round(tm["dur"], 3)},
              open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf-8"), indent=1)
    acts, seen = [], set()
    for k, b in enumerate(beats):
        n = k + 1
        open(os.path.join(HERE, "scenes", "beat_%d.html" % n), "w", encoding="utf-8").write(b["html"])
        acts.append({"id": "b%d" % n, "start": starts[k], "end": round(starts[k] + durs[k], 3), "dur": durs[k],
                     "text": (lines[k] if k < len(lines) else "").strip()})
        for m in ARABIC_RUN.findall(re.sub(r"<[^>]*>", "\n", b["html"])):
            m = " ".join(m.split()).strip(" .-")
            if len(m) > 1:
                seen.add(m)
    json.dump({"audio": "voice", "duration": round(tm["dur"], 3), "acts": acts},
              open(os.path.join(HERE, "content", "acts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"status": "built for the owner to watch; not approved for publishing",
               "approved": [], "experiment": sorted(seen)},
              open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def write_gate_decls(beats, tm):
    """The two declarations the motion gates read: the stage objects, and what each element waits for."""
    objs = [
        {"beat": 1, "name": "the pair of app tiles", "selector": ".b1 .tile", "w": 300, "h": 300, "radius": 76},
        {"beat": 2, "name": "the balance beam", "selector": ".b2 .bar", "w": 800, "h": 18, "radius": 9},
        {"beat": 3, "name": "the people panel", "selector": ".b3 .ppl", "w": 660, "h": 400, "radius": 44},
        {"beat": 4, "name": "the search sheet", "selector": ".b4 .sheet", "w": 700, "h": 330, "radius": 40},
        {"beat": 5, "name": "the same sheet on the other app", "selector": ".b5 .sheet", "w": 700, "h": 330,
         "radius": 40},
        {"beat": 6, "name": "the safe card", "selector": ".b6 .safe", "w": 720, "h": 360, "radius": 52},
        {"beat": 7, "name": "the pair again", "selector": ".b7 .tile", "w": 300, "h": 300, "radius": 76},
    ]
    json.dump({"note": "one stage object per beat, declared so object_gate can check the numbers against the CSS",
               "objects": objs}, open(os.path.join(HERE, "gates", "objects.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    decls = []
    for k, b in enumerate(beats):
        for role, t in sorted(list(b["roles"].items()) + list(b["leaves"].items()), key=lambda kv: kv[1]):
            # the declaration covers the motion that is really there: an .el arrives over 0.32 s and an .lf over
            # 0.30 s (film.html, applyAnim), and after that it holds. Declaring the whole beat as the motion window
            # told phrase_gate the element moved for seconds when it moved for a third of one, which is the failure
            # it reported; the window is now the entrance itself.
            entrance = 0.30 if role in b["leaves"] else 0.32
            decls.append({"beat": k + 1, "selector": ".b%d .%s.%s"
                          % (k + 1, "lf" if role in b["leaves"] else "el", role), "kind": role,
                          "t0": round(b["t0"], 3), "trigger": round(t, 3),
                          "trigger_name": "the word that names it", "active_end": round(b["t1"], 3),
                          "motion_start": round(t, 3), "motion_end": round(t + entrance, 3),
                          "prop": "opacity" if (role in b["leaves"] or b.get("reserve")) else "transform",
                          "why": "arrives on its own word: the move is its %.2f s entrance" % entrance,
                          "moves": False})
    json.dump({"note": "every animated element, with the word it waits for: trigger_gate samples each one from the "
                       "beat's start to its trigger and fails if it moves early",
               "new_components": [{"kind": k, "why": w} for k, w in [
                   ("pair", "two app tiles and the word between them"),
                   ("scale", "a beam with the two marks as its weights"),
                   ("people", "a panel of dots that gather to one side"),
                   ("search_tg", "a search sheet that answers with nobody, Telegram"),
                   ("search_wa", "the same sheet on WhatsApp"),
                   ("safe", "the people you already have, with a check landing on it"),
                   ("both", "the two tiles level, at the same size, with their two labels")]],
               "film": "film.html", "decls": decls},
              open(os.path.join(HERE, "gates", "motion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# what each motion of the film IS: the type the table knows, and the family this film names for it
MOTION_TYPE = {
    # the family each motion takes, from the nine the table holds. Chosen for spread as well as sense: the variety gate
    # caps a family at 40% of the film's cues, and a film where everything is a tail is a film with one sound.
    "tg": ("appears", "whoosh"), "wa": ("appears", "whoosh"), "mid": ("text_change", "tick"),
    "box": ("appears", "tail"), "g1": ("appears", "swish"), "g2": ("appears", "swish"), "g3": ("appears", "swish"),
    "pair": ("appears", "whoosh"),
    "tip": ("moves", "knock"), "back": ("moves", "knock"), "gather": ("moves", "whoosh"), "level": ("moves", "knock"),
    "settle": ("state_swap", "knock"), "check": ("state_swap", "impact"), "perfect": ("state_swap", "subdrop"),
    "fld": ("text_change", "tick"), "res": ("text_change", "tick"),
    "chip0": ("text_change", "tick"), "chip1": ("text_change", "tick"),
    "push": ("camera_push", "tail"),
}
# a beat's own object is not always the same kind of thing: the balance takes a contact, the sheets take air
FAMILY_OVERRIDE = {(2, "box"): "knock"}

MOTION_LABEL = {
    "tg": "the Telegram tile", "wa": "the WhatsApp tile", "mid": "the word between the two marks",
    "box": "the beat's own object", "g1": "the friends", "g2": "the relatives", "g3": "the people close by",
    "pair": "both tiles, together", "tip": "the beam tips to the one you need more",
    "back": "the beam comes back level", "gather": "the dots gather to one side",
    "settle": "the column settles", "check": "the check lands", "perfect": "both tiles take the accent",
    "fld": "the search field comes up", "res": "the answer row comes up",
    "chip0": "the chat label", "chip1": "the talk label", "level": "the two tiles come level",
    "push": "the beat's object grows under its own beat",
}


def write_motions(beats):
    """Every motion the film makes, in the table's terms, for engine/motion_sound.py to score."""
    out = []
    for k, b in enumerate(beats):
        items = ([(t, role) for role, t in b["roles"].items()]
                 + [(t, role) for role, t in b["leaves"].items()]
                 + [(t, key) for key, t in b["c"].items()])
        items = items + [(b["push"], "push")]
        for t, key in sorted(items):
            mtype, fam = MOTION_TYPE[key]
            fam = FAMILY_OVERRIDE.get((k + 1, key), fam)
            out.append({"t": round(t, 3), "type": mtype, "family": fam,
                        "label": "beat %d %s" % (k + 1, MOTION_LABEL[key])})
    json.dump({"film": "chat_apps", "motions": out},
              open(os.path.join(HERE, "build", "decl_motions.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return out


def main():
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    words, beat_spans = words_global(tm)
    tm["words"] = words
    tm["beats"] = beat_spans
    assert len(beat_spans) == len(KINDS), (len(beat_spans), len(KINDS))
    lines = [ln["text"] for ln in tm["lines"]]

    def word_time(span, w):
        for x in words[span["first_word"]:span["last_word"] + 1]:
            if re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", x["w"]) == w:
                return x["s"]
        raise SystemExit("no word %r in beat %d" % (w, span["i"] + 1))

    beats, roles_all = [], []
    for i, (kind, span) in enumerate(zip(KINDS, beat_spans)):
        html = MARKUP[i]
        roles = {}
        for w in set(re.findall(r'data-w="([^"]+)"', html)):
            t = word_time(span, w)
            html = html.replace('data-w="%s"' % w, 'data-t="%.3f"' % t)
        leaves = {}
        for m in re.finditer(r'class="(el|lf) ([a-z0-9]+)" data-t="([0-9.]+)"', html):
            (roles if m.group(1) == "el" else leaves)[m.group(2)] = float(m.group(3))
        cues = {}
        for key, w in CUES.get(i + 1, {}).items():
            cues[key] = round(word_time(span, w), 3)
        beats.append({"t0": span["t0"], "t1": span["t1"], "push": PUSH[i], "fw": span["first_word"], "hl": HEADLINES[i],
                      "html": html, "kind": kind, "reserve": RESERVE[i + 1], "c": cues, "roles": roles,
                      "leaves": leaves})
        roles_all += [(i + 1, r) for r in roles]

    engine = open(ENGINE, encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", engine, re.S).group(1)
    stage = "\n".join(r for r in re.split(r"(?<=\})\s*", style) if r.strip() and not re.search(r"\.b[1-7]\b", r))

    js = re.search(r"<script>(.*)</script>", engine, re.S).group(1)
    js = js.replace("const W = 0.18;", "const W = 0.30;")
    js = js.replace("""    const w1 = Math.ceil(wrap.scrollWidth);
    wrap.style.width = w1 + "px";""",
"""    let w1 = Math.ceil(wrap.scrollWidth);
    wrap.style.width = w1 + "px";
    for(let k=0;k<10;k++){
      if(wrap.scrollWidth <= w1 + 1) break;
      const f = parseFloat(wrap.style.fontSize), g = parseFloat(wrap.style.gap);
      wrap.style.fontSize = (f*0.95).toFixed(1) + "px";
      wrap.style.gap = (g*0.95).toFixed(1) + "px";
      w1 = Math.ceil(wrap.scrollWidth);
      wrap.style.width = w1 + "px";
    }""")
    js = js.replace("""  const outO = Math.max(0, 1 - ph/0.5);
  const inO  = (prev === i) ? 1 : Math.max(0, (ph - 0.50)/0.50);""",
"""  const outO = (prev === i) ? 1 : (1 - ph);
  const inO  = (prev === i) ? 1 : Math.min(1, ph * 1.7);
  const hlIn = (prev === i) ? 1 : (ph >= 0.62 ? 1 : 0);
  const hlOut = (prev === i) ? 1 : (ph >= 0.62 ? 0 : Math.max(0, 1 - ph / 0.62));""")
    js = js.replace("gi.style.opacity = inO.toFixed(4); ii.style.opacity = inO.toFixed(4);",
                    "gi.style.opacity = hlIn.toFixed(4); ii.style.opacity = inO.toFixed(4);")
    js = js.replace("gp.style.opacity = outO.toFixed(4); ip.style.opacity = outO.toFixed(4);",
                    "gp.style.opacity = hlOut.toFixed(4); ip.style.opacity = outO.toFixed(4);")
    assert "const W = 0.30;" in js and "hlIn" in js

    js = re.sub(r"function buildLayer\(name, i\)\{.*?\n\}\n",
                "function buildLayer(name, i){\n"
                "  const g = document.getElementById(\"g\"+name), inn = document.getElementById(\"in\"+name);\n"
                "  const b = BEATS[i];\n"
                "  g.querySelector(\".l1\").innerHTML = b.hl[0];\n"
                "  g.querySelector(\".l2\").innerHTML = b.hl[1];\n"
                "  inn.innerHTML = b.html;\n"
                "  Array.from(g.querySelectorAll(\".hl\")).forEach((el,k)=>{ el.style.top = (412 + (k ? 113 : 0)) + \"px\"; });\n"
                "  built[name] = i;\n}\n", js, flags=re.S)
    i0 = js.index("function applyAnim(")
    depth, j = 0, js.index("{", i0)
    while j < len(js):
        if js[j] == "{":
            depth += 1
        elif js[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    js = js[:i0] + APPLY.strip() + js[j + 1:]
    js = re.sub(r'const ICON_\w+ = ".*?";\n', "", js, flags=re.S)
    assert "ICON_" not in js, "an icon constant survived and is not drawn by this film"
    # caption contrast: future words darker, the current word marked, the pill edged so it separates
    js = js.replace('if(t < st) c = "rgb(201,190,180)";', 'if(t < st) c = "rgb(96,92,88)";')
    js = js.replace("    sp.style.color = c;",
                    '    sp.style.color = c;\n    sp.style.boxShadow = (gi === cur) ? "inset 0 -0.17em 0 rgba(124,40,228,.55)" : "none";')
    # the caption line is centred on the frame and carries a shadow, so it needs no box behind it
    old_wrap = ("position:absolute;top:0;bottom:0;inset-inline-end:${PAD}px;display:flex;align-items:center;"
                "justify-content:flex-end;gap:${GAP}px;opacity:0;font-family:Kufi;font-weight:700;font-size:45px;"
                "line-height:1;color:#171211;white-space:nowrap;")
    new_wrap = ("position:absolute;top:0;bottom:0;left:0;right:0;display:flex;align-items:center;"
                "justify-content:center;gap:${GAP}px;opacity:0;font-family:Kufi;font-weight:700;font-size:45px;"
                "line-height:1;color:#171211;white-space:nowrap;"
                "text-shadow:0 2px 0 rgba(255,252,248,0.95), 0 6px 18px rgba(120,78,48,0.38);")
    assert old_wrap in js, "the caption wrap changed: the no-box caption would not be centred"
    js = js.replace(old_wrap, new_wrap)
    js = js.replace("const MAXPILL = 660, PAD = 41, GAP = 12, FONT = '700 45px Kufi';",
                    "const MAXPILL = 940, PAD = 41, GAP = 12, FONT = '700 45px Kufi';")
    # a word with a trapped join is set in Kufi inside the same line (docs/ARABIC_FONT_TRAPS.md)
    traps = sorted({w for w in (x["w"] for x in words) if TRAP_HAA.search(w) or TRAP_NUN.search(w)})
    js = js.replace('const KUFI_WORDS = new Set(["في","الشات","فيها"]);',
                    "const KUFI_WORDS = new Set(%s);" % json.dumps([re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", t)
                                                                   for t in traps], ensure_ascii=False))
    assert "KUFI_WORDS = new Set(" in js
    js = js + r"""
/* the push: every beat's object grows from 100% to 102% across its own beat, from the beat's push time to its end.
   It is a camera move on the object, not a device drawn beside it. */
(function(){
  const f = window.setTime;
  window.setTime = function(t){
    f(t);
    BEATS.forEach(function(b, k){
      const el = document.querySelector(".b" + (k + 1));
      if(!el) return;
      const p = Math.max(0, Math.min(1, (t - b.push) / Math.max(0.2, b.t1 - b.push)));
      el.style.transformOrigin = "50% 42%";
      el.style.transform = "scale(" + (1 + 0.02*p).toFixed(5) + ")";
    });
  };
})();
"""
    js = re.sub(r"const BEATS = \[.*?\];\nconst WORDS",
                "const BEATS = " + json.dumps(beats, ensure_ascii=False) + ";\nconst WORDS", js, flags=re.S)
    js = re.sub(r"const WORDS = \[.*?\];\nconst CHUNKS_ALL",
                "const WORDS = " + json.dumps([{"w": w["w"], "s": w["s"]} for w in words],
                                              ensure_ascii=False) + ";\nconst CHUNKS_ALL", js, flags=re.S)
    js = re.sub(r"const CHUNKS_ALL = (\[.*?\])\.flat\(\);",
                "const CHUNKS_ALL = " + json.dumps(chunks_for(tm), ensure_ascii=False) + ";", js, flags=re.S)

    body = engine[engine.index("<body>"):engine.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>chat apps</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)
    write_config(beats, lines)
    write_declarations(beats, tm, lines)
    write_gate_decls(beats, tm)
    motions = write_motions(beats)
    print("film.html: %d beats, %d words, %.2f s, %d caption chunks, %d motions, Kufi words %s"
          % (len(beats), len(words), tm["dur"], len(chunks_for(tm)), len(motions), traps))
    for k, b in enumerate(beats):
        print("  beat %d %-9s %6.3f-%6.3f  roles %s  cues %s"
              % (k + 1, b["kind"], b["t0"], b["t1"],
                 ", ".join("%s@%.2f" % (r, t) for r, t in sorted(
                     list(b["roles"].items()) + list(b["leaves"].items()), key=lambda kv: kv[1])),
                 ", ".join("%s@%.2f" % (kk, vv) for kk, vv in b["c"].items())))


if __name__ == "__main__":
    main()
