// Generic scene effects for the engine. conf() is the confetti burst (element type 'confetti'): deterministic in T, so a
// frame is a pure function of its time. Character-only effects (head props, emote icons) were removed with the character.
function conf(t0,t){
  let h='';for(let i=0;i<40;i++){const a=(i*47)%360*Math.PI/180,v=300+((i*53)%300),tt=t-t0;if(tt<0||tt>1.6)continue;
    const x=540+Math.cos(a)*v*tt,y=1250+Math.sin(a)*v*tt+500*tt*tt;const cols=['#ff7b72','#ffd400','#39ff88','#00e5ff','#ff2d96','#d2a8ff'];
    h+=`<div class="abs" style="left:${x}px;top:${y}px;width:16px;height:26px;background:${cols[i%6]};transform:rotate(${i*40+tt*500}deg);opacity:${1-tt/1.6}"></div>`}
  return h;
}
