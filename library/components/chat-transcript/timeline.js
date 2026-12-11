// chat-transcript: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    qa(".b4 .tx .ln").forEach((el,k)=>{
      if(c.lines == null) return;
      const st = (k === 0) ? b.t0 + 0.06 : c.lines + (k-1)*0.13;
      const p = easeOut(seg(t, st, 0.28));
      el.style.opacity = p.toFixed(3);
      el.style.transform = `translateY(${((1-p)*18).toFixed(1)}px)`;
    });
    const cp = q(".b4 .cp");
    if(cp && c.copy != null){ const p = easeOut(seg(t, c.copy, 0.28)); cp.style.opacity = p.toFixed(3); cp.style.transform = `translateY(${((1-p)*14).toFixed(1)}px)`; }
    const bub = q(".b4 .bub");
    if(bub && c.send != null){
      const p = easeOut(seg(t, c.send, 0.42));
      bub.style.opacity = p.toFixed(3);
      bub.style.width = (840*p).toFixed(1) + "px";
      qa(".b4 .tx .ln").forEach(el=>{ el.style.color = (p > 0.5) ? "#FFFFFF" : "#171211"; });
    }
  }
