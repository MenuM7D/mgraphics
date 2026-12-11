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

KINDS = ["seventytwo", "stages", "domains", "human", "released", "licenses", "question"]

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
    # 1  the archive opens: the NVIDIA eye, then 72 lands as a number, then where it lives and what learned on it
    ('<div class="b1"><div class="arc">'
     + el("إنفيديا", '<span class="nvm">' + icon("nvidia_wordmark") + '</span>', "brand") +
     el("٧٢", '<span class="big">72</span><span class="unit">داتاسيت</span>', "num") +
     el("هاجينج", '<span class="hfm">' + icon("huggingface") + '</span><span class="hfw">Hugging Face</span>', "hf") +
     el("Nemotron", '<span class="mdl">Nemotron 3 · 3.5</span>', "models") +
     '</div></div>'),

    # 2  the number is not the story: the same archive splits into the two stages it was built in
    ('<div class="b2"><div class="win">'
     + el("متقسمة", '<span class="stg"><b>pretraining</b><em>الداتا الخام</em></span>', "s1") +
     el("وبعدها", '<span class="arw">' + icon("arrow-down") + '</span>', "a1") +
     el("post-training", '<span class="stg alt"><b>post-training</b><em>SFT · RL</em></span>', "s2")
     + el("post-training", '<span class="foot">نفس الداتا، مرحلتين</span>', "foot") +
     '</div></div>'),

    # 3  four domains, each its real icon, then the card every dataset carries on Hugging Face
    ('<div class="b3"><div class="win">'
     '<div class="grid">'
     + el("Text", '<span class="tile">' + icon("file-text") + '<b>Text</b></span>', "t1") +
     el("Code", '<span class="tile">' + icon("code") + '<b>Code</b></span>', "t2") +
     el("Math", '<span class="tile">' + icon("sigma") + '<b>Math</b></span>', "t3") +
     el("Tools", '<span class="tile">' + icon("wrench") + '<b>Tools</b></span>', "t4") +
     '</div>'
     + el("بطاقة", '<span class="chip">' + icon("huggingface") + 'بطاقة على Hugging Face</span>', "chip")
     + el("بطاقة", '<span class="foot">4 مجالات · 72 داتاسيت</span>', "foot") +
     '</div></div>'),

    # 4  the part nobody says: two halves of the same archive, and the models that wrote one of them
    ('<div class="b4"><div class="win"><div class="cols">'
     + el("human", '<span class="col h">' + icon("user") + '<b>human</b></span>', "c1") +
     el("synthetic", '<span class="col s">' + icon("sparkles") + '<b>synthetic</b></span>', "c2") +
     '</div>'
     + '<div class="chipsrow">'
     + el("DeepSeek", '<i>DeepSeek</i>', "chip") + el("Qwen", '<i>Qwen</i>', "chip")
     + el("gpt-oss", '<i>gpt-oss</i>', "chip") + el("Mistral", '<i>Mistral</i>', "chip") + '</div>'
     + el("Mistral", '<span class="foot">المصدر هو اللي مختلف</span>', "foot") +
     '</div></div>'),

    # 5  what was published is a slice of what was learned on
    ('<div class="b5"><div class="win">'
     + el("اتعلمت", '<em class="ol">الداتا اللي اتعلمت عليها</em><span class="rows">'
           + '<i>Nemotron-CC-v2</i><i>Nemotron-CC-Math-v1</i><i>Nemotron-Pretraining-Code-v3</i>'
           + '</span>', "outer")
     + el("بننشرها", '<em class="il">اللي بننشرها</em>', "inner2") +
     '</div></div>'),

    # 6  and not on the same terms: one locked behind an agreement, one open
    ('<div class="b6"><div class="win">'
     + el("Nemotron-CC", '<span class="lic lock"><span class="txt"><b>Nemotron-CC</b><em>NVIDIA Data Access Agreement</em><i>ممنوع توزيعها</i></span></span>', "l1") +
     el("CC", '<span class="lic open"><span class="txt"><b>CC BY 4.0</b><em>مفتوح عادي</em><i>توزيع حر</i></span><img class="shot" src="assets/real/hf_license_line.png"></span>', "l2") +
     '</div></div>'),

    # 7  the question, and the channel
    ('<div class="b7"><div class="win">'
     + el("السؤال", '<span class="qs"><b>أنهي داتا</b><b>بأي رخصة</b><b>وإيه اللي مش موجود</b></span>', "qs") +
     '</div></div>'),
]

CSS = """

.b1, .b2, .b3, .b4, .b5, .b6, .b7 { position:absolute; inset:0; display:flex; align-items:flex-start;
  justify-content:center; padding-top:678px; }
.hl .accent { color:#4E7A00; }
#root { background:transparent; }
#world { position:absolute; inset:0; z-index:0; overflow:hidden;
  background:linear-gradient(180deg,#F2F4EE 0%,#E8ECE1 46%,#DDE3D4 100%); }
#world .lamp { position:absolute; left:50%; top:-520px; width:1500px; height:1100px; transform:translateX(-50%);
  background:radial-gradient(50% 50% at 50% 50%, rgba(118,185,0,.13), rgba(118,185,0,0) 68%); }
#world .shelf { position:absolute; inset-inline:-40px; height:1px; background:rgba(24,30,20,.09); }
#world .spine { position:absolute; border-radius:8px; background:#F8FAF4; border:1px solid rgba(24,30,20,.07);
  box-shadow:0 14px 30px rgba(30,40,20,.05); }
#world .spine:after { content:""; position:absolute; left:6px; right:6px; top:12px; height:3px; border-radius:2px;
  background:rgba(24,30,20,.10); }
#world .spine.g { background:rgba(118,185,0,.22); border-color:rgba(118,185,0,.34); }
#world .spine.g:after { background:rgba(63,102,0,.35); }
#world .spine.far { opacity:.55; filter:blur(1.4px); }
#world .box { position:absolute; border-radius:16px; background:#FBFCF9; border:1px solid rgba(24,30,20,.06);
  box-shadow:0 20px 44px rgba(30,40,20,.05); }
#world .box:after { content:""; position:absolute; inset:12px 12px auto 12px; height:6px; border-radius:3px;
  background:rgba(118,185,0,.16); }
#world .deep { opacity:.55; filter:blur(1.2px); }
#root > .hlg, #root > .inner, #root > #capwrap, #root > #dots, #root > #handle { z-index:2; }

.arc, .win { position:relative; }
.b1 .arc { width:760px; height:656px; display:flex; flex-direction:column; align-items:center;
  justify-content:center; gap:18px; }
.b1 .brand { display:flex; align-items:center; justify-content:center; }
.b1 .nvm { width:330px; display:block; } .b1 .nvm svg { width:330px; height:auto; display:block; fill:#76B900; }
.b1 .num { display:flex; align-items:baseline; gap:20px; }
.b1 .big { font-family:"Cairo",sans-serif; font-weight:900; font-size:230px; line-height:.9; color:#76B900;
  letter-spacing:.01em; font-variant-numeric:tabular-nums; }
.b1 .unit { font-family:"Kufi",sans-serif; font-weight:700; font-size:52px; color:#171211; }
.b1 .hf { display:flex; align-items:center; gap:12px; padding:14px 26px; border-radius:26px; background:#FFFFFF;
  box-shadow:0 18px 40px rgba(30,40,20,.10); }
.b1 .hfm { width:44px; height:44px; display:block; } .b1 .hfm svg { width:44px; height:44px; display:block; fill:#171211; }
.b1 .hfw { font-family:"Mono",monospace; font-size:32px; color:#171211; }
.b1 .models { font-family:"Mono",monospace; font-size:30px; color:#5C665A; letter-spacing:.02em; }

.b2 .win, .b3 .win, .b4 .win, .b5 .win, .b6 .win, .b7 .win { width:728px; height:656px; justify-content:center; border:1px solid rgba(24,30,20,.07); border-radius:40px;
  background:#FFFFFF; box-shadow:0 28px 64px rgba(30,40,20,.10); }
.b2 .win { padding:44px 40px; display:flex; flex-direction:column; align-items:center; justify-content:space-between; gap:16px; }
.b2 .el.s1, .b2 .el.s2, .b2 .el.foot { width:100%; }
.b2 .foot { display:block; text-align:center; font-family:"Kufi",sans-serif; font-weight:700; font-size:28px; color:#5C665A; }
.b2 .stg { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:10px;
  padding:36px 40px; border-radius:26px; width:100%; box-sizing:border-box; min-height:186px;
  background:#F5F7F2; border:1px solid rgba(24,30,20,.07); }
.b2 .stg b { font-family:"Mono",monospace; font-size:54px; color:#171211; }
.b2 .stg em { font-family:"Kufi",sans-serif; font-style:normal; font-size:30px; color:#6E786A; }
.b2 .stg.alt { background:rgba(118,185,0,.10); border-color:rgba(118,185,0,.30); }
.b2 .arw { width:44px; height:44px; display:block; } .b2 .arw svg { width:44px; height:44px; display:block; stroke:#76B900; }

.b3 .win { padding:40px 38px; display:flex; flex-direction:column; gap:22px; justify-content:space-between; }
.b3 .foot, .b4 .foot { display:block; text-align:center; font-family:"Kufi",sans-serif; font-weight:700; font-size:28px;
  color:#5C665A; }
.b3 .grid { display:grid; grid-template-columns:1fr 1fr; gap:20px; }
.b3 .tile { display:flex; align-items:center; gap:20px; padding:46px 30px; border-radius:24px; background:#F5F7F2;
  border:1px solid rgba(24,30,20,.07); }
.b3 .tile svg { width:66px; height:66px; stroke:#76B900; }
.b3 .tile b { font-family:"Mono",monospace; font-size:54px; color:#171211; }
.b3 .chip { display:flex; align-items:center; gap:12px; padding:16px 24px; border-radius:22px; background:#FFFFFF;
  border:1px solid rgba(118,185,0,.35); font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; color:#171211; }
.b3 .chip svg { width:34px; height:34px; fill:#76B900; }

.b4 .win { padding:38px 34px; display:flex; flex-direction:column; gap:20px; justify-content:space-between; }
.b4 .cols { display:grid; grid-template-columns:1fr 1fr; gap:18px; }
.b4 .col { display:flex; flex-direction:column; align-items:center; justify-content:center; gap:22px; padding:34px 26px;
  border-radius:26px; background:#F5F7F2; border:1px solid rgba(24,30,20,.07); min-height:390px; }
.b4 .col svg { width:108px; height:108px; stroke:#4E7A00; }
.b4 .col b { font-family:"Mono",monospace; font-size:64px; color:#171211; }
.b4 .col.s { background:rgba(118,185,0,.09); border-color:rgba(118,185,0,.28); }
.b4 .chipsrow { display:flex; flex-wrap:nowrap; justify-content:center; gap:10px; }
.b4 .chipsrow .el i { font-family:"Mono",monospace; font-style:normal; font-size:26px; color:#171211; background:#FFFFFF;
  border:1px solid rgba(24,30,20,.10); border-radius:16px; padding:10px 14px; display:block; }

.b5 .win { padding:0; display:block; position:relative; }
.b5 .outer { position:absolute; inset:70px 46px; border:2px solid rgba(24,30,20,.13); border-radius:30px;
  background:#F4F6F0; }
.b5 .rows { position:absolute; inset:76px 30px auto 30px; display:flex; flex-direction:column; }
.b5 .rows i { font-family:"Mono",monospace; font-style:normal; font-size:21px; line-height:1.5; color:rgba(23,18,17,.62);
  padding:11px 4px; border-bottom:1px solid rgba(24,30,20,.10); white-space:nowrap; display:block; }
.b5 .rows i.more { color:rgba(23,18,17,.35); border-bottom:none; }
.b5 .outer .ol { position:absolute; top:24px; right:28px; font-family:"Kufi",sans-serif; font-style:normal; font-weight:700;
  font-size:28px; color:#5C665A; }
.b5 .inner2 { position:absolute; top:330px; right:110px; width:320px; height:165px; border:2px solid #76B900;
  border-radius:24px; background:rgba(118,185,0,.16); }
.b5 .inner2 .il { position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
  font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:40px; color:#3F6600; }

.b6 .win { padding:38px 34px; display:flex; flex-direction:column; gap:18px; }
.b6 .lic { display:flex; flex-direction:row; align-items:center; gap:22px; padding:34px 30px; border-radius:26px; background:#F5F7F2;
  border:1px solid rgba(24,30,20,.07); }
.b6 .lic b { font-family:"Mono",monospace; font-size:44px; color:#171211; white-space:nowrap; }
.b6 .lic em { font-family:"Kufi",sans-serif; font-style:normal; font-size:22px; color:#5C665A; white-space:nowrap; }
.b6 .lic i { font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:22px; color:#B3261E;
  white-space:nowrap; }
.b6 .lic.open { background:rgba(118,185,0,.09); border-color:rgba(118,185,0,.28); }
.b6 .lic .txt { display:flex; flex-direction:column; gap:10px; flex:1 1 auto; }
.b6 .lic.open { flex-direction:column; align-items:stretch; gap:16px; }
.b6 .lic.open .txt { flex-direction:row; align-items:baseline; justify-content:center; gap:16px; }
.b6 .lic .shot { display:block; width:100%; height:auto; border-radius:12px; border:1px solid rgba(24,30,20,.12);
  box-shadow:0 10px 22px rgba(30,40,20,.10); }
.b6 .lic.open i { color:#4E7A00; }

.b7 .win { padding:48px 40px; display:flex; flex-direction:column; align-items:center; }
.b7 .qs { display:flex; flex-direction:column; align-items:center; gap:18px; }
.b7 .qs b { font-family:"Kufi",sans-serif; font-weight:700; font-size:64px; color:#171211; }
.b7 .qs b:last-child { color:#76B900; }
"""
APPLY = r"""
function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i];
  /* the surface arrives once, then every element it carries arrives on the word that brings it. Nothing moves
     before the voice says what it is, and nothing keeps moving after it lands. */
  /* beats whose composition is a set of blocks reserve every slot from the first frame: the card lands whole,
     with a light skeleton where each block will be, and the blocks fill in on their own words. No frame ever shows
     a card that is empty or half empty. */
  const RESERVE = [1,2,3,4,5].indexOf(i) >= 0;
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
    body = body.replace("<body>", "<body>\n" + world_html(), 1)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>snaptube trial</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)
    print("film.html: %d beats, %d words, %.2f s, %d caption chunks"
          % (len(beats), len(tm["words"]), tm["dur"], len(chunks_for(tm))))


if __name__ == "__main__":
    main()
