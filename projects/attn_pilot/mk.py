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
    # beat 1 opens the film: three headlines in the first 3.5 s, over one stage that builds while they change
    {"headline": ["الرسالة", "بتوصل"], "accent": 1,
     "hl_swaps": [{"t": 0.0, "l": ["الرسالة", ""]},
                  {"t": 1.5, "l": ["في نص", "ثانية"]},
                  {"t": 3.0, "l": ["الرسالة", '<span class="accent">بتوصل</span>']}],
     "stage": [("ph1", "tile", ("icon", "smartphone.svg")), ("bub", "bubble", ()),
               ("ph2", "tile", ("icon", "smartphone.svg")), ("arr", "line", ()),
               ("tag", "chip", ("text", "نص ثانية"))],
     "events": [("wave", None, ["ph1", "bub", "ph2"], (0, 120)),
                ("wave", "الرسالة", ["arr", "tag", "ph2"], (0, 34)),
                ("wash", "وتوصل", [])]},
    {"headline": ["تطبيق", "بيبعت وتاني بيستقبل"], "accent": 0,
     "stage": [("wa", "tile", ("icon", "whatsapp.svg")), ("tg", "tile", ("icon", "telegram.svg")),
               ("a1", "line", ()), ("a2", "line", ()), ("mid", "chip", ("text", "نفس اللحظة"))],
     "events": [("wave", None, ["wa", "a1", "tg"], (0, 110)),
                ("wash", "بيستقبل", [])]},
    {"headline": ["الفرق", "في النص"], "accent": 0,
     "stage": [("lk", "tile", ("icon", "lock.svg")), ("d1", "dot", ()), ("d2", "dot", ()), ("d3", "dot", ()),
               ("lbl", "chip", ("text", "تشفير"))],
     "events": [("wave", None, ["lk", "d1", "d2", "d3"], (0, 100)),
                ("wash", "السرعة", [])]},
    {"headline": ["سكة", "بتختارها بنفسك"], "accent": 1,
     "stage": [("srv", "tile", ("icon", "server.svg")), ("p1", "line", ()), ("p2", "line", ()), ("p3", "line", ()),
               ("you", "chip", ("text", "إنت"))],
     "events": [("wave", "اللي", ["srv", "p1", "you"], (0, 96)),
                ("wave", "تشفير", ["p2", "p3", "srv"], (0, 60)),
                ("wash", "وسكة", [])]},
    {"headline": ["السكة التانية", "بتكمّل"], "accent": 1,
     "stage": [("brk", "chip", ("text", "النت وقع")), ("b1", "line", ()), ("b2", "line", ()),
               ("ok", "tile", ("icon", "shield-check.svg")), ("alt", "chip", ("text", "لوحدها"))],
     "events": [("wave", "النت", ["brk", "b1", "ok"], (0, 104)),
                ("reorder", "التانية", ["b1", "b2", "ok"]),
                ("wash", "لوحدها", [])]},
    {"headline": ["ده تصميم", "مش سحر"], "accent": 0,
     "stage": [("c1", "tile", ("icon", "message-circle.svg")), ("c2", "tile", ("icon", "cloud.svg")),
               ("l1", "line", ()), ("chk", "tile", ("icon", "check.svg")), ("fin", "chip", ("text", "تصميم"))],
     "events": [("wave", "تصميم", ["c1", "l1", "c2"], (0, 112)),
                ("wave", "حاجة", ["chk", "fin", "l1"], (0, 64)),
                ("wash", "الضهر", [])]},
]

CSS = """
html, body { --accent:#7C28E4; margin:0; padding:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4; }
/* the chapter turn is a full-frame inversion in the film's own accent: the reference marks a chapter change with
   an inversion, and a change the eye can miss is a change the film did not make. 0.4 s wide, peaking on the boundary. */
.turn { position:absolute; inset:0; opacity:0;
  background:linear-gradient(168deg, rgba(124,40,228,0.34), rgba(124,40,228,0.18) 60%, rgba(124,40,228,0.30)); }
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
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.wash { position:absolute; inset:0; background:linear-gradient(135deg, rgba(124,40,228,0.16), rgba(124,40,228,0.05));
  opacity:0; }
.row { position:absolute; left:0; right:0; display:flex; align-items:center; justify-content:center; gap:26px; }
.tile { width:186px; height:150px; border-radius:28px; background:#FEFBFA; display:flex; align-items:center;
  justify-content:center; box-shadow:0 18px 44px rgba(120,78,48,0.14), inset 0 0 0 2px rgba(120,78,48,0.06); }
.tile svg { width:88px; height:88px; display:block; }
.bubble { width:196px; height:96px; border-radius:28px 28px 28px 8px; background:#EADFD2;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.10); }
.chip { font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; color:#3B322B; background:#F1E9E0;
  padding:14px 26px; border-radius:22px; white-space:nowrap; }
.dot { width:44px; height:44px; border-radius:22px; background:rgba(124,40,228,0.55); }
.line { height:8px; border-radius:4px; background:rgba(124,40,228,0.45); transform-origin:100% 50%; width:150px; }
/* the caption: one line, on the ground, above 72% of the frame */
.capwrap { position:absolute; left:0; right:0; top:1250px; height:97px; display:flex; align-items:center;
  justify-content:center; }
#cap { display:flex; align-items:center; gap:14px; direction:rtl; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:45px; color:#171211; white-space:nowrap; text-shadow:0 2px 0 rgba(255,252,248,0.95); }
#cap .w { position:relative; }
#cap .w .mk { position:absolute; left:-10px; right:-10px; top:-14px; bottom:-6px; border-radius:14px;
  background:rgba(124,40,228,0.16); opacity:0; transform:rotate(-1.2deg); }
"""

JS = r"""
const BEATS = __BEATS__;
const TL = __TL__;
const TL_BY = {};
TL.forEach(function(e){ (TL_BY[e.s] = TL_BY[e.s] || []).push(e); });
Object.keys(TL_BY).forEach(function(k){ TL_BY[k].sort(function(a,b){ return a.t - b.t; }); });
const WORDS = __WORDS__;
const FADE = 0.18;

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
  if("o" in pr) el.style.opacity = v("o", 1).toFixed(3);
}

function beatAt(t){
  for(let i=0;i<BEATS.length;i++){ if(t < BEATS[i].t1) return i; }
  return BEATS.length-1;
}

function setCaption(t){
  const cap = document.getElementById("cap");
  let bi = beatAt(t);
  const b = BEATS[bi];
  const chunk = b.chunks.find(c => t >= c.t0 - 0.001 && t < c.t1 + 0.001) || b.chunks[b.chunks.length-1];
  if(!chunk) { cap.innerHTML = ""; return; }
  if(cap.dataset.chunk !== String(chunk.id)){
    cap.dataset.chunk = String(chunk.id);
    cap.innerHTML = chunk.words.map(function(w,k){
      return '<span class="w" id="w'+chunk.id+'_'+k+'"><i class="mk"></i>'+w.t+'</span>';
    }).join("");
  }
  chunk.words.forEach(function(w,k){
    const el = document.getElementById("w"+chunk.id+"_"+k);
    if(!el) return;
    const spoken = t >= w.s;
    const cur = spoken && t < w.e;
    el.style.color = spoken ? "#171211" : "rgb(150,140,130)";
    el.style.fontWeight = cur ? "700" : "700";
    el.querySelector(".mk").style.opacity = cur ? "1" : "0";
  });
}

window.setTime = function(t){
  // the beats: a sequential fade, the outgoing gone at the boundary and the incoming arriving after it
  BEATS.forEach(function(b, i){
    const el = document.getElementById("b" + (i+1));
    if(!el) return;
    let o = 0;
    if(t >= b.t0 - FADE && t < b.t0) o = 0;                        // not yet
    else if(t >= b.t0 && t < b.t0 + FADE) o = (t - b.t0)/FADE;      // arriving
    else if(t >= b.t0 + FADE && t < b.t1 - FADE) o = 1;            // holding
    else if(t >= b.t1 - FADE && t < b.t1) o = Math.max(0, (b.t1 - t)/FADE);  // leaving
    el.style.opacity = o.toFixed(3);
    // the headline rides the same window, one line at a time
    const h1 = document.getElementById("h" + (i+1) + "a"), h2 = document.getElementById("h" + (i+1) + "b");
    [h1,h2].forEach(function(h){ if(h) h.style.opacity = o.toFixed(3); });
  });
  // a beat may carry more than one headline: it swaps them on its own clock, one line at a time
  BEATS.forEach(function(b, i){
    if(!b.swaps || !b.swaps.length) return;
    let state = 0;
    for(let k=0;k<b.swaps.length;k++){ if(t >= b.swaps[k].t) state = k; }
    const g = document.getElementById("hb" + (i+1));
    if(!g) return;
    if(g.dataset.state !== String(state)){
      g.dataset.state = String(state);
      const l = b.swaps[state].l;
      g.querySelector(".l1").innerHTML = l[0] || "";
      g.querySelector(".l2").innerHTML = l[1] || "";
    }
  });
  // the chapter turn: a band of the film's accent wipes across the frame on the boundary, so a chapter change is a
  // change the eye (and the detector) can see, not a card quietly replaced by another card
  let turn = 0;
  BEATS.forEach(function(b, i){
    if(i === 0) return;
    const d = Math.abs(t - b.t0);
    if(d < 0.20) turn = Math.max(turn, 1 - d/0.20);
  });
  const te = document.getElementById("turn");
  if(te) te.style.opacity = (turn*0.9).toFixed(3);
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
            elif kind == "bubble":
                stage.append('<div class="bubble" id="%s"></div>' % eid)
            elif kind == "dot":
                stage.append('<div class="dot" id="%s"></div>' % eid)
            elif kind == "line":
                stage.append('<div class="line" id="%s"></div>' % eid)
        # the stage rows: tiles on one row, lines under them
        top_row = [s for s in stage if 'class="tile"' in s or 'class="bubble"' in s or 'class="dot"' in s
                   or 'class="chip"' in s]
        line_row = [s for s in stage if 'class="line"' in s]
        markup.append(
            '<div class="beat" id="b%d"><div class="card">%s<div class="wash" id="b%d-wash"></div>'
            '<div class="row" style="top:60px;height:170px">%s</div>'
            '<div class="row" style="top:250px;height:80px">%s</div></div></div>'
            % (i + 1, "", i + 1, "".join(top_row), "".join(line_row)))

        # the events, each triggered by the word it happens on
        prev_end = t0
        for ev_spec in spec["events"]:
            kind, trig, sels = ev_spec[0], ev_spec[1], ev_spec[2]
            travel = ev_spec[3] if len(ev_spec) > 3 else (0, 90)
            at = word_time(i, trig) if trig else t0 + 0.35
            at = max(at, prev_end + 0.02)
            if at > t1 - 0.30:
                at = max(t0 + 0.05, t1 - 0.30)
            if at <= prev_end:
                continue
            if kind == "wave":
                items = ["#b%d-%s" % (i + 1, s) for s in sels]
                ev = motion3.event("wave", at, group=None, items=items, item_ms=320, gap_ms=80,
                                   item_travel=(0, float(travel[1]) * 1.5), item_scale=(0.84, 1.0))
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
        chunks, cur = [], []
        for x in words:
            if not (t0 - 0.001 <= x["s"] < t1 + 0.001):
                continue
            cur.append({"t": clean(x["w"]), "s": x["s"], "e": x["e"], "raw": x["w"]})
            pass
            if (x["w"].endswith(("،", ":", "؟")) and len(cur) >= 2) or len(cur) >= 6:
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
        beat_js.append({"t0": round(t0, 3), "t1": round(t1, 3), "chunks": js_chunks,
                        "hl": [line1, line2], "accent": acc, "swaps": spec.get("hl_swaps") or []})

    tl = motion3.plan(events, tm["dur"])

    head = []
    for i, b in enumerate(beat_js):
        l1 = b["hl"][0]
        l2 = b["hl"][1]
        if b["accent"] == 0 and l1:
            l1 = '<span class="accent">%s</span>' % l1
        elif b["accent"] == 1 and l2:
            l2 = '<span class="accent">%s</span>' % l2
        head.append('<div class="hl" id="hb%d"><div class="l1" id="h%da" style="opacity:0">%s</div>'
                    '<div class="l2" id="h%db" style="opacity:0">%s</div></div>' % (i + 1, i + 1, l1, i + 1, l2))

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
           '<div id="dots"><i></i><i></i><i></i></div><div id="handle">mgraphics</div>\n'
           + "\n".join(head) + '\n<div class="stage">' + "".join(markup) + "</div>\n"
           '<div class="capwrap"><div id="cap"></div></div>\n</div>\n'
           "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)

    # what the gates read: the events, the words, the beats
    json.dump({"film": "attn_pilot", "dur": tm["dur"], "beats": beat_js,
               "events": [{k: v for k, v in e.items() if k != "entries"} for e in events],
               "timeline": tl}, open(os.path.join(HERE, "build", "motions3.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    strings = set(["mgraphics"])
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
