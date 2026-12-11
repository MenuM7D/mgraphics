// choice-tiles: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    const A = q(".b3 .tile.a"), B = q(".b3 .tile.b");
    if(A && c.rec != null){ const p = easeOut(seg(t, c.rec, 0.32)); A.style.opacity = p.toFixed(3); A.style.transform = `translateY(${((1-p)*44).toFixed(1)}px)`; }
    if(B && c.up != null){ const p = easeOut(seg(t, c.up, 0.32)); B.style.opacity = p.toFixed(3); B.style.transform = `translateY(${((1-p)*44).toFixed(1)}px)`; }
    const RECPAT = [0.92, 0.58, 0.78, 0.46];
    if(A && c.talk != null){
      const on = easeOut(seg(t, c.talk, 0.20));
      const lv = meterScale(t);
      const mini = A.querySelector(".mini");
      if(mini){
        mini.style.opacity = on.toFixed(3);
        const bars = mini.querySelectorAll("i");
        for(let k=0;k<bars.length;k++){
          const wob = 0.75 + 0.25*Math.sin(t*6.5 + k*1.9);
          bars[k].style.transform = `scaleY(${(on*(0.12 + 0.88*lv*RECPAT[k]*wob)).toFixed(3)})`;
        }
      }
      const dot = A.querySelector(".ic");
      if(dot) dot.style.transform = `scale(${(1 + 0.09*on*(lv-0.14)/0.86).toFixed(3)})`;
    }
    const tm = q(".b3 .tile.a .tmr");
    if(tm && c.wait != null){
      const on = easeOut(seg(t, c.wait - 0.45, 0.22));
      tm.style.opacity = on.toFixed(3);
      const p = seg(t, c.wait, 2.2);
      tm.textContent = "0:0" + Math.min(3, Math.floor(p*3.4));
      if(A) A.style.boxShadow = `0 0 0 ${(8*on).toFixed(1)}px rgba(124,40,228,0.20), 0 26px 64px rgba(120,78,48,0.13)`;
    }
  }
