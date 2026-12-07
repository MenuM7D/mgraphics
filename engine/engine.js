// Generic motion-graphics engine. Everything video-specific comes from PROJECT (config.json) and CFG (timeline.json).
// Entry point for the renderer: window.draw(T) draws the frame at time T (seconds). Pure function of T: no randomness.
const FPS=CFG.fps,S=CFG.starts,D=CFG.durs,LEAD=CFG.lead,TOTAL=CFG.total;
const SC=PROJECT.scenes, TH=PROJECT.theme||{};
if(!TH.chrome) document.getElementById("root").classList.add("nochrome");
if(TH.bgcss) document.getElementById("root").style.background=TH.bgcss;
if(TH.nogrid) document.querySelector(".grid").style.display="none";
if(TH.noglow) document.querySelectorAll(".glow1,.glow2").forEach(e=>e.style.display="none");
function rays(t){const R=TH.rays;if(!R)return;const el=$("rays");const a=(t*(R.speed||5))%360,cx=R.x||50,cy=R.y||40;
 el.style.background=`repeating-conic-gradient(from ${a}deg at ${cx}% ${cy}%, ${R.color||"rgba(255,200,40,.28)"} 0deg ${R.w||7}deg, transparent ${R.w||7}deg ${R.gap||26}deg)`;
 el.style.webkitMaskImage=`radial-gradient(circle at ${cx}% ${cy}%, #000 0%, rgba(0,0,0,.55) 45%, transparent 78%)`;el.style.opacity=.75+.25*Math.sin(t*2.2)}
const $=id=>document.getElementById(id);
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const ease=x=>1-Math.pow(1-clamp(x),3);
const back=x=>{x=clamp(x);const c=1.70158;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const eo=u=>1-Math.pow(1-clamp(u),3);
function esc(s){return s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')}
function inr(a,l,h){return a>=l&&a<h}
// ---- theme -> CSS variables
(function(){const m={bg:'--bg',fg:'--fg',accent:'--accent',panel:'--panel',bar:'--bar',line:'--line',status:'--status',glow1:'--glow1',glow2:'--glow2',grid:'--gridc',sym:'--symc',tabdim:'--tabdim',capFont:'--cap-font',capTop:'--cap-top'};
 for(const k in m)if(TH[k])document.documentElement.style.setProperty(m[k],TH[k]);})();
// ---- elements (scene.elements). Common keys: id, show:[a0,a1] (narration-local window, default always), rect:[x,y,w,h]
function typeLines(lines,spec,t,hlLine){
  let h='';
  if(t<spec[0][0]) return '<span class="ln">1</span>'+(Math.floor(t*2.5)%2==0?'<span class="cur"></span>':'');
  for(let i=0;i<lines.length;i++){
    const [a,b]=spec[i]; if(t<a) {break}
    const frac=clamp((t-a)/Math.max(0.01,b-a));
    const total=lines[i].reduce((n,x)=>n+x[0].length,0);
    let rem=Math.round(total*frac),s='';
    for(const [tx,cl] of lines[i]){ if(rem<=0)break; const part=tx.slice(0,rem);rem-=tx.length;s+=cl?`<span class="${cl}">${esc(part)}</span>`:esc(part)}
    h+=`<span class="ln">${i+1}</span>${s}`+(i<lines.length-1&&t>=spec[i+1][0]?'\n':'');
    if(frac<1||(i==lines.length-1)||t<spec[i+1][0]){ if(Math.floor(t*2.5)%2==0||frac<1) h+='<span class="cur"></span>'; break}
  }
  return h;
}
const dots=(s=18)=>['#ff5f57','#febc2e','#28c840'].map(c=>`<i class="dot" style="background:${c};width:${s}px;height:${s}px"></i>`).join('');
function stateAt(states,at){let cur=null;for(const s of states)if(at>=s.from)cur=s;return cur}
function rectAt(el,at){let r=el.rect;for(const s of (el.rects||[]))if(at>=s.from)r=s.rect;return r}
function popScale(el,at){if(!el.pop)return 1;return 0.9+0.1*clamp(back((at-(el.pop.at||0))/(el.pop.dur||0.5)),0,1.05)}
function renderEl(el,at,T,si){
  if(el.show&&!(at>=el.show[0]&&at<el.show[1]))return '';
  const r=rectAt(el,at)||[0,0,0,0];
  const st=(l,t,w,h)=>`left:${l}px;top:${t}px;width:${w}px;${h?`height:${h}px;`:''}`;
  if(el.type==='editor'){
    const lines=el.lines,spec=el.timing;const nL=lines.length;const eh=r[3]||(60+40+nL*46+10);
    let hlI=-1;for(const h of (el.hl||[]))if(at>=h[0]&&at<h[1])hlI=h[2];
    const tabs=(el.tabs||[{name:el.tab||'file'}]).map(x=>`<span class="tab mono ${x.name==el.tab?'on':''}" style="${x.name==el.tab?'border-bottom:3px solid '+(x.color||'var(--accent)'):''}">${x.name}</span>`).join('');
    const body=typeLines(lines,spec,at,hlI);
    return `<div class="win" style="${st(r[0],r[1],r[2],eh)}"><div class="bar">${dots()}${tabs}</div><div class="code mono">${hlI>=0?`<div class="hl" style="top:${20+hlI*46}px"></div>`:''}${body}</div></div>`;
  }
  if(el.type==='window'){ // browser-like window whose inner html changes by state
    const s=stateAt(el.states||[{from:0,html:''}],at);let tr=`scale(${popScale(el,at)})`;
    if(el.shake&&at>el.shake[0]&&at<el.shake[1])tr=`translateX(${Math.sin(at*60)*10*(1-(at-el.shake[0])/(el.shake[1]-el.shake[0]))}px)`;
    return `<div class="win" style="${st(r[0],r[1],r[2],r[3])}background:${el.bg||'#fff'};transform:${tr}"><div class="bar" style="height:54px">${dots(16)}<span class="mono" style="margin-left:18px;font-size:22px;color:#9fb0d0">${el.title||''}</span></div><div class="abs" style="left:0;top:54px;right:0;bottom:0;overflow:hidden">${s?s.html:''}</div></div>`;
  }
  if(el.type==='html'){ // free html with states and optional pop-in
    const s=stateAt(el.states||[{from:0,html:el.html||''}],at);if(!s)return '';
    let tr='';if(el.anim==='pop'){const k=back((at-(el.at||0))/0.45);const f=el.popfrom||0;tr=f?`transform:scale(${f+(1-f)*k});`:`transform:scale(${k});`}
    if(el.anim==='slam'){const u=Math.min(1,Math.max(0,(at-(el.at||0))/0.28)),e=u*u;const k=2.4-1.4*e,dy=-420*(1-e);const sh=(at>(el.at||0)+0.28&&at<(el.at||0)+0.6)?Math.sin(at*90)*9*(1-(at-(el.at||0)-0.28)/0.32):0;tr=`transform:translate(${sh}px,${dy}px) scale(${k});opacity:${Math.min(1,u*3)};`}
    return `<div class="abs"${el.ok?` data-overlap-ok="${esc(el.ok)}"`:""} style="${st(r[0],r[1],r[2],r[3])}${el.style?el.style+";":""}${tr}">${s.html}</div>`;
  }
  if(el.type==='cards'){ // stacked list cards that pop in at item.at
    let h='';(el.items||[]).forEach((c,i)=>{if(at<c.at)return;const s=back((at-c.at)/0.5);
      h+=`<div class="sw" style="top:${i*(el.pitch||150)}px;border-color:${c.color};box-shadow:0 0 30px ${c.color}55;transform:scale(${s})"><span style="color:${c.color};font-family:'DejaVu Sans Mono'">${c.label}</span><span>${c.note||''}</span></div>`});
    return `<div class="abs" style="${st(r[0],r[1],r[2],r[3])}">${h}</div>`;
  }
  if(el.type==='confetti')return at>=el.at?conf(el.at,at):'';
  if(el.type==='shock'){const u=(at-el.at)/0.7;if(u<0||u>1)return '';const c=el.color||'#f2b705';
    // the burst is sized to the frame: its ring never reaches past x 0 or 1080 (owner rule, Dec 1), and its box is clipped to the frame
    const R=Math.min(600,Math.max(60,el.x),Math.max(60,1080-el.x));
    const L=el.x-R*u,T=el.y-R*u,S=2*R*u;
    const ct=Math.max(0,-T),cl=Math.max(0,-L),cr=Math.max(0,L+S-1080),cb=Math.max(0,T+S-1920);
    return `<div class="abs" style="left:${L}px;top:${T}px;width:${S}px;height:${S}px;border-radius:50%;border:${Math.max(2,18*(1-u))}px solid ${c};opacity:${1-u};box-shadow:0 0 60px ${c};clip-path:inset(${ct}px ${cr}px ${cb}px ${cl}px)"></div>`}
  if(el.type==='sweep'){const u=(at-el.at)/0.9;if(u<0||u>1)return '';return `<div class="abs" style="left:${-300+u*1700}px;top:0;width:220px;height:1920px;background:linear-gradient(90deg,transparent,rgba(255,255,255,.28),transparent);transform:skewX(-18deg)"></div>`}
  if(el.type==='arrow')return `<svg class="abs" width="1080" height="1920" style="left:0;top:0"><path d="${el.path}" stroke="${el.color||'#ffa657'}" stroke-width="6" fill="none" stroke-dasharray="18 12" stroke-dashoffset="${-at*60}"/></svg>`;
  if(el.type==='move'){ // text-move primitives: engine/moves.js (entrance for a title or a key word; gate MOVE-ENTRANCE)
    return (typeof window.textMoveHTML==='function')?window.textMoveHTML(el,at):'';
  }
  if(el.type==='taps'){let h='';for(const x of el.times)if(at>x&&at<x+0.5)h+=`<div class="abs" style="left:${el.x}px;top:${el.y}px;width:80px;height:80px;border-radius:50%;border:5px solid ${el.color||'var(--accent)'};opacity:${1-(at-x)/0.5};transform:scale(${1+(at-x)*2})"></div>`;return h}
  return '';
}
function syms(t){
  const arr=TH.symbols||['{ }','</>','( )','=>',';','#','//','[ ]','&&','0 1'];let h='';
  for(let i=0;i<14;i++){const sp=18+(i*7)%22;const x=(i*173)%1000;const y=((i*311)+1920-(t*sp)%1920+1920)%1920;h+=`<div class="sym" style="left:${x}px;top:${y}px;font-size:${34+(i%4)*10}px">${arr[i%arr.length]}</div>`}
  $('syms').innerHTML=h;
}
// ---- concept backdrop layers (theme.bglayers): topic-specific art behind everything. Pure function of T.
// layer = {html, t0, t1, fi, fo, dur, op, vx, vy, label}. html may use CSS vars: --u (0..1 progress from t0 over dur) and --T (global seconds), e.g.
// stroke-dasharray:1000;stroke-dashoffset:calc(1000*(1 - var(--u))) with pathLength="1000" draws a line; calc(var(--T)*-60px) animates dashes.
const BL=(TH.bglayers||[]);
(function(){const host=document.getElementById('bdl');if(!host)return;BL.forEach(L=>{const d=document.createElement('div');d.className='abs';d.style.cssText='inset:0;opacity:0;'+(L.css||'');d.innerHTML=L.html;host.appendChild(d)})})();
function bglayers(T){const host=document.getElementById('bdl');if(!host)return;let fgo=null;BL.forEach((L,i)=>{const d=host.children[i];if(!d)return;const t0=L.t0||0,t1=L.t1===undefined||L.t1===null?1e9:L.t1,fi=L.fi===undefined?.6:L.fi,fo=L.fo===undefined?.6:L.fo;
  let o=(T<t0||T>t1)?0:Math.min(clamp((T-t0)/Math.max(fi,.001)),clamp((t1-T)/Math.max(fo,.001)));d.style.opacity=o*(L.op===undefined?1:L.op);if(L.fg&&o>.5)fgo=L.fg;if(o<=0)return;
  d.style.setProperty('--u',clamp((T-t0)/(L.dur||1)));d.style.setProperty('--T',T);d.style.transform=`translate(${T*(L.vx||0)}px,${T*(L.vy||0)}px)`});document.documentElement.style.setProperty('--fg',fgo||TH.fg||'#e6edf3')}
function draw(T){
  let si=0;for(let i=0;i<S.length;i++)if(T>=S[i])si=i;
  const sc=SC[si],t=T-S[si],at=t-LEAD[si];
  document.documentElement.style.setProperty('--cap-top', (sc.capTop||TH.capTop||'900px'));
  if(!TH.nosyms)syms(T);rays(T);bglayers(T);
  const FD=(TH.fade===undefined?0:TH.fade),fade=FD?ease(t/FD):1, slide=(1-fade)*40;
  $('sc').style.opacity=fade;
  $('sc').style.transformOrigin='540px 900px';$('sc').style.transform=`translate(0px,${slide}px)`;
  const caps=sc.caption||[];let capIdx=-1;for(let k=0;k<caps.length;k++)if(at>=caps[k][0])capIdx=k;
  {const cp=$('cap');cp.style.zIndex=TH.caption_above?'9':'';
   // caption style library (captions/registry.json): a style module draws the caption from CFG.caps word timings, a pure function of `at`.
   const sty=(TH.caption_style&&window.CAPSTYLE&&window.CAPSTYLE.id===TH.caption_style&&CFG.caps&&CFG.caps[si])?window.CAPSTYLE:null;
   if(sty){const cls='cap cs-'+sty.id;if(cp.className!==cls)cp.className=cls;sty.draw(cp,CFG.caps[si],at,TH.caption_palette||{})}
   else{if(cp.className!=='cap')cp.className='cap';cp.innerHTML=capIdx>=0?caps[capIdx][1]:''}}
  const chips=sc.chips||(sc.chip?[Object.assign({from:sc.chip.at===undefined?0.6:sc.chip.at},sc.chip)]:[]);
  const ch=stateAt(chips,at),c=$('chip');
  if(ch&&at>ch.from){c.style.display='block';c.style.top=(ch.top===undefined?'':ch.top+'px');c.style.color=ch.color;c.style.borderColor=ch.color;c.style.boxShadow=`0 0 30px ${ch.color}66`;c.textContent=ch.text;c.style.transform=`translateX(-50%) scale(${back((at-ch.from)/0.4)})`}else c.style.display='none';
  let html='';for(const el of (sc.elements||[]))if(!el.front&&el.type!=='confetti'&&el.type!=='arrow'&&el.type!=='taps')html+=renderEl(el,at,T,si);
  $('els').innerHTML=html;
  let fxh='';for(const el of (sc.elements||[]))if(el.front||el.type==='confetti'||el.type==='arrow'||el.type==='taps'||el.type==='shock'||el.type==='sweep'){if(el.show&&!(at>=el.show[0]&&at<el.show[1]))continue;fxh+=renderEl(el,at,T,si)}
  $('fx').innerHTML=fxh;
  $('pg').style.width=(T/TOTAL*100)+'%';
  const stt=TH.status_text||{};$('st1').textContent=sc.status?('● '+sc.status):(stt.left||'');$('st2').textContent=stt.right||'';
  return '';
}
window.draw=draw;
