#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Film 3's page, generated from the measured take. DO NOT HAND-EDIT film.html.

    python3 projects/brainrot/mk_full.py

Reads   cut_table.json (32 shots, each on the first word of its clause) and script.txt
Writes  film.html, content/strings.json, gates/declaration.json

The film is one object - a track that is filled - recomposed once per script line. The world is an endless feed
sliding up behind a sheet of paper: the surface carries the subject, the objects stay on the paper.
"""
import json
import os

P = os.path.dirname(os.path.abspath(__file__))
cuts = json.load(open(os.path.join(P, "cut_table.json"), encoding="utf-8"))
FILM_END = cuts["film_end"]

# headline per shot: short, drawn at the top. Every word here is a word of his script, which is what the
# script-match gate checks (word by word, not as a phrase).
HL = {
    1: "جملة كل يوم", 2: "التيك توك بوّظ مخك", 3: "ومبقيتش تكمّل",
    4: "الرقم اللي بيستدلوا بيه", 5: "٨ ثواني", 6: "أقل من سمكة ذهبية",
    7: "الرقم ده مش من بحث", 8: "BBC رجّعت السلسلة", 9: "لتقرير Microsoft Canada ٢٠١٥",
    10: "Statistic Brain", 11: "Nature، مايو ٢٠٢٦", 12: "القدرة مش بتقل",
    13: "Psychological Bulletin ٢٠٢٥", 14: "٧١ دراسة و٩٨ ألف واحد", 15: "ارتباط بالاكتئاب والقلق",
    16: "١٤ دراسة بس", 17: "كلها في الصين", 18: "ارتباط مش سببية",
    19: "دراسة على ٤٩٧ واحد", 20: "بوقت استخدام من الجهاز", 21: "مفيش علاقة بالانتباه",
    22: "اللي بيتفرج أكتر فاكر أقل", 23: "يبقى إيه اللي بيحصل؟", 24: "تجربة JEP ٢٠٢٤",
    25: "٧ تجارب و١٢٠٠ واحد", 26: "بيحس بملل أكتر", 27: "مش أقل",
    28: "مخك مش متعفّن", 29: "اللي بيتكسّر إنك تخلّص", 30: "بتسحب وتسيب قبل الآخر",
    31: "جرّب مرة واحدة", 32: "سيب الفيديو يخلّص",
}

beats = []
for b in cuts["beats"]:
    n = b["beat"]
    beats.append({"t0": b["t0"], "t1": b["t1"], "line": b["line"], "shot": n,
                  "hl": HL[n], "cap": b["text"]})

strings = sorted({b["hl"] for b in beats} | {b["cap"] for b in beats} |
                 {"انتباه", "ذاكرة", "٠", "−0.15", "١٠٠٪", "الصين", "٩٨٬٠٠٠", "٧١", "١٤", "٤٩٧", "١٢٠٠",
                  "٨ ثواني", "٩ ثواني", "ارتباط ≠ سببية", "@mesh3arf.official"})

CSS = """
@font-face{font-family:'Noto Kufi Arabic';src:url('assets/fonts/NotoKufiArabic-Black.ttf');font-weight:900}
@font-face{font-family:'Noto Kufi Arabic';src:url('assets/fonts/NotoKufiArabic-Bold.ttf');font-weight:700}
@font-face{font-family:'Noto Kufi Arabic';src:url('assets/fonts/NotoKufiArabic-Medium.ttf');font-weight:500}
:root{--ground:#FEFAF4;--ink:#171211;--accent:#7C28E4;--chip:#F7F0E7;--grey:#74706B;}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ground);color:var(--ink)}
body{font-family:'Noto Kufi Arabic',sans-serif;direction:rtl;-webkit-font-smoothing:antialiased}
#world{position:absolute;inset:0;overflow:hidden}
.feed{position:absolute;top:0;bottom:0;width:118px;overflow:hidden}
.feed.l{left:0}.feed.r{right:0}
.feed i{position:absolute;display:block;width:92px;height:124px;border-radius:16px;left:13px;
        background:linear-gradient(180deg,rgba(23,18,17,.16),rgba(23,18,17,.09));
        border:2px solid rgba(23,18,17,.10)}
.feed i.wide{height:168px}
#sheet{position:absolute;left:120px;top:300px;width:840px;height:1150px;background:var(--ground);
       border-radius:26px;box-shadow:0 18px 60px rgba(23,18,17,.10), 0 0 0 2px rgba(23,18,17,.06)}
#hdr{position:absolute;top:161px;left:0;width:1080px;text-align:center;font-size:44px;font-weight:700;
     color:var(--grey);direction:ltr;letter-spacing:.2px}
#dots{position:absolute;top:169px;left:150px;display:flex;gap:21px}
#dots b{width:24px;height:24px;border-radius:50%;background:var(--ink);display:block;opacity:.85}
#hl{position:absolute;left:200px;top:392px;width:680px;text-align:center;font-weight:900;
    font-size:58px;line-height:1.9;color:var(--ink)}
#stage{position:absolute;left:140px;top:700px;width:800px;height:600px}
#cap{position:absolute;left:34px;top:1352px;width:1012px;height:96px;border-radius:48px;
     background:var(--chip);display:flex;align-items:center;justify-content:center;
     font-size:38px;font-weight:700;line-height:1.4;color:var(--ink);padding:0 28px;white-space:nowrap}
.el{position:absolute;will-change:transform,opacity}
.track{height:22px;border-radius:11px;background:rgba(23,18,17,.13);overflow:hidden}
.track b{display:block;height:100%;border-radius:11px;background:var(--accent);float:right}
.thumb{width:96px;height:96px;border-radius:50%;background:rgba(23,18,17,.90)}
.card{border-radius:24px;background:#fff;box-shadow:0 10px 30px rgba(23,18,17,.10),0 0 0 2px rgba(23,18,17,.07);
      display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:18px}
.big{font-weight:900;font-size:74px;line-height:1.6}
.mid{font-weight:700;font-size:40px;line-height:1.6}
.sml{font-weight:700;font-size:30px;line-height:1.6;color:var(--grey)}
.cell{position:absolute;width:52px;height:52px;border-radius:10px;background:rgba(23,18,17,.10)}
.cell.on{background:var(--accent)}
.cell.cn{background:#C8452F}
.rowlab{font-weight:700;font-size:38px;line-height:1.6}
"""

JS_HELP = """
const clamp=(x,a,b)=>x<a?a:(x>b?b:x);
const ease=p=>p<0?0:(p>1?1:(p*p*(3-2*p)));
const seg=(t,a,b)=>clamp((t-a)/(b-a||1e-6),0,1);
const lerp=(a,b,p)=>a+(b-a)*p;
function el(cls,parent,html){const d=document.createElement('div');d.className=cls;if(html)d.innerHTML=html;(parent||stage).appendChild(d);return d;}
function box(e,x,y,w,h){e.style.left=x+'px';e.style.top=y+'px';if(w!=null)e.style.width=w+'px';if(h!=null)e.style.height=h+'px';return e;}
function show(e,on){e.style.opacity=on?1:0;return e;}
function put(e,x,y,s,o){e.style.transform='translate('+x+'px,'+y+'px) scale('+(s==null?1:s)+')';e.style.opacity=(o==null?1:o);return e;}
"""

JS_WORLD = """
// the world: an endless feed sliding up behind the paper, never resolving into anything readable
const feeds=[document.querySelector('.feed.l'),document.querySelector('.feed.r')];
const cards=[];
feeds.forEach((f,side)=>{for(let k=0;k<9;k++){const c=document.createElement('i');
  if(k%3===0)c.className='wide';f.appendChild(c);cards.push({el:c,side:side,k:k});}});
function drawWorld(t){
  cards.forEach(c=>{
    const pitch=196, span=pitch*9, y=((c.k*pitch - t*26)%span+span)%span - 160;
    c.el.style.transform='translateY('+y.toFixed(1)+'px)';
    c.el.style.opacity=(0.55+0.45*Math.sin(t*0.7+c.k)).toFixed(2);
  });
}
"""


def js_lines():
    return r"""
// ---- one object, recomposed: the track. Every line draws from (t - its own shot start), never from a keyframe.
const S = {};                                   // element handles, created once
function mkTrack(y,h){const w=el('el track',stage);w.style.top=y+'px';w.style.left='40px';w.style.width='720px';
  if(h)w.style.height=h+'px';const f=document.createElement('b');w.appendChild(f);return {w:w,f:f};}
const T1=mkTrack(200), T2=mkTrack(330), T3=mkTrack(470);
const THUMB=box(el('el thumb',stage),0,0,96,96);
const CARD_A=box(el('el card',stage,'<div class="big">٨ ثواني</div><div class="sml">ثانية</div>'),0,0,300,240);
const CARD_B=box(el('el card',stage,'<div class="big">٩ ثواني</div>'),0,0,300,240);
const READ=el('el big',stage,'0');
const CH1=box(el('el card',stage,'<div class="mid">BBC</div>'),0,0,250,150);
const CH2=box(el('el card',stage,'<div class="mid">Microsoft Canada</div><div class="sml">٢٠١٥</div>'),0,0,300,190);
const CH3=box(el('el card',stage,'<div class="mid">Statistic Brain</div>'),0,0,290,150);
const CONN=el('el',stage,'<svg width="800" height="40"><line x1="800" y1="20" x2="800" y2="20" stroke="#7C28E4" stroke-width="6" stroke-linecap="round"/></svg>');
const NAT=box(el('el card',stage,'<div class="mid">Nature</div><div class="sml">٦ مايو ٢٠٢٦</div>'),0,0,420,210);
const NATL=el('el mid',stage,'القدرة نفسها على الانتباه');
const CELLS=[];for(let i=0;i<71;i++){const c=el('el cell',stage);CELLS.push(c);}
const COUNT=el('el big',stage,'٠');
const STAMP=el('el mid',stage,'ارتباط ≠ سببية');
const AX1=el('el rowlab',stage,'انتباه'), V1=el('el big',stage,'٠');
const AX2=el('el rowlab',stage,'ذاكرة'), V2=el('el big',stage,'−0.15');
const BORE=el('el',stage,'<div style="width:150px;height:420px;border-radius:18px;background:rgba(23,18,17,.10);position:relative"><b style="position:absolute;bottom:0;left:0;width:100%;height:0;background:#C8452F;border-radius:18px;display:block"></b></div>');
const CHECK=el('el',stage,'<svg width="220" height="220"><path d="M30 118 L92 176 L196 52" fill="none" stroke="#2E7D32" stroke-width="18" stroke-linecap="round" stroke-linejoin="round"/></svg>');

function hideAll(){[T1,T2,T3].forEach(o=>{o.w.style.opacity=0;o.f.style.width='0px';});
  [THUMB,CARD_A,CARD_B,READ,CH1,CH2,CH3,CONN,NAT,NATL,COUNT,STAMP,AX1,AX2,V1,V2,BORE,CHECK]
    .forEach(e=>e.style.opacity=0);CELLS.forEach(c=>c.style.opacity=0);}

function line1(t,b){                                   // the claim, and a thumb about to watch
  const p=seg(t,b.t0,b.t1), q=ease(p);
  const sh=Math.sin((t-b.t0)*22)*2.2*Math.max(0,1-p*1.6);
  show(T1.w,1); put(T1.w,sh,0,1,1); T1.f.style.width='0px';
  const ty=lerp(-150, 60, q);
  put(THUMB, 560+sh*1.4, 130+ty, lerp(1.15,.92,q), 1);
}
function line2(t,b){                                   // the number, and the fish it is compared to
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(T1.w,1); put(T1.w,0,0,1,1); T1.f.style.width=(lerp(0,0.18,q)*720)+'px';
  put(CARD_A, lerp(20,90,q), 120, 1, 1); put(CARD_B, lerp(470,420,q), 150, 1, 1);
  const s=1+0.35*ease(seg(p,0.45,0.95)); CARD_A.style.transform+=' scale('+s+')';
  show(READ,1); READ.textContent=String(Math.round(lerp(0,8,q))); put(READ, 300, 380, 1, 1);
}
function line3(t,b){                                   // the chain of re-quotes, drawn right to left
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(CH1,1);show(CH2,1);show(CH3,1);show(CONN,1);
  put(CH1, 20, 40, 1, 1); put(CH2, 250, 210, 1, 1); put(CH3, 470, 400, 1, 1);
  const ln=CONN.querySelector('line'), len=760*q;
  ln.setAttribute('x1', 780); ln.setAttribute('x2', 780-len);
  const lock=k=>1+0.04*Math.max(0,1-Math.abs(seg(p,0.3+k*0.2,0.42+k*0.2)-0.5)*2);
  CH1.style.transform+=' scale('+lock(0)+')'; CH2.style.transform+=' scale('+lock(1)+')'; CH3.style.transform+=' scale('+lock(2)+')';
}
function line4(t,b){                                   // the science holds
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(NAT,1); show(NATL,1);
  put(NAT, 190, lerp(-160,60,q), 1, 1);
  const typed=Math.round(seg(p,0.35,0.95)*20);
  NATL.textContent='القدرة نفسها على الانتباه'.slice(0,Math.max(0,typed));
  put(NATL, 190, 300, 1, 1);
}
function line5(t,b){                                   // 71 studies, 98,000 people
  const p=seg(t,b.t0,b.t1), q=ease(p);
  CELLS.forEach((c,i)=>{const col=i%10, row=Math.floor(i/10);
    box(c, 40+col*72, 20+row*72, 52, 52); show(c, i/71<q?1:0);});
  show(COUNT,1); COUNT.textContent=Math.round(lerp(0,98000,q)).toLocaleString('en-US').replace(/,/g,'٬');
  put(COUNT, 40, 540, 1, 1);
}
function line6(t,b){                                   // what that review actually measured
  const p=seg(t,b.t0,b.t1), q=ease(p);
  CELLS.forEach((c,i)=>{const col=i%10, row=Math.floor(i/10);
    box(c, 40+col*72, 20+row*72, 52, 52); c.className='el cell';
    const lit=i%5===0;                                   // 14 of 71, spread the way the studies were
    show(c, lit?1:Math.max(0,1-q*1.5)); if(lit&&i<70)c.classList.add('cn');});
  show(STAMP,1); put(STAMP, 40, 560, lerp(1.4,1,ease(seg(p,0.4,0.8))), seg(p,0.35,0.7));
}
function line7(t,b){                                   // the study that measured the phone
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(T1.w,1); put(T1.w,0,0,1,1); T1.f.style.width='0px';
  show(AX1,1);show(V1,1);show(AX2,1);show(V2,1);
  put(AX1, 20, 20, 1, 1); put(V1, 520, 20, 1, 1);
  put(AX2, 20, 220, 1, 1); put(V2, 500, 220+lerp(-120,0,q), 1, 1);
  V1.style.color = q>0.5?'#74706B':'#171211';
}
function line8(t,b){                                   // seven swipes, and the boredom that builds
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(T2.w,1); put(T2.w,0,0,1,1); T2.f.style.width=(720*(1-seg((t*7)%1,0.85,1)))+'px';
  show(T3.w,1); put(T3.w,0,140,1,1); T3.f.style.width=(720*q)+'px';
  show(BORE,1); put(BORE, 620, 20, 1, 1);
  const fill=Math.round(q*7)/7; BORE.querySelector('b').style.height=(fill*420)+'px';
}
function line9(t,b){                                   // the turn: one of them finishes
  const p=seg(t,b.t0,b.t1), q=ease(p);
  show(T1.w,1); show(T2.w,1); put(T2.w,0,240,1,0.35);
  put(T1.w,0,0,1,1); T1.f.style.width=(720*Math.min(1,q*1.05))+'px';
  show(READ,1); READ.textContent=q>0.98?'١٠٠٪':''; put(READ, 250, 60, 1, 1);
}
function line10(t,b){                                  // the only instruction
  const p=seg(t,b.t0,b.t1);
  show(T1.w,1); put(T1.w,0,0,1,1); T1.f.style.width='720px';
  show(CHECK,1); const draw=ease(seg(p,0.05,0.55));
  const path=CHECK.querySelector('path'); const L=path.getTotalLength();
  path.style.strokeDasharray=L; path.style.strokeDashoffset=L*(1-draw);
  put(CHECK, 290, -110, 1, 1);
  put(T1.w, 0, Math.sin(p*Math.PI*2)*2, 1, 1);
}

const LINES={1:line1,2:line2,3:line3,4:line4,5:line5,6:line6,7:line7,8:line8,9:line9,10:line10};

function setTime(t){
  t=Math.max(0,Math.min(T-0.001,t));
  let b=BEATS[BEATS.length-1];
  for(const x of BEATS){ if(t>=x.t0&&t<x.t1){b=x;break;} }
  document.getElementById('hl').textContent=b.hl;
  document.getElementById('cap').textContent=b.cap;
  hideAll(); drawWorld(t);
  (LINES[b.line]||function(){})(t,b);
}
window.setTime=setTime;
"""


def build():
    html = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>brainrot</title><style>%s</style></head><body>
<div id="world"><div class="feed l"></div><div class="feed r"></div></div>
<div id="sheet"></div>
<div id="hdr">@mesh3arf.official</div><div id="dots"><b></b><b></b><b></b></div>
<div id="hl"></div><div id="stage"></div><div id="cap"></div>
<script>const BEATS=%s;const T=%s;</script>
<script>%s%s%s</script>
</body></html>""" % (CSS, json.dumps(beats, ensure_ascii=False), FILM_END, JS_HELP, JS_WORLD, js_lines())
    open(os.path.join(P, "film.html"), "w", encoding="utf-8").write(html)
    json.dump(strings, open(os.path.join(P, "content", "strings.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    shots = [{"t0": b["t0"], "t1": b["t1"]} for b in beats]
    json.dump({"shots": shots}, open(os.path.join(P, "gates", "declaration.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("wrote film.html (%d shots, %.2f s), strings.json (%d), declaration.json" % (len(beats), FILM_END, len(strings)))


if __name__ == "__main__":
    build()
