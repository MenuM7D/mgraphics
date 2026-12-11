const BEATS = __BEATS__;
const WORDS = __WORDS__;
const CHUNKS_ALL = __CHUNKS__.flat();
const ENV = [];
const MAXPILL = 660, PAD = 41, GAP = 12, FONT = '700 45px Kufi';
const D = 0.20;          /* half of the 0.40s scene cross-fade */
const SCALE_OUT = 0.90;  /* outgoing card content scales to 90% */
const INK = [23,18,17], PUR = [124,40,228];
let MCTX = null;
const built = {A:-1, B:-1};

function wordW(w){ if(!MCTX){ const c=document.createElement("canvas"); MCTX=c.getContext("2d"); MCTX.font=FONT; } return MCTX.measureText(w).width; }

function buildLayer(name, i){
  const g = document.getElementById("g"+name), inn = document.getElementById("in"+name);
  const b = BEATS[i];
  g.querySelector(".l1").innerHTML = b.hl[0];
  g.querySelector(".l2").innerHTML = b.hl[1];
  inn.innerHTML = b.html;
  if(b.kind === "voice"){
    const w = inn.querySelector(".wave");
    const PAT = [0.26,0.58,0.42,0.74,0.50,0.88,0.66,0.44,0.80,0.54,0.96,0.70,0.46,0.84,0.60,0.72,0.38,0.22];
    PAT.forEach((p)=>{ const bar=document.createElement("i"); bar.style.height=(200*p).toFixed(1)+"px"; bar.style.transform="none"; w.appendChild(bar); });
  }
  if(b.kind === "record"){
    const m = inn.querySelector(".meter");
    for(let k=0;k<22;k++){ const bar=document.createElement("i"); m.appendChild(bar); }
  }
  built[name] = i;
}

let LINES = [];
function buildCaption(){
  const pill = document.getElementById("pill");
  pill.innerHTML = ""; LINES = [];
  CHUNKS_ALL.forEach((c)=>{
    const wrap = document.createElement("div");
    wrap.style.cssText = `position:absolute;top:0;bottom:0;inset-inline-end:${PAD}px;display:flex;align-items:center;justify-content:flex-end;gap:${GAP}px;opacity:0;font-family:Kufi;font-weight:700;font-size:45px;line-height:1;color:#171211;white-space:nowrap;`;
    const spans = c.w.map((w)=>{ const sp=document.createElement("span"); sp.style.display="inline-block"; sp.textContent=w.replace(/[\u060c.,\u061f!\u2026:]/g,""); wrap.appendChild(sp); return sp; });
    pill.appendChild(wrap);
    const w0 = wrap.scrollWidth || wrap.getBoundingClientRect().width;
    const scale = Math.min(1, (MAXPILL - 2*PAD) / Math.max(w0, 1));
    wrap.style.fontSize = (45*scale).toFixed(1) + "px";
    wrap.style.gap = (GAP*scale).toFixed(1) + "px";
    const w1 = Math.ceil(wrap.scrollWidth);
    wrap.style.width = w1 + "px";
    LINES.push({wrap, spans, w:w1, first:c.first, last:c.first+c.w.length-1, start:WORDS[c.first].s});
  });
}

function applyCaption(t){
  const pill = document.getElementById("pill");
  let cur = -1;
  for(let k=0;k<WORDS.length;k++) if(t >= WORDS[k].s) cur = k;
  if(cur < 0){ pill.style.width = "0px"; return; }
  let idx = -1;
  for(let k=0;k<LINES.length;k++) if(LINES[k].first <= cur) idx = k;
  if(idx < 0){ pill.style.width = "0px"; return; }
  const ln = LINES[idx], pv = idx > 0 ? LINES[idx-1] : null;
  const q = Math.min(1, Math.max(0, (t - ln.start)/0.16));
  const pw = pv ? pv.w : 0;
  const w = pw + (ln.w - pw) * (1 - Math.pow(1-q, 3));
  pill.style.width = (w + 2*PAD).toFixed(1) + "px";
  LINES.forEach((l,k)=>{
    let op = 0;
    if(k === idx) op = Math.min(1, Math.max(0, (t - ln.start)/0.12));
    else if(k === idx-1) op = Math.max(0, 1 - (t - ln.start)/0.12);
    l.wrap.style.opacity = op.toFixed(3);
  });
  ln.spans.forEach((sp,k)=>{
    const gi = ln.first + k, st = WORDS[gi].s;
    const p = Math.min(1, Math.max(0, (t - st)/0.15));
    let c;
    if(t < st) c = "rgb(201,190,180)";
    else if(gi === cur) c = `rgb(${Math.round(INK[0]+(PUR[0]-INK[0])*p)},${Math.round(INK[1]+(PUR[1]-INK[1])*p)},${Math.round(INK[2]+(PUR[2]-INK[2])*p)})`;
    else c = "rgb(23,18,17)";
    sp.style.color = c;
  });
}

function applyWave(t, root){
  const bars = root.querySelectorAll(".meter i");
  const lo = 0.34, hi = 0.66, n = bars.length;
  for(let i=0;i<n;i++){
    const tt = t - (i/n)*0.55;
    const idx = Math.max(0, Math.min(ENV.length-1, Math.round(tt/0.02)));
    const v = ENV[idx] || 0;
    bars[i].style.transform = `scaleY(${(lo+hi*v).toFixed(3)})`;
  }
}

function easeOut(x){ return 1 - Math.pow(1 - x, 3); }
function seg(t, s, d){ return Math.min(1, Math.max(0, (t - s) / d)); }
function pop(el, p){ el.style.opacity = p.toFixed(3); el.style.transform = `translateY(${((1-p)*16).toFixed(1)}px)`; }

function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i], c = b.cue || {};
  const q = (sel) => iRoot.querySelector(sel) || gRoot.querySelector(sel);
  const qa = (sel) => Array.from(gRoot.querySelectorAll(sel)).concat(Array.from(iRoot.querySelectorAll(sel)));
  if(b.kind === "space"){
    const url = q(".sp .url");
    if(url && c.url != null){
      const full = url.dataset.full || (url.dataset.full = url.textContent);
      url.textContent = full.slice(0, Math.round(full.length * easeOut(seg(t, c.url, 0.5))));
    }
    [["chip1", ".sp .free b:nth-child(1)"], ["chip2", ".sp .free b:nth-child(2)"]].forEach(([k, sel]) => {
      const el = q(sel); if(!el || c[k] == null) return;
      pop(el, easeOut(seg(t, c[k], 0.28)));
    });
  }
  if(b.kind === "record"){
    const up = q(".cmp .up");
    if(up && c.up != null){
      const p = easeOut(seg(t, c.up, 0.3));
      up.style.opacity = p; up.style.height = (78*p).toFixed(1) + "px"; up.style.overflow = "hidden";
    }
  }
  if(b.kind === "transcript"){
    qa(".tb .tx .ln").forEach((ln, k) => {
      if(c.lines == null) return;
      const st = (k === 0) ? b.t0 + 0.06 : c.lines + (k-1)*0.11;
      pop(ln, easeOut(seg(t, st, 0.26)));
    });
    const cp = q(".tb .cp"); if(cp && c.copy != null) pop(cp, easeOut(seg(t, c.copy, 0.26)));
  }
  if(b.kind === "rows"){
    const cl = q("#r_clean");
    if(cl && c.clean != null){
      const p = easeOut(seg(t, c.clean, 0.34));
      cl.style.opacity = p; cl.style.flexGrow = p.toFixed(3); cl.style.overflow = "hidden";
      cl.style.transform = `translateY(${((1-p)*10).toFixed(1)}px)`;
    }
  }
  if(b.kind === "stamps"){
    qa(".ts .r").forEach((r, k) => {
      if(c.rows == null) return;
      const st = (k === 0) ? Math.min(c.rows, b.t0 + 0.05) : c.rows + k*0.1;
      pop(r, easeOut(seg(t, st, 0.26)));
    });
    qa(".ts .lg b").forEach((b2, k) => {
      if(c.langs == null) return;
      pop(b2, easeOut(seg(t, c.langs + k*0.09, 0.24)));
    });
  }
  if(b.kind === "checks"){
    const keys = ["t1", "t2", "t3"];
    qa(".ck .c b").forEach((tk, k) => {
      const st = c[keys[k]]; if(st == null) return;
      const p = easeOut(seg(t, st, 0.22));
      tk.style.opacity = p.toFixed(3); tk.style.transform = `scale(${(0.6 + 0.4*p).toFixed(3)})`;
    });
  }
}

function setTime(t){
  let i = 0;
  for(let k=0;k<BEATS.length;k++) if(t >= BEATS[k].t0) i = k;
  const t0 = BEATS[i].t0;
  const W = 0.18;
  let prev = i, ph = 0;
  if(i > 0 && t < t0 + W){ prev = i - 1; ph = Math.max(0, Math.min(1, (t - (t0 - W)) / (2*W))); }
  const Li = (i % 2 === 0) ? "A" : "B";
  const Lp = (prev % 2 === 0) ? "A" : "B";
  if(built[Li] !== i) buildLayer(Li, i);
  if(prev !== i && built[Lp] !== prev) buildLayer(Lp, prev);
  const outO = Math.max(0, 1 - ph/0.5);
  const inO  = (prev === i) ? 1 : Math.max(0, (ph - 0.45)/0.55);
  const gi = document.getElementById("g"+Li), ii = document.getElementById("in"+Li);
  gi.style.opacity = inO.toFixed(4); ii.style.opacity = inO.toFixed(4); ii.style.transform = "scale(1)";
  if(prev !== i){
    const gp = document.getElementById("g"+Lp), ip = document.getElementById("in"+Lp);
    const s = 1 - 0.10*Math.min(1, ph*2);
    gp.style.opacity = outO.toFixed(4); ip.style.opacity = outO.toFixed(4);
    ip.style.transform = `scale(${s.toFixed(4)})`;
    applyAnim(gp, ip, t, prev);
  } else {
    const go = document.getElementById("g"+((Li==="A")?"B":"A")), io = document.getElementById("in"+((Li==="A")?"B":"A"));
    if(go){ go.style.opacity = 0; io.style.opacity = 0; }
  }
  applyCaption(t);
  applyAnim(gi, ii, t, i);
  applyWave(t, ii);
}
window.setTime = setTime;

window.__boot = async () => {
  await document.fonts.ready;
  await document.fonts.load('700 45px Kufi');
  await document.fonts.load('900 85px Cairo');
  await document.fonts.load('700 30px Mono');
  if(window.__ENV) ENV.push(...window.__ENV);
  buildCaption();
  buildLayer("A", 0);
  setTime(0);
  window.__ready = true;
};
