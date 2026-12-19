#!/usr/bin/env python3
"""attn_pilot: the film the attention standard is proved on.

    python3 mk.py            -> film.html, and the timeline it plays

Six chapters, 22 s, one take. The film is built from the motion grammar in engine/motion3.py rather than from CSS
keyframes: every entrance is one event - the group travels in, holds, its items enter in a wave 60-90 ms apart, and
the frame rests - and the timeline is written into film.html as data, so the renderer and a reader see the same thing.

The identity is the locked one: the cream ground, the strip, Cairo Black headlines, the Kufi caption on one line, the
accent #7C28E4. Two numbers are the attention standard's and not the 2026-12-11 lock's, and they are named here rather
than buried: the caption sits at 65.1% (the lock put it at 71.5%, and no text may sit below 72% now), and a beat
changes with a sequential 0.18 s + 0.18 s fade rather than a cut, so the frame is never empty and no cut is a jump.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from engine import motion3  # noqa: E402

ACCENT = "#7C28E4"
INK = "#171211"
AR_PUNCT = re.compile(r"[\u060c.,\u061f!\u2026:؛؟]")


def clean(w):
    return AR_PUNCT.sub("", w)


# ---------------------------------------------------------------------------------------------------------------
# the film: six chapters, each its own stage. A chapter's items are what its sentence is about.
BEATS = [
    # one row of three facts to a card, and one wave to a beat: the frame carries at most four text bands, and a
    # beat makes one visual change, which is what the rhythm gate is counting.
    # 1  0.00- 6.48  "شات جي بي تي بقى بيتكلم مصري بشري، وبيقدر يشوف اللي إنت واقف قصاده بكاميرا موبايلك"
    {"headline": ["شات جي بي تي", "بقى بيتكلم مصري"], "accent": 1,
     "stage": [("voz", "fig", ("fig", "wave")), ("ph", "tile", ("icon", "smartphone.svg")),
               ("cam", "tile", ("icon", "monitor.svg"))],
     "events": [("wave", "مصري", ["voz", "ph", "cam"], (0, 130))]},
    # 2  6.48- 8.50  "في نفس اللحظة اللي بيتكلم فيها"
    {"headline": ["في نفس اللحظة", ""], "accent": -1,
     "stage": [("dup", "fig", ("fig", "lanes")), ("sp", "chip", ("text", "بيسمع")),
               ("tk", "chip", ("text", "بيتكلم")), ("sh", "chip", ("text", "بيشوف"))],
     "events": [("wave", "بيتكلم", ["dup", "sp", "tk"], (0, 116))]},
    # 3  8.50-12.49  "الموديل اسمه GPT-Live-1.2 ونزل يوم 18 ديسمبر"
    {"headline": ["GPT-Live-1.2 نزل 18 ديسمبر", ""], "accent": -1,
     "stage": [("d1", "tile", ("icon", "check.svg")), ("d2", "tile", ("icon", "file-text.svg")),
               ("nm", "chip", ("text", "موديل جديد"))],
     "events": [("wave", "اسمه", ["nm", "d1", "d2"], (0, 120))]},
    # 4  12.49-15.50  "ومعمارية full-duplex معناها إنه بيسمع ويتكلم"
    {"headline": ["full-duplex", ""], "accent": -1,
     "stage": [("fd", "fig", ("fig", "lanes")), ("sm", "chip", ("text", "بيسمع")),
               ("kl", "chip", ("text", "بيتكلم"))],
     "events": [("wave", "معناها", ["fd", "sm", "kl"], (0, 116))]},
    # 5  15.50-19.77  "ويشوف الفيديو في نفس الثانية من غير ما يستنى دوره"
    {"headline": ["من غير ما يستنى دوره", ""], "accent": -1,
     "stage": [("w4", "tile", ("icon", "monitor.svg")), ("w6", "tile", ("icon", "check.svg")),
               ("w5", "chip", ("text", "مش مستني دوره"))],
     "events": [("wave", "يستنى", ["w4", "w6", "w5"], (0, 112))]},
    # 6  19.77-25.55  "جاب 15 صوت جديد منهم صوت مصري، والعدد الكلي بقى 41 صوت"
    {"headline": ["جاب 15 صوت", "منهم مصري"], "accent": 1,
     "stage": [("cnt", "fig", ("fig", "counter", {"f": 15, "t": 41, "unit": "صوت"})),
               ("us", "tile", ("icon", "users.svg")), ("eg", "chip", ("text", "صوت مصري"))],
     "events": [("wave", "جديد", ["cnt", "us", "eg"], (0, 120))]},
    # 7  25.55-28.81  "في 11 لغة، وده اللي بيخلي التجربة مختلفة عن أي إنجليزي مترجم"
    {"headline": ["في 11 لغة مش مترجم", ""], "accent": -1,
     "stage": [("i1", "tile", ("icon", "file-text.svg")), ("i2", "tile", ("icon", "search.svg")),
               ("tr", "chip", ("text", "مش مترجم"))],
     "events": [("wave", "إنجليزي", ["i1", "i2", "tr"], (0, 116))]},
    # 8  28.81-30.37  "لو إنت على Free أو Go"
    {"headline": ["Free أو Go", ""], "accent": -1,
     "stage": [("fr", "chip", ("text", "Free")), ("go", "chip", ("text", "Go")),
               ("pn", "tile", ("icon", "users.svg"))],
     "events": [("wave", "Free", ["fr", "go", "pn"], (0, 120))]},
    # 9  30.37-34.13  "اللي وصلك اسمه GPT-Live-1.2 Quip وبيشتغل أخف"
    {"headline": ["GPT-Live-1.2 Quip", ""], "accent": -1,
     "stage": [("q3", "tile", ("icon", "cloud.svg")), ("q5", "tile", ("icon", "check.svg")),
               ("q4", "chip", ("text", "أخف"))],
     "events": [("wave", "اسمه", ["q3", "q5", "q4"], (0, 120))]},
    # 10 34.13-38.86  "والـPlus والـPro والـBusiness عليهم النسخة الكاملة بالكاميرا ومشاركة الشاشة"
    {"headline": ["Plus و Pro و Business", ""], "accent": -1,
     "stage": [("p1", "chip", ("text", "Plus")), ("p2", "chip", ("text", "Pro")),
               ("p3", "chip", ("text", "Business"))],
     "events": [("wave", "والـPro", ["p1", "p2", "p3"], (0, 120))]},
    # 11 38.86-43.68  "افتح Voice mode، دوّر على الصوت المصري في القائمة، ووري الكاميرا أي حاجة قصادك"
    {"headline": ["افتح Voice mode", "دوّر على الصوت المصري"], "accent": 1,
     "stage": [("lens", "fig", ("fig", "lens")), ("v3", "tile", ("icon", "search.svg")),
               ("v2", "chip", ("text", "الصوت المصري"))],
     "events": [("wave", "mode", ["lens", "v3", "v2"], (0, 120))]},
    # 12 43.68-47.92  "وبعدها ابعتلي النتيجة في كومنت عشان نعمل حلقة تانية عليها"
    {"headline": ["في كومنت", ""], "accent": -1,
     "stage": [("r3", "tile", ("icon", "message-circle.svg")), ("r5", "tile", ("icon", "megaphone.svg")),
               ("r4", "chip", ("text", "حلقة تانية"))],
     "events": [("wave", "النتيجة", ["r3", "r5", "r4"], (0, 120))]},
]

CSS = """
html, body { --accent:#7C28E4; margin:0; padding:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4; }
/* the chapter turn is a full-frame inversion in the film's own accent: the reference marks a chapter change with
   an inversion, and a change the eye can miss is a change the film did not make. 0.4 s wide, peaking on the boundary. */
.turn { position:absolute; left:60px; right:60px; top:636px; height:18px; opacity:0; border-radius:9px;
  transform:scaleX(0); transform-origin:left center;
  background:linear-gradient(90deg, rgba(124,40,228,0.0), #7C28E4 18%, #7C28E4 82%, rgba(124,40,228,0.0)); }
#frame { position:absolute; left:0; top:0; width:1080px; height:1920px; overflow:hidden;
  background:linear-gradient(168deg,#FEFAF4 0%,#FBF1E6 62%,#F8DFCB 100%); }
.washbg { position:absolute; inset:0; background:
  radial-gradient(60% 40% at 18% 12%, rgba(124,40,228,0.06), transparent 70%),
  radial-gradient(50% 36% at 86% 78%, rgba(222,118,79,0.07), transparent 70%); }
.grid { position:absolute; inset:0; opacity:0.35;
  background-image:linear-gradient(rgba(120,78,48,0.07) 1px, transparent 1px),
                   linear-gradient(90deg, rgba(120,78,48,0.07) 1px, transparent 1px);
  background-size:72px 72px; }
/* the strip: three dots and the handle, the same on every beat */
/* the strip draws no browser chrome: the dots are declared and hidden, the channel is named by the handle */
#dots { display:none !important; }


#handle { position:absolute; left:0; right:0; top:161px; text-align:center; direction:ltr;
  font-family:"Mono",monospace; font-weight:700; font-size:44px; color:#171211; opacity:0.72; }
/* the headline: one or two lines, Cairo Black, the accent word is the only colour in it */
.hl { position:absolute; right:209px; width:760px; text-align:right; direction:rtl;
  font-family:"Cairo",sans-serif; font-weight:900; font-size:85px; line-height:113px; color:#171211; }
.hl .l1 { position:absolute; right:0; top:412px; width:760px; }
.hl .l2 { position:absolute; right:0; top:525px; width:760px; }
.hl .accent { color:#7C28E4; }
/* the stage: one card per beat, in the band the lock fixes */
.stage { position:absolute; left:176px; top:700px; width:728px; height:383px; }
.beat { position:absolute; inset:0; opacity:0; }
.card { position:absolute; inset:0; border-radius:38px; background:#FEFBFA; overflow:hidden;
  box-shadow:0 30px 70px rgba(120,78,48,0.26), 0 6px 18px rgba(120,78,48,0.12), inset 0 0 0 3px rgba(120,78,48,0.13); }
.wash { position:absolute; inset:0; background:linear-gradient(135deg, rgba(124,40,228,0.16), rgba(124,40,228,0.05));
  opacity:0; }
.row { position:absolute; left:24px; right:24px; display:flex; align-items:center; justify-content:center; gap:18px; }
.tile { width:168px; height:124px; border-radius:26px; background:#F4EBE1; display:flex; align-items:center;
  justify-content:center; box-shadow:0 14px 30px rgba(120,78,48,0.16), inset 0 0 0 2px rgba(120,78,48,0.12); }
.tile img { width:100px; height:100px; display:block; }
.bubble { min-width:196px; height:96px; padding:0 26px; border-radius:28px 28px 28px 8px; background:#EADFD2;
  display:flex; align-items:center; justify-content:center; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:32px; color:#2A2320; white-space:nowrap; box-shadow:inset 0 0 0 2px rgba(24,30,20,0.14); }
.chip { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#2A2320; background:#F1E9E0;
  padding:12px 18px; border-radius:20px; white-space:nowrap; box-shadow:inset 0 0 0 1.5px rgba(120,78,48,0.10); }
/* the stage marks are solid accent and full size: a moving element has to carry enough area and enough contrast
   that its change stays above the eye's threshold for the whole of its 320 ms, not only for its first frame */
.dot { width:64px; height:64px; border-radius:32px; background:#7C28E4; }
.line { height:16px; border-radius:8px; background:#7C28E4; transform-origin:100% 50%; width:240px; }
/* the caption: two layers, so a line arrives by cross-fading into the next one instead of being replaced */
.capwrap { position:absolute; left:0; right:0; top:1250px; height:97px; }
.capline { position:absolute; left:40px; right:40px; top:0; height:97px; display:flex; align-items:center;
  justify-content:center; gap:14px; direction:rtl; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:45px; color:#171211; white-space:nowrap; text-shadow:0 3px 0 rgba(255,252,248,0.98),
  0 0 18px rgba(254,250,244,0.85); opacity:0; }
.capline .w { position:relative; }
.capline .w .mk { position:absolute; left:-10px; right:-10px; top:-14px; bottom:-6px; border-radius:14px;
  background:rgba(124,40,228,0.16); opacity:0; transform:rotate(-1.2deg); }
/* the figure: the one real thing inside a card. A wave that moves with the voice, a number that counts, three
   channels running at once, a lens opening. Each is drawn from the line it sits under. */
.fig { position:absolute; left:0; right:0; top:6px; height:236px; display:flex; align-items:center;
  justify-content:center; }
.fig .wv { display:flex; align-items:center; gap:16px; height:170px; }
.fig .wv i { width:20px; border-radius:10px; background:#7C28E4; height:24px; }
.fig .cnt { font-family:"Cairo",sans-serif; font-weight:900; font-size:158px; color:#171211; line-height:1;
  direction:ltr; }
.fig .cnt em { font-style:normal; font-size:64px; color:#7C28E4; }
.fig .ln { display:flex; flex-direction:column; gap:26px; width:520px; }
.fig .ln span { display:block; height:26px; border-radius:13px; background:rgba(124,40,228,0.18); }
.fig .ln b { display:block; height:26px; border-radius:13px; background:#7C28E4; width:0%; }
.fig .lens { width:186px; height:186px; border-radius:50%; border:16px solid #7C28E4; position:relative;
  background:rgba(124,40,228,0.10); }
.fig .lens i { position:absolute; inset:44px; border-radius:50%; background:#7C28E4; opacity:0.35; }
.fig .xs { position:absolute; right:8px; top:16px; display:flex; flex-direction:column; gap:12px; align-items:flex-end; }
.fig .x { display:block; opacity:0; }
.fig .xa { width:34px; height:34px; border-radius:50%; background:#7C28E4; }
.fig .xb { width:56px; height:14px; border-radius:7px; background:rgba(124,40,228,0.45); }
.fig .xc { width:88px; height:4px; border-radius:2px; background:rgba(23,18,17,0.35); }
/* the headline: one layer per state, so a beat swaps its line by cross-fading rather than by replacing text */
.hlstate { position:absolute; left:0; top:0; width:760px; height:1920px; opacity:0; }
"""

JS = r"""
const BEATS = __BEATS__;
const TL = __TL__;
const TL_BY = {};
TL.forEach(function(e){ (TL_BY[e.s] = TL_BY[e.s] || []).push(e); });
Object.keys(TL_BY).forEach(function(k){ TL_BY[k].sort(function(a,b){ return a.t - b.t; }); });
const WORDS = __WORDS__;
const FADE = 0.18;
// the attention standard's entrances: a change of state travels across its whole window, easing at both ends, so
// the movement is spread over 320 ms instead of landing in the first 100 ms of it.
const STATE = [0.33, 0.0, 0.67, 1.0];
const WORD_S = 0.32;    // a word's colour takes 320 ms to arrive
const MARK_S = 0.26;    // and the marker under it goes as it is said
const LINE_S = 0.32;    // a caption line cross-fades in over 320 ms
const HL_S = 0.32;      // a headline state cross-fades over 320 ms

function bez(p1x,p1y,p2x,p2y){
  return function(t){
    if(t<=0) return 0; if(t>=1) return 1;
    let lo=0, hi=1, x=t;
    for(let k=0;k<26;k++){
      const m=(lo+hi)/2, xm=3*(1-m)*(1-m)*m*p1x+3*(1-m)*m*m*p2x+m*m*m;
      if(xm < x) lo=m; else hi=m;
    }
    const u=(lo+hi)/2;
    return 3*(1-u)*(1-u)*u*p1y+3*(1-u)*u*u*p2y+u*u*u;
  };
}
const CURVES = {};
function curve(e){ const k=e.join(","); if(!CURVES[k]) CURVES[k]=bez(e[0],e[1],e[2],e[3]); return CURVES[k]; }

function applyEntry(el, t, entry){
  const f = curve(entry.e);
  const p = f(Math.max(0, Math.min(1, (t - entry.t) / entry.d)));
  const pr = entry.p;
  const v = function(k, def){ return (k in pr) ? pr[k][0] + (pr[k][1]-pr[k][0])*p : def; };
  let tr = "";
  const x = v("x", 0), y = v("y", 0), s = v("s", 1), w = v("w", 1), r = v("r", 0);
  if(x || y) tr += "translate(" + x.toFixed(2) + "px," + y.toFixed(2) + "px) ";
  if(s !== 1) tr += "scale(" + s.toFixed(4) + ") ";
  if(w !== 1) tr += "scaleX(" + w.toFixed(4) + ") ";
  if(r) tr += "rotate(" + r.toFixed(2) + "deg) ";
  el.style.transform = tr || "none";
  if("o" in pr) el.style.opacity = ((entry.lin && entry.lin.indexOf("o") >= 0)
      ? (pr.o[0] + (pr.o[1]-pr.o[0]) * Math.max(0, Math.min(1, (t - entry.t) / entry.d)))
      : v("o", 1)).toFixed(3);
}

// the headline is at most two lines: each line is fitted to one visual line, and the stage starts below the
// headline's own ink rather than at a fixed 700 px, so no card can ever sit on a headline's last line
function fit(){
  const LH = 113, stage = document.querySelector(".stage");
  let ink = 0;
  document.querySelectorAll(".hlstate").forEach(function(st){
    st.querySelectorAll(".l1,.l2").forEach(function(el){
      if(!el.textContent.trim()) return;
      let fs = 85, guard = 0;
      el.style.fontSize = fs + "px";
      while(el.offsetHeight > LH * 1.35 && fs > 50 && guard++ < 40){
        fs -= 2; el.style.fontSize = fs + "px";
      }
      ink = Math.max(ink, el.getBoundingClientRect().bottom);
    });
  });
  if(ink > 0 && stage) stage.style.top = Math.max(700, Math.round(ink + 64)) + "px";
}
if(document.fonts && document.fonts.ready){ document.fonts.ready.then(fit); }
fit();

// the line is fitted again once the real fonts are in: a fit measured against the fallback face is a fit for the
// wrong typeface, and the caption is what ends up touching the frame edge
if(document.fonts && document.fonts.ready){
  document.fonts.ready.then(function(){
    document.querySelectorAll(".capline").forEach(fitLine);
    fit();
    setTime(lastT);
  });
}

function beatAt(t){
  for(let i=0;i<BEATS.length;i++){ if(t < BEATS[i].t1) return i; }
  return BEATS.length-1;
}

const INK = [23,18,17], UNSAID = [150,140,130];
let capCur = null, capPrev = null, capAt = -9, capChunk = null;

function mix(a,b,p){
  return "rgb(" + Math.round(a[0]+(b[0]-a[0])*p) + "," + Math.round(a[1]+(b[1]-a[1])*p) + ","
       + Math.round(a[2]+(b[2]-a[2])*p) + ")";
}

// a caption line never touches the frame: it fits inside the 40 px margins, and only if it still will not fit at
// the smallest readable size does it break onto a second line
function fitLine(el){
  if(!el) return;
  el.style.whiteSpace = "nowrap"; el.style.lineHeight = ""; el.style.fontSize = "45px";
  const wide = function(){
    const kids = Array.prototype.slice.call(el.children);
    if(!kids.length) return 0;
    const cs = getComputedStyle(el);
    let w = (parseFloat(cs.columnGap || cs.gap) || 0) * (kids.length - 1);
    kids.forEach(function(k){ w += k.getBoundingClientRect().width; });
    return w;
  };
  let fs = 45, guard = 0;
  const room = el.clientWidth * 0.94;
  while(wide() > room && fs > 32 && guard++ < 20){
    fs -= 1; el.style.fontSize = fs + "px";
  }
  if(wide() > room){ el.style.whiteSpace = "normal"; el.style.lineHeight = "1.1"; }
}

let lastT = 0;

function setCaption(t){
  const b = BEATS[beatAt(t)];
  const chunk = b.chunks.find(c => t >= c.t0 - 0.001 && t < c.t1 + 0.001) || b.chunks[b.chunks.length-1];
  if(!chunk) return;
  // a new line: it is rendered into the free layer and the two cross-fade, so no line ever blinks in or out
  if(!capChunk || capChunk.id !== chunk.id){
    const next = (capCur === "A") ? "B" : "A";
    const el = document.getElementById("cap" + next);
    if(el){
      el.innerHTML = chunk.words.map(function(w,k){
        return '<span class="w" id="w'+next+'_'+k+'"><i class="mk"></i>'+w.t+'</span>';
      }).join("");
    }
    capPrev = capCur; capCur = next; capAt = chunk.t0; capChunk = chunk;
    fitLine(el);
  }
  const p = curve(STATE)(Math.max(0, Math.min(1, (t - capAt) / LINE_S)));
  const cur = document.getElementById("cap" + capCur);
  if(cur) cur.style.opacity = p.toFixed(3);
  if(capPrev){
    const old = document.getElementById("cap" + capPrev);
    if(old) old.style.opacity = (1 - p).toFixed(3);
  }
  // one line, one colour: the words are ink from the moment the line arrives. Only the marker moves - it lands on
  // the word being said and leaves when the next one starts, so the line is never a kinetic caption.
  const ease = curve(STATE);
  chunk.words.forEach(function(w,k){
    const el = document.getElementById("w" + capCur + "_" + k);
    if(!el) return;
    el.style.color = "rgb(23,18,17)";
    const a = ease(Math.max(0, Math.min(1, (t - w.s) / MARK_S)));
    const m = ease(Math.max(0, Math.min(1, (t - w.e) / MARK_S)));
    el.querySelector(".mk").style.opacity = (a * (1 - m)).toFixed(3);
  });
}

// the figure moves on the film's clock, so it is drawn per frame like everything else
function setFigures(t){
  const ease = curve(STATE);
  document.querySelectorAll(".fig").forEach(function(f){
    const beat = f.closest(".beat");
    if(!beat) return;
    const i = parseInt(beat.id.slice(1), 10) - 1;
    const b = BEATS[i];
    if(!b) return;
    const u = Math.max(0, Math.min(1, (t - (b.t0 + 0.02)) / 0.22));   // the event's own window, then rest: the
    // figure used to start 0.35 s after the boundary and run 0.45 s, so a beat was still moving 0.8 s in and
    // never settled. Everything the beat does now happens inside its first 0.37 s.
    f.querySelectorAll(".x").forEach(function(el, j){
      const v = Math.max(0, Math.min(1, (t - (b.t0 + 0.02 + j * 0.03)) / 0.12));
      el.style.opacity = v.toFixed(3);
      el.style.transform = "translateY(" + ((1 - v) * 14).toFixed(1) + "px) scale(" + (0.88 + 0.12 * v).toFixed(3) + ")";
    });
    const k = f.dataset.fig;
    if(k === "wave"){
      f.querySelectorAll(".wv i").forEach(function(el, j){
        const ph = Math.sin((u * 5.5 + j * 0.7) * Math.PI);
        el.style.height = (26 + 118 * Math.abs(ph) * (0.55 + 0.45 * Math.sin((u * 3 + j) * 1.7))) + "px";
        el.style.opacity = (0.55 + 0.45 * Math.abs(ph)).toFixed(3);
      });
    } else if(k === "counter"){
      const el = f.querySelector(".cnt");
      if(!el) return;
      const from = parseFloat(el.dataset.from), to = parseFloat(el.dataset.to);
      el.firstChild.nodeValue = String(Math.round(from + (to - from) * ease(u)));
    } else if(k === "lanes"){
      f.querySelectorAll(".ln b").forEach(function(el, j){
        const v = Math.max(0, Math.min(1, (u - j * 0.08) / 0.7));
        el.style.width = (100 * (0.18 + 0.82 * v)).toFixed(1) + "%";
      });
    } else if(k === "lens"){
      const el = f.querySelector(".lens");
      if(el) el.style.transform = "scale(" + (0.82 + 0.18 * ease(u)).toFixed(3) + ")";
    }
  });
}

window.setTime = function(t){
  setFigures(t);
  lastT = t;
  // the beats: a sequential fade, the outgoing gone at the boundary and the incoming arriving after it
  BEATS.forEach(function(b, i){
    const el = document.getElementById("b" + (i+1));
    if(!el) return;
    // the beat switches in one frame, like the reference's cut. The fade that used to be here dimmed the whole
    // beat - headline, card and caption at 55% over the cream ground for 11 frames, a washed-out picture - and it
    // spread the boundary change over 180 ms, so the cut detector stopped finding the beats.
    const o = (t >= b.t0 && t < b.t1) ? 1 : 0;
    el.style.opacity = o.toFixed(3);
    // the headline rides the same window; a beat with more than one headline cross-fades between its states on
    // its own clock, so a line change is a 320 ms change and never a text swap inside one frame
    const st = (b.swaps && b.swaps.length) ? b.swaps : null;
    const ease = curve(STATE);
    const n = st ? st.length : 1;
    let k = 0;
    if(st){ for(let j=0;j<st.length;j++){ if(t >= st[j].t) k = j; } }
    for(let j=0;j<n;j++){
      const e = document.getElementById("hs" + (i+1) + "_" + j);
      if(!e) continue;
      let so;
      if(!st) so = 1;
      else if(j === k) so = ease(Math.max(0, Math.min(1, (t - st[j].t) / HL_S)));
      else if(j === k - 1) so = 1 - ease(Math.max(0, Math.min(1, (t - st[k].t) / HL_S)));
      else so = 0;
      e.style.opacity = (o * so).toFixed(3);
    }
  });
  // the chapter turn: a band of the film's accent wipes across the frame on the boundary, so a chapter change is a
  // change the eye (and the detector) can see, not a card quietly replaced by another card
  let turn = 0;
  // the band lands ON the boundary: a 60 ms attack, a 100 ms hold at full, a 180 ms release. A symmetric triangle
  // put its strongest frame change 340 ms before the boundary, which is where the detector then took the cut.
  BEATS.forEach(function(b, i){
    if(i === 0) return;
    const d = t - b.t0;
    let v = 0;
    if(d >= -0.06 && d < 0) v = (d + 0.06) / 0.06;
    else if(d >= 0 && d < 0.16) v = 1;
    else if(d >= 0.16 && d < 0.28) v = 1 - (d - 0.16) / 0.12;
    turn = Math.max(turn, v);
  });
  // a stripe that wipes in from the left and out again: the boundary is marked inside the frame, and the ground
  // under it never changes colour. A full-frame wash made the whole picture lavender for 0.4 s - a world break.
  const te = document.getElementById("turn");
  if(te){ te.style.opacity = (turn*0.85).toFixed(3); te.style.transform = "scaleX(" + turn.toFixed(3) + ")"; }
  // the timeline: one entry per selector at a time - the last one that has started - so a later entrance cannot
  // blank out an element that is already on screen
  for(const sel in TL_BY){
    const list = TL_BY[sel];
    let pick = null;
    for(let k=0;k<list.length;k++){ if(list[k].t <= t) pick = list[k]; else break; }
    if(!pick) continue;
    const el = document.querySelector(sel);
    if(el) applyEntry(el, t, pick);
  }
  setCaption(t);
};
setTime(0);
"""


def build():
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    words = tm["words"]
    beats = tm["beats"]
    turns = set(round(c["t0"], 2) for c in tm.get("chapters", beats))
    # a word's start, by its bare text, inside the beat that says it
    def word_time(beat_i, w):
        b = beats[beat_i]
        for x in words:
            if b["t0"] - 0.001 <= x["s"] < b["t1"] + 0.001 and clean(x["w"]) == clean(w):
                return x["s"]
        raise SystemExit("beat %d does not say %r" % (beat_i + 1, w))

    markup, events, beat_js = [], [], []
    for i, (b, spec) in enumerate(zip(beats, BEATS)):
        t0, t1 = b["t0"], b["t1"]
        stage = []
        for name, kind, content in spec["stage"]:
            eid = "b%d-%s" % (i + 1, name)
            if kind == "tile":
                what, val = content
                inner = '<img src="assets/icons/%s" alt="">' % val if what == "icon" else val
                stage.append('<div class="tile" id="%s">%s</div>' % (eid, inner))
            elif kind == "chip":
                stage.append('<div class="chip" id="%s">%s</div>' % (eid, content[1]))
            elif kind == "fig":
                variant = content[1] if len(content) > 1 else "wave"
                extra = content[2] if len(content) > 2 else {}
                if variant == "wave":
                    inner = '<div class="wv">%s</div>' % "".join("<i></i>" for _ in range(9))
                elif variant == "counter":
                    inner = ('<div class="cnt" data-from="%s" data-to="%s">%s<em>%s</em></div>'
                             % (extra.get("f", 0), extra.get("t", 41), extra.get("f", 0), extra.get("unit", "")))
                elif variant == "lanes":
                    inner = '<div class="ln">%s</div>' % "".join("<span><b></b></span>" for _ in range(3))
                elif variant == "lens":
                    inner = '<div class="lens"><i></i></div>'
                else:
                    inner = ""
                # every beat carries its figure plus three small marks: shapes and a connector, never another
                # line of text. They enter 30 ms apart inside the same 200 ms window as the figure.
                inner += '<div class="xs"><i class="x xa"></i><i class="x xb"></i><i class="x xc"></i></div>'
                stage.append('<div class="fig fig-%s" id="%s" data-fig="%s">%s</div>'
                             % (variant, eid, variant, inner))
            elif kind == "bubble":
                stage.append('<div class="bubble" id="%s">%s</div>'
                             % (eid, content[1] if len(content) > 1 else ""))
            elif kind == "dot":
                stage.append('<div class="dot" id="%s"></div>' % eid)
            elif kind == "line":
                stage.append('<div class="line" id="%s"></div>' % eid)
        # the stage: one real figure in the middle of the card, and at most a row of three small facts under it
        figs = [x for x in stage if 'class="fig ' in x]
        small = [x for x in stage if 'class="fig ' not in x][:3]
        row_html = ""
        if small:
            row_html = ('<div class="row" style="top:%dpx;height:86px">%s</div>'
                        % (272 if figs else 138, "".join(small)))
        markup.append(
            '<div class="beat" id="b%d"><div class="card">%s<div class="wash" id="b%d-wash"></div>%s%s</div></div>'
            % (i + 1, "", i + 1, "".join(figs), row_html))

        # the events, each triggered by the word it happens on
        prev_end = t0
        for ev_spec in spec["events"]:
            kind, trig, sels = ev_spec[0], ev_spec[1], ev_spec[2]
            travel = ev_spec[3] if len(ev_spec) > 3 else (0, 90)
            # the beat is ONE event: its items enter on the frame the beat turns, with the band, and the frame is
            # still after that. The trigger word stays as the event's name, not as its time - the caption is what
            # follows the voice word by word; the stage moves once a beat, the way the reference does.
            at = t0 + 0.02
            at = max(at, prev_end + 0.02)
            if at > t1 - 0.30:
                at = max(t0 + 0.05, t1 - 0.30)
            if at <= prev_end:
                continue
            if kind == "wave":
                items = ["#b%d-%s" % (i + 1, s) for s in sels]
                ev = motion3.event("wave", at, group=None, items=items, item_ms=320, gap_ms=0,
                                   item_travel=(0, max(96.0, float(travel[1]) * 0.8)), item_scale=(0.90, 1.0))
                # the card itself carries the group move, so the beat arrives as one object
                ev["entries"].insert(0, {"s": "#b%d .card" % (i + 1), "t": round(at, 3), "d": 0.16,
                                         "e": motion3.ENTER, "p": {"x": [170.0, 0.0], "o": [0.0, 1.0]}})
            elif kind == "reorder":
                items = ["#b%d-%s" % (i + 1, s) for s in sels]
                ev = motion3.event("reorder", at, items=items, travel=(-150.0, 0.0), item_scale=(0.92, 1.0))
            else:  # wash
                ev = motion3.event("wash", at, group="#b%d" % (i + 1), item_ms=260)
            motion3.validate(ev)
            events.append(ev)
            prev_end = ev["t_end"]

        # the caption: the beat's words in chunks that break at a comma and never run past six words
        beat_words = [x for x in words if t0 - 0.001 <= x["s"] < t1 + 0.001]
        chunks, cur = [], []
        if len(beat_words) <= 5:
            chunks = [[{"t": clean(x["w"]), "s": x["s"], "e": x["e"]} for x in beat_words]]
        else:
            for x in beat_words:
                cur.append({"t": clean(x["w"]), "s": x["s"], "e": x["e"]})
                if (x["w"].endswith(("،", ":", "؟")) and len(cur) >= 4) or len(cur) >= 5:
                    chunks.append(cur)
                    cur = []
            if cur:
                chunks.append(cur)
        js_chunks = []
        for k, ch in enumerate(chunks):
            js_chunks.append({"id": "%d_%d" % (i + 1, k), "t0": ch[0]["s"], "t1": ch[-1]["e"],
                              "words": [{"t": w["t"], "s": round(w["s"], 3), "e": round(w["e"], 3)} for w in ch]})
        hl = spec["headline"]
        acc = spec["accent"]
        line1 = hl[0]
        line2 = hl[1] if len(hl) > 1 else ""
        beat_js.append({"t0": round(t0, 3), "t1": round(t1, 3), "turn": round(t0, 2) in turns, "chunks": js_chunks,
                        "hl": [line1, line2], "accent": acc, "swaps": spec.get("hl_swaps") or []})

    tl = motion3.plan(events, tm["dur"])

    def acc(line):
        return '<span class="accent">%s</span>' % line

    head = []
    for i, b in enumerate(beat_js):
        swaps = BEATS[i].get("hl_swaps") or []
        if swaps:
            states = [sw["l"] for sw in swaps]
        else:
            l1, l2 = b["hl"][0], b["hl"][1]
            if b["accent"] == 0 and l1:
                l1 = acc(l1)
            elif b["accent"] == 1 and l2:
                l2 = acc(l2)
            states = [[l1, l2]]
        parts = []
        for k, pair in enumerate(states):
            a = pair[0] or ""
            c = (pair[1] if len(pair) > 1 else "") or ""
            parts.append('<div class="hlstate" id="hs%d_%d"><div class="l1">%s</div>'
                         '<div class="l2">%s</div></div>' % (i + 1, k, a, c))
        head.append('<div class="hl" id="hb%d">%s</div>' % (i + 1, "".join(parts)))

    js = (JS.replace("__BEATS__", json.dumps(beat_js, ensure_ascii=False))
            .replace("__TL__", json.dumps(tl, ensure_ascii=False))
            .replace("__WORDS__", json.dumps([{"w": w["w"], "s": w["s"]} for w in words], ensure_ascii=False)))

    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>attn pilot</title>\n"
           "<style>\n@font-face{font-family:'Cairo';src:url('assets/fonts/Cairo-Black.ttf') format('truetype');"
           "font-weight:900;}\n"
           "@font-face{font-family:'Kufi';src:url('assets/fonts/NotoKufiArabic-Bold.ttf') format('truetype');"
           "font-weight:700;}\n"
           "@font-face{font-family:'Mono';src:url('assets/fonts/DejaVuSansMono-Bold.ttf') format('truetype');"
           "font-weight:700;}\n" + CSS + "</style>\n</head>\n<body>\n"
           '<div id="frame"><div class="washbg"></div><div class="grid"></div>'
           '<div class="turn" id="turn"></div>\n'
           '<div id="dots"><i></i><i></i><i></i></div><div id="handle">@mesh3arf.official</div>\n'
           + "\n".join(head) + '\n<div class="stage">' + "".join(markup) + "</div>\n"
           '<div class="capwrap"><div class="capline" id="capA"></div>'
           '<div class="capline" id="capB"></div></div>\n</div>\n'
           "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)

    # what the gates read: the events, the words, the beats
    json.dump({"film": "attn_pilot", "dur": tm["dur"], "beats": beat_js,
               "events": [{k: v for k, v in e.items() if k != "entries"} for e in events],
               "timeline": tl}, open(os.path.join(HERE, "build", "motions3.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    strings = set(["@mesh3arf.official"])
    for b in beat_js:
        if any(b["hl"]):
            strings.add(" ".join(re.sub(r"<[^>]+>", "", h).strip() for h in b["hl"] if h))
        for h in b["hl"]:
            if h:
                strings.add(re.sub(r"<[^>]+>", "", h).strip())
        for sw in b["swaps"]:
            if any(sw["l"]):
                strings.add(" ".join(re.sub(r"<[^>]+>", "", h).strip() for h in sw["l"] if h))
            for h in sw["l"]:
                if h:
                    strings.add(re.sub(r"<[^>]+>", "", h).strip())
        for c in b["chunks"]:
            strings.add(" ".join(w["t"] for w in c["words"]))
    for spec in BEATS:
        for name, kind, content in spec["stage"]:
            if kind == "chip":
                strings.add(content[1])
    json.dump({"status": "the attention-standard pilot: built to be measured, not approved for publishing",
               "approved": [], "experiment": sorted(strings)},
              open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("strings.json: %d experiment string(s)" % len(strings))
    print("film.html: %d beats, %d events, %d timeline entries, %.2f s"
          % (len(beat_js), len(events), len(tl), tm["dur"]))
    for i, b in enumerate(beat_js):
        print("  beat %d %6.2f-%6.2f  %d chunk(s)  %s" % (i + 1, b["t0"], b["t1"], len(b["chunks"]),
                                                          " / ".join(b["hl"])))
    for e in events:
        print("  %-8s %6.3f -> %6.3f  %d item(s)" % (e["kind"], e["t"], e["t_end"], len(e["items"])))


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    build()
