#!/usr/bin/env python3
"""Build film.html for the NVIDIA 72-datasets film: seven beats in a data archive.

The engine (frame, headline, karaoke caption, level meter, the cross-fade clock, setTime/__boot) is the pipeline from
the approved film. The world is new: a data archive - shelves, cards waiting to be pulled, one light from above,
white and light grey with NVIDIA green as the only accent. Real marks only: the NVIDIA eye, the Hugging Face face,
and the Lucide icons for the four domains. Every element that arrives carries the word that brings it.

    python3 timing.py /downloads/voice.wav     # writes timing.json and env.json
    python3 mk.py                              # writes film.html from that timing
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(ROOT, "projects", "reel_ref_clone", "film12.html")
ICONS = os.path.join(HERE, "assets", "icons")

KINDS = ["profile", "pipeline", "domains", "split", "published", "licences", "ask"]

HEADLINES = [
    ["إنفيديا نزّلت", '<span class="accent">72 داتاسيت</span>'],
    ["الرقم لوحده", '<span class="accent">مش الحكاية</span>'],
    ["الداتا على", '<span class="accent">4 مجالات</span>'],
    ["نص حقيقي", 'و<span class="accent">نص مولّد</span>'],
    ["مش كله", '<span class="accent">نزل</span>'],
    ["كل داتا", 'و<span class="accent">رخصتها</span>'],
    ["أنهي داتا", '<span class="accent">بأي رخصة</span>'],
]


def icon(name, cls="ic"):
    s = open(os.path.join(ICONS, "%s.svg" % name), encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    m = re.search(r"<svg\b[^>]*>", s)
    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0)).replace("<svg", '<svg class="%s"' % cls, 1)
    return re.sub(r"\s+", " ", s[:m.start()] + tag + s[m.end():]).strip()


def el(word, inner, cls=""):
    """an element that arrives on a word: mk.py replaces data-w with the word's time"""
    return '<div class="el %s" data-w="%s">%s</div>' % (cls, word, inner)


MARKUP = [
    # 1  the profile page itself: the address, the brand, the count, and the datasets named
    ('<div class="b1"><div class="win">'
     '<div class="addr"><span class="lock"></span><span class="url">huggingface.co/nvidia</span>'
     '<span class="fav">' + icon("huggingface") + '</span></div>'
     '<div class="prof"><span class="brand">' + icon("nvidia_wordmark") + '</span>'
     '<span class="handle">nvidia</span></div>'
     + el("نزّلت", '<span class="count"><b>72</b><i>داتاسيت</i></span>', "num")
     + el("هاجينج", '<span class="drow"><i class="dic">' + icon("database") + '</i><b>Nemotron-CC-v2</b><em>dataset</em></span>', "r1")
     + el("نفس", '<span class="drow"><i class="dic">' + icon("database") + '</i><b>Nemotron-CC-Math-v1</b><em>dataset</em></span>', "r2")
     + el("Nemotron", '<span class="drow"><i class="dic">' + icon("database") + '</i><b>Nemotron-Pretraining-Code-v3</b><em>dataset</em></span>', "r3")
     + el("Nemotron", '<span class="foot">Nemotron 3 · Nemotron 3.5</span>', "foot") +
     '</div></div>'),

    # 2  the pipeline: the two stages drawn as a flow, joined by a rail
    ('<div class="b2"><div class="win">'
     + el("متقسمة", '<span class="stg"><b>pretraining</b><em>الداتا الخام</em></span>', "s1")
     + el("وبعدها", '<span class="rail"><i></i></span>', "rail")
     + el("post-training", '<span class="stg alt"><b>post-training</b><em>SFT · RL</em></span>', "s2")
     + el("post-training", '<span class="foot">نفس الداتا، مرحلتين</span>', "foot") +
     '</div></div>'),

    # 3  four domain cards, each a dataset card of its own
    ('<div class="b3"><div class="win"><div class="grid">'
     + el("Text", '<span class="dcard">' + icon("file-text") + '<b>Text</b><em>dataset card</em></span>', "t1")
     + el("Code", '<span class="dcard">' + icon("code") + '<b>Code</b><em>dataset card</em></span>', "t2")
     + el("Math", '<span class="dcard">' + icon("sigma") + '<b>Math</b><em>dataset card</em></span>', "t3")
     + el("Tools", '<span class="dcard">' + icon("wrench") + '<b>Tools</b><em>dataset card</em></span>', "t4") +
     '</div>'
     + el("بطاقة", '<span class="foot">4 مجالات · 72 داتاسيت</span>', "foot") +
     '</div></div>'),

    # 4  one archive, two sources: what people wrote and what models wrote
    ('<div class="b4"><div class="win"><div class="cols">'
     + el("human", '<span class="col h">' + icon("user") + '<b>human</b></span>', "c1")
     + el("synthetic", '<span class="col s">' + icon("sparkles") + '<b>synthetic</b></span>', "c2") +
     '</div>'
     + el("DeepSeek", '<span class="chips"><i>DeepSeek</i><i>Qwen</i><i>gpt-oss</i><i>Mistral</i></span>', "chips")
     + el("Mistral", '<span class="foot">المصدر هو اللي مختلف</span>', "foot") +
     '</div></div>'),

    # 5  the published list: each dataset with what happened to it
    ('<div class="b5"><div class="win">'
     + el("اتعلمت", '<span class="lrow"><i class="lic">' + icon("database") + '</i><b>Nemotron-CC-v2</b>'
        '<em class="badge no">مش نازل</em></span>', "p1")
     + el("نزل", '<span class="lrow"><i class="lic">' + icon("database") + '</i><b>Nemotron-Pretraining-Code-v3</b>'
        '<em class="badge ok">' + icon("check") + 'نزل</em></span>', "p2")
     + el("بننشرها", '<span class="lrow"><i class="lic">' + icon("database") + '</i><b>Nemotron-CC-Math-v1</b>'
        '<em class="badge no">مش نازل</em></span>', "p3")
     + el("بننشرها", '<span class="foot">اللي بننشرها جزء من الداتا اللي اتعلمت عليها</span>', "foot") +
     '</div></div>'),

    # 6  the licence each one carries
    ('<div class="b6"><div class="win">'
     + el("Nemotron-CC", '<span class="lic2 lock"><span class="lt"><b>Nemotron-CC</b><em>NVIDIA Data Access Agreement</em></span>'
        '<em class="badge no">مقفول</em></span>', "l1")
     + el("CC", '<span class="lic2 open"><span class="lt"><b>CC BY 4.0</b><em>مفتوح للتوزيع</em></span>'
        '<em class="badge ok">' + icon("check") + 'مفتوح</em></span>', "l2") +
     '</div></div>'),

    # 7  the question, asked in the search field of the page itself
    ('<div class="b7"><div class="win">'
     + el("السؤال", '<span class="ask"><i class="mag">' + icon("search") + '</i><b>أنهي داتا بأي رخصة</b><i class="caret"></i></span>', "ask")
     + el("موجود", '<span class="chips"><i>الرخصة</i><i>اللي مش موجود</i><i>الاستخدام</i></span>', "chips") +
     '</div></div>'),
]

CSS = """
/* the film's accent: the top strip takes its colour from here, never from a fixed brand green */
html, body { --accent: #76B900; }
/* the pre-real-image system: cream ground, white mock-ups, one soft shadow, hairline borders, green as the only accent */
.b1, .b2, .b3, .b4, .b5, .b6, .b7 { position:absolute; inset:0; display:flex; align-items:center;
  justify-content:center; }
.hl .accent { color:#4E7A00; }
.el { opacity:0; }
.win { position:relative; width:760px; border-radius:44px; background:#FFFFFF; overflow:hidden;
  box-shadow:0 34px 80px rgba(120,78,48,.16), 0 2px 6px rgba(120,78,48,.06); border:1px solid rgba(24,30,20,.06); }
.foot { display:block; text-align:center; font-family:"Kufi",sans-serif; font-weight:700; font-size:28px; color:#6E625A; }

/* 1  the profile page */
.b1 .win { padding:0 0 40px; }
.b1 .addr { height:86px; display:flex; align-items:center; gap:12px; padding:0 30px; background:#FBF6EF;
  border-bottom:1px solid #EFE6DA; }
.b1 .lock { width:18px; height:18px; border-radius:9px; border:2px solid #C9B9A6; }
.b1 .url { font-family:"Mono",monospace; font-size:24px; color:#6E625A; }
.b1 .fav { margin-inline-start:auto; width:34px; height:34px; display:block; }
.b1 .fav svg { width:34px; height:34px; display:block; fill:#171211; }
.b1 .prof { display:flex; align-items:center; gap:16px; padding:28px 34px 4px; }
.b1 .brand { display:block; width:230px; }
.b1 .brand svg { width:230px; height:auto; display:block; fill:#76B900; }
.b1 .handle { font-family:"Mono",monospace; font-size:24px; color:#9A8E85; }
.b1 .count { display:flex; align-items:baseline; gap:14px; padding:14px 34px 4px; }
.b1 .count b { font-family:"Cairo",sans-serif; font-weight:900; font-size:116px; line-height:.95; color:#76B900;
  font-variant-numeric:tabular-nums; }
.b1 .count i { font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:34px; color:#171211; }
.b1 .drow { display:flex; align-items:center; gap:16px; margin:0 34px 10px; padding:15px 22px; border-radius:22px;
  background:#FAF7F1; border:1px solid rgba(24,30,20,.06); }
.b1 .dic { width:34px; height:34px; display:block; flex:0 0 auto; }
.b1 .dic svg { width:34px; height:34px; display:block; stroke:#4E7A00; }
.b1 .drow b { font-family:"Mono",monospace; font-size:27px; color:#171211; font-weight:400; }
.b1 .drow em { margin-inline-start:auto; font-family:"Mono",monospace; font-style:normal; font-size:20px;
  color:#9A8E85; }
.b1 .foot { padding-top:18px; }

/* 2  the pipeline */
.b2 .win { padding:52px 44px; display:flex; flex-direction:column; align-items:center; gap:18px; }
.b2 .stg { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px; width:100%;
  box-sizing:border-box; padding:40px; border-radius:30px; background:#FAF7F1; border:1px solid rgba(24,30,20,.07); }
.b2 .stg b { font-family:"Mono",monospace; font-size:54px; color:#171211; }
.b2 .stg em { font-family:"Kufi",sans-serif; font-style:normal; font-size:30px; color:#6E625A; }
.b2 .stg.alt { background:rgba(118,185,0,.10); border-color:rgba(118,185,0,.32); }
.b2 .rail { display:flex; justify-content:center; width:100%; }
.b2 .rail i { display:block; width:3px; height:64px; border-radius:2px; background:rgba(118,185,0,.55); }
.b2 .foot { padding-top:8px; }

/* 3  four dataset cards */
.b3 .win { padding:44px 40px; display:flex; flex-direction:column; gap:26px; }
.b3 .grid { display:grid; grid-template-columns:1fr 1fr; gap:20px; }
.b3 .dcard { display:flex; flex-direction:column; align-items:flex-start; gap:14px; padding:32px 28px; border-radius:28px;
  background:#FAF7F1; border:1px solid rgba(24,30,20,.07); }
.b3 .dcard svg { width:56px; height:56px; stroke:#4E7A00; }
.b3 .dcard b { font-family:"Mono",monospace; font-size:46px; color:#171211; }
.b3 .dcard em { font-family:"Mono",monospace; font-style:normal; font-size:20px; color:#9A8E85; }

/* 4  the two sources */
.b4 .win { padding:40px 36px; display:flex; flex-direction:column; gap:22px; }
.b4 .cols { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
.b4 .col { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:20px; padding:36px 20px;
  border-radius:30px; background:#FAF7F1; border:1px solid rgba(24,30,20,.07); }
.b4 .col svg { width:92px; height:92px; stroke:#4E7A00; }
.b4 .col b { font-family:"Mono",monospace; font-size:58px; color:#171211; }
.b4 .col.s { background:rgba(118,185,0,.10); border-color:rgba(118,185,0,.30); }
.b4 .chips { display:flex; justify-content:center; gap:10px; }
.b4 .chips i { font-family:"Mono",monospace; font-style:normal; font-size:26px; color:#171211; background:#FFFFFF;
  border:1px solid rgba(24,30,20,.10); border-radius:16px; padding:10px 16px; }

/* 5  what happened to each dataset */
.b5 .win { padding:40px 36px; display:flex; flex-direction:column; gap:14px; }
.b5 .lrow { display:flex; align-items:center; gap:16px; padding:22px 24px; border-radius:24px; background:#FAF7F1;
  border:1px solid rgba(24,30,20,.07); }
.b5 .lic { width:34px; height:34px; display:block; flex:0 0 auto; }
.b5 .lic svg { width:34px; height:34px; display:block; stroke:#9A8E85; }
.b5 .lrow b { font-family:"Mono",monospace; font-size:27px; font-weight:400; color:#171211; }
.badge { margin-inline-start:auto; display:flex; align-items:center; gap:8px; font-family:"Kufi",sans-serif;
  font-style:normal; font-weight:700; font-size:22px; padding:8px 16px; border-radius:16px; }
.badge svg { width:22px; height:22px; }
.badge.ok { color:#3F6600; background:rgba(118,185,0,.16); }
.badge.no { color:#8A3B33; background:rgba(179,38,30,.10); }
.b5 .foot { padding-top:16px; }

/* 6  the licence on each one */
.b6 .win { padding:44px 40px; display:flex; flex-direction:column; gap:18px; }
.b6 .lic2 { display:flex; align-items:center; gap:16px; padding:40px 30px; border-radius:30px; background:#FAF7F1;
  border:1px solid rgba(24,30,20,.07); }
.b6 .lt { display:flex; flex-direction:column; gap:10px; }
.b6 .lt b { font-family:"Mono",monospace; font-size:46px; color:#171211; white-space:nowrap; }
.b6 .lt em { font-family:"Kufi",sans-serif; font-style:normal; font-size:24px; color:#6E625A; white-space:nowrap; }
.b6 .lic2.open { background:rgba(118,185,0,.10); border-color:rgba(118,185,0,.30); }

/* 7  the question in the page's own search field */
.b7 .win { padding:52px 40px; display:flex; flex-direction:column; gap:26px; align-items:stretch; }
.b7 .ask { display:flex; align-items:center; gap:16px; padding:30px 28px; border-radius:26px; background:#FAF7F1;
  border:1px solid rgba(118,185,0,.30); }
.b7 .mag { width:36px; height:36px; display:block; flex:0 0 auto; }
.b7 .mag svg { width:36px; height:36px; display:block; stroke:#4E7A00; }
.b7 .ask b { font-family:"Kufi",sans-serif; font-weight:700; font-size:44px; color:#171211; }
.b7 .caret { width:3px; height:46px; background:#76B900; margin-inline-start:auto; display:block; }
.b7 .chips { display:flex; justify-content:center; gap:12px; }
.b7 .chips i { font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:26px; color:#6E625A;
  background:#FAF7F1; border:1px solid rgba(24,30,20,.09); border-radius:18px; padding:12px 20px; }
"""
APPLY = r"""
function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i];
  /* the surface arrives once, then every element it carries arrives on the word that brings it. Nothing moves
     before the voice says what it is, and nothing keeps moving after it lands. */
  /* beats whose composition is a set of blocks reserve every slot from the first frame: the card lands whole,
     with a light skeleton where each block will be, and the blocks fill in on their own words. No frame ever shows
     a card that is empty or half empty. */
  const RESERVE = true;   /* every beat: the composition is complete from the first frame, its content pale */
  const card = iRoot.querySelector(".win, .arc, .ph, .ph2");
  if(card){
    const firstEl = iRoot.querySelector(".el");
    const cardAt = RESERVE ? b.t0 + 0.08
      : (firstEl ? Math.max(b.t0 + 0.02, parseFloat(firstEl.dataset.t || "0") - 0.10) : b.t0 + 0.08);
    const a = easeOut(seg(t, cardAt, 0.40));
    card.style.opacity = a.toFixed(3);
    card.style.transform = `translateY(${((1-a)*22).toFixed(1)}px)`;
  }
  Array.from(iRoot.querySelectorAll(".el")).forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const a = easeOut(seg(t, at, 0.30));
    const kid = e.firstElementChild;
    if(RESERVE && kid){
      /* nothing on screen is a grey placeholder: the real words, icons and drawing are there from the first frame,
         pale until the voice reaches them, then they come up to full strength on their own word */
      kid.style.opacity = (0.40 + 0.60*a).toFixed(3);
      kid.style.transform = "none";
      e.style.opacity = "1";
      e.style.transform = "none";
      e.style.background = "transparent";
    } else {
      e.style.opacity = a.toFixed(3);
      e.style.transform = `translateY(${((1-a)*18).toFixed(1)}px)`;
      e.style.background = "transparent";
    }
  });
  /* the two that are not just an arrival: the install bar fills, the equaliser moves only while the voice sounds */
  const inst = iRoot.querySelector(".inst i");
  if(inst){ const k = Math.min(1, Math.max(0, (t - parseFloat(inst.parentNode.dataset.t || "0")) / 0.9));
    inst.style.width = (k*100).toFixed(1) + "%"; }
  const eq = iRoot.querySelectorAll(".eq i");
  if(eq.length){ const lvl = (typeof levelAt === "function") ? levelAt(t) : 0.5;
    eq.forEach(function(e, k){ e.style.transform = `scaleY(${(0.35 + lvl*0.9*(0.7 + 0.3*Math.sin(t*7 + k))).toFixed(3)})`;
      e.style.transformOrigin = "bottom"; }); }
}
"""



WORLD = r"""
/* the archive moves under the film: one slow parallax, nothing else */
(function(){
  const f = window.setTime;
  window.setTime = function(t){
    f(t);
    const w = document.getElementById("world");
    if(w) w.style.transform = "translateY(" + (-t * 6.5).toFixed(2) + "px)";
  };
})();
"""


def world_html():
    """the archive: one light from above, shelves, and the boxes that sit on them. Positions are fixed, not random,
    so every frame of the film draws the same room."""
    rows = [300, 760, 1240, 1720]
    spines = {
        300:  [(60,26,110),(92,18,86),(116,30,124),(152,20,70),(900,24,116),(930,18,88),(954,30,130)],
        760:  [(44,30,124),(80,20,92),(106,26,110),(890,20,96),(916,30,126),(952,18,80)],
        1240: [(70,24,108),(100,30,132),(136,18,88),(880,26,120),(912,20,94)],
        1720: [(40,30,140),(76,20,104),(102,26,124),(134,18,84),(886,24,112),(916,30,140),(952,20,96)],
    }
    h = ['<div id="world"><div class="lamp"></div>']
    for y in rows:
        h.append('<div class="shelf" style="top:%dpx"></div>' % (y + 94))
    n = 0
    for y in rows:
        for (x, w, sh) in spines[y]:
            cls = "spine g" if n % 5 == 2 else "spine"
            if y == 300:
                cls += " far"
            h.append('<div class="%s" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx"></div>'
                     % (cls, x, y + 94 - sh, w, sh))
            n += 1
    h.append('</div>')
    return "\n".join(h)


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



CSS += """
.real { position:relative; height:656px; width:fit-content !important; margin:678px auto 0; align-self:center; border-radius:36px;
  overflow:hidden; background:#FFFFFF; box-shadow:0 26px 60px rgba(60,30,10,.16); }
.real img { display:block !important; height:656px !important; width:auto !important; max-width:none !important;
  object-fit:contain !important; }
.ptr { position:absolute; border-radius:3px; background:#7C28E4;
  box-shadow:0 0 0 2px rgba(124,40,228,.13); }
"""


# The image decision, declared per beat so tools/sourcing.py can check it (docs/SOURCING.md, the smart image policy).
# A mark is real and comes from the official source; a name listed as text is designed, and says why.
SUBJECTS_ALL = [
    {"name": "nvidia", "kind": "LOGO", "file": "assets/icons/nvidia_wordmark.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/2/21/Nvidia_logo.svg",
     "licence": "trademark, shown as the mark itself", "date": "2026-12-11"},
    {"name": "Hugging Face", "kind": "LOGO", "file": "assets/icons/huggingface.svg",
     "source": "https://cdn.jsdelivr.net/npm/simple-icons@13/icons/huggingface.svg",
     "licence": "CC0 1.0 (Simple Icons)", "date": "2026-12-11"},
]
for _n, _why in (("Nemotron", "the model family name is a line of text and a dataset prefix, not a mark"),
                 ("Nemotron-CC-v2", "a dataset name set as text in a designed list, no object to recognise"),
                 ("Nemotron-CC-Math-v1", "a dataset name set as text in a designed list, no object to recognise"),
                 ("Nemotron-Pretraining-Code-v3", "a dataset name set as text in a designed list, no object to recognise"),
                 ("Nemotron-CC", "the dataset name on a designed licence card, no object to recognise"),
                 ("SFT", "a training-stage acronym inside the stage card, nothing to photograph"),
                 ("RL", "a training-stage acronym inside the stage card, nothing to photograph"),
                 ("Text", "the domain is an idea carried by a card and its icon, no object to photograph"),
                 ("Code", "the domain is an idea carried by a card and its icon, no object to photograph"),
                 ("Math", "the domain is an idea carried by a card and its icon, no object to photograph"),
                 ("Tools", "the domain is an idea carried by a card and its icon, no object to photograph"),
                 ("NVIDIA Data Access Agreement", "the licence title is text on the card, not a mark and not a page"),
                 ("CC BY 4.0", "the licence name is text on the card, the licence itself is a fact")):
    SUBJECTS_ALL.append({"name": _n, "kind": "DESIGNED", "why_designed": _why})
for _n in ("DeepSeek", "Qwen", "Mistral"):
    SUBJECTS_ALL.append({"name": _n, "kind": "DESIGNED", "mark": False,
                         "why_designed": "the generator name is a chip in a list of names, no mark is shown"})


def with_choices(subjects):
    """The owner's picks from tools/offer.py become declarations; what he did not pick stays designed, with its reason.

    A pick arrives as status "requested" and the sourcing gate refuses to ship the film until it is sourced, so a
    request he made cannot quietly disappear between the conversation and the build.
    """
    p = os.path.join(HERE, "content", "choices.json")
    if not os.path.exists(p):
        return subjects
    ch = json.load(open(p, encoding="utf-8"))
    picked = ch.get("picked") or []
    names = {str(c.get("thing", "")).lower() for c in picked}
    out = [s for s in subjects if str(s.get("name", "")).lower() not in names]
    for c in picked:
        out.append({"name": c["thing"], "kind": c["kind"], "status": c.get("status", "requested"),
                    "file": c.get("file", ""), "source": c.get("source", ""),
                    "licence": c.get("licence", ""), "date": c.get("date", "")})
    return out


def write_config(beats):
    """Declare the film to the sourcing gate: one scene per beat, its script, its composition, its image decisions."""
    src = open(os.path.join(HERE, "timing.py"), encoding="utf-8").read()
    script = re.search(r'SCRIPT = """(.*?)"""', src, re.S).group(1).strip().splitlines()
    scenes = []
    for k, b in enumerate(beats):
        n = k + 1
        line = script[k] if k < len(script) else ""          # a beat past the script's last line declares none
        scenes.append({"beat": n, "kind": b["kind"], "comp": "scenes/beat_%d.html" % n,
                       "text": " ".join(HEADLINES[k]) + " " + line.strip(),
                       "subjects": with_choices(SUBJECTS_ALL)})
    json.dump({"film": "film.html", "image_policy": "smart", "scenes": scenes},
              open(os.path.join(HERE, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")


def write_declarations(beats, tm):
    """The three declarations the fast gates read, written from the film that was actually built.

    build/timeline.json is the build's own timing (timing_gate), content/acts.json is one act per beat, and
    content/strings.json is every Arabic string that reaches the screen (strings_gate). scenes/ holds the beat
    compositions, which is where the gates look for the copy and for the assets in use.
    """
    for d in ("build", "content", "scenes"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    starts = [round(b["t0"], 3) for b in beats]
    durs = [round(b["t1"] - b["t0"], 3) for b in beats]
    json.dump({"fps": 60, "starts": starts, "durs": durs, "lead": [0.0] * len(beats),
               "total": round(tm["dur"], 3)},
              open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf-8"), indent=1)
    src = open(os.path.join(HERE, "timing.py"), encoding="utf-8").read()
    lines = re.search(r'SCRIPT = """(.*?)"""', src, re.S).group(1).strip().splitlines()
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
    # every string here has been read on screen by the owner, but none of them is signed off for publishing yet
    json.dump({"status": "published in the experiment; not approved for publishing",
               "approved": [], "experiment": sorted(seen)},
              open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    assert len(tm["beats"]) == len(KINDS), (len(tm["beats"]), len(KINDS))

    def word_time(beat, w):
        for x in tm["words"][beat["first_word"]:beat["last_word"] + 1]:
            if re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", x["w"]) == w:
                return x["s"]
        raise SystemExit("no word %r in beat %d" % (w, beat["i"] + 1))

    beats = []
    for i, (kind, b) in enumerate(zip(KINDS, tm["beats"])):
        html = MARKUP[i]
        for w in set(re.findall(r'data-w="([^"]+)"', html)):
            html = html.replace('data-w="%s"' % w, 'data-t="%.3f"' % word_time(b, w))
        beats.append({"t0": b["t0"], "t1": b["t1"], "fw": b["first_word"], "hl": HEADLINES[i], "html": html,
                      "kind": kind, "cue": {}})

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
  const inO  = (prev === i) ? 1 : ph;
  const hlIn = (prev === i) ? 1 : (ph >= 0.98 ? 1 : 0);
  const hlOut = (prev === i) ? 1 : (ph >= 0.98 ? 0 : 1);""")
    js = js.replace("gi.style.opacity = inO.toFixed(4); ii.style.opacity = inO.toFixed(4);",
                    "gi.style.opacity = hlIn.toFixed(4); ii.style.opacity = inO.toFixed(4);")
    js = js.replace("gp.style.opacity = outO.toFixed(4); ip.style.opacity = outO.toFixed(4);",
                    "gp.style.opacity = hlOut.toFixed(4); ip.style.opacity = outO.toFixed(4);")
    js = js.replace("""  const outO = Math.max(0, 1 - ph/0.5);
  const inO  = (prev === i) ? 1 : Math.max(0, (ph - 0.50)/0.50);""",
"""  const outO = (prev === i) ? 1 : (1 - ph);
  const inO  = (prev === i) ? 1 : ph;
  const hlIn = (prev === i) ? 1 : (ph >= 0.98 ? 1 : 0);
  const hlOut = (prev === i) ? 1 : (ph >= 0.98 ? 0 : 1);""")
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
    js = js.replace("const PUR = [124,40,228]", "const PUR = [78,122,0]")
    # caption contrast: future words darker, the current word underlined in green, the pill edged so it separates
    js = js.replace('if(t < st) c = "rgb(201,190,180)";', 'if(t < st) c = "rgb(92,100,90)";')
    js = js.replace("    sp.style.color = c;",
                    '    sp.style.color = c;\n    sp.style.boxShadow = (gi === cur) ? "inset 0 -0.17em 0 rgba(118,185,0,.60)" : "none";')
    js = js.replace("background:#FFFFFF; width:0px; overflow:hidden;",
                    "background:#FFFFFF; width:0px; overflow:hidden;\n  border:1px solid rgba(24,30,20,.12);")
    js = js.replace("PUR = [124,40,228]", "PUR = [78,122,0]")
    js = js + WORLD
    js = re.sub(r"const BEATS = \[.*?\];\nconst WORDS",
                "const BEATS = " + json.dumps(beats, ensure_ascii=False) + ";\nconst WORDS", js, flags=re.S)
    js = re.sub(r"const WORDS = \[.*?\];\nconst CHUNKS_ALL",
                "const WORDS = " + json.dumps([{"w": w["w"], "s": w["s"]} for w in tm["words"]],
                                              ensure_ascii=False) + ";\nconst CHUNKS_ALL", js, flags=re.S)
    js = re.sub(r"const CHUNKS_ALL = (\[.*?\])\.flat\(\);",
                "const CHUNKS_ALL = " + json.dumps(chunks_for(tm), ensure_ascii=False) + ";", js, flags=re.S)

    body = engine[engine.index("<body>"):engine.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)
    body = body.replace("<body>", "<body>", 1)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>snaptube trial</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)
    write_config(beats)
    write_declarations(beats, tm)
    print("film.html: %d beats, %d words, %.2f s, %d caption chunks"
          % (len(beats), len(tm["words"]), tm["dur"], len(chunks_for(tm))))


if __name__ == "__main__":
    main()
