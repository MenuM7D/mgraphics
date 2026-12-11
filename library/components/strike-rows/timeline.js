// strike-rows: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    qa(".b7 .it").forEach((el,k)=>{
      const st = [c.t1, c.t2, c.t3][k]; if(st == null) return;
      const p = easeOut(seg(t, st, 0.30));
      el.style.opacity = p.toFixed(3);
      el.style.transform = `translateY(${((1-p)*24).toFixed(1)}px)`;
      const ln = el.querySelector(".strike2");
      if(ln){ const q2 = easeOut(seg(t, st + 0.10, 0.28)); ln.style.width = (100*q2).toFixed(1) + "%"; ln.style.opacity = (0.9*q2).toFixed(2); }
    });
  }
