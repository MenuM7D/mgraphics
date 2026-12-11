// word-timestamps: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    qa(".b6 .w").forEach((el,k)=>{
      const st = c.w0 == null ? null : c.w0 + k*0.16;
      if(st == null) return;
      const p = easeOut(seg(t, st, 0.30));
      el.style.opacity = p.toFixed(3);
      el.style.transform = `translateY(${((1-p)*26).toFixed(1)}px)`;
      const tt = el.querySelector(".t");
      if(tt){ const full = parseFloat(tt.dataset.full || "0"); tt.textContent = (full*easeOut(seg(t, st + 0.12, 0.7))).toFixed(2); }
    });
    qa(".b6 .lg2").forEach((el,k)=>{
      if(c.langs == null) return;
      const p = easeOut(seg(t, c.langs + k*0.10, 0.26));
      el.style.opacity = p.toFixed(3);
      el.style.transform = `translateY(${((1-p)*16).toFixed(1)}px)`;
    });
  }
