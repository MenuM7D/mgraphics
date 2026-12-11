// clean-sheet: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    qa(".b5 .raw .fil").forEach((el,k)=>{
      if(c.clean == null) return;
      const p = easeOut(seg(t, c.clean + k*0.10, 0.34));
      el.style.opacity = (1-p).toFixed(3);
      el.style.maxWidth = ((1-p)*el.scrollWidth).toFixed(0) + "px";
    });
    const cp2 = q(".b5 .cp2");
    if(cp2 && c.clean != null){ const p = easeOut(seg(t, c.clean + 0.55, 0.30)); cp2.style.opacity = p.toFixed(3); cp2.style.transform = `translateY(${((1-p)*14).toFixed(1)}px)`; }
  }
