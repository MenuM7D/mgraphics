// voice-note-bar: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    const vb = q(".b1 .vb");
    if(vb){ const pw = easeOut(seg(t, b.t0 + 0.10, 1.25)); vb.style.width = (300 + 630*pw).toFixed(1) + "px"; }
    const dur = q(".b1 .vb .dur");
    if(dur && c.dur != null) dur.style.opacity = easeOut(seg(t, c.dur, 0.30)).toFixed(3);
    if(c.wave != null){
      // the waveform is revealed by opacity only, so its shape never changes before the press;
      // the bars ride the voice only after the play button is pressed (trigger gate)
      const wv = q(".b1 .vb .wave");
      if(wv) wv.style.opacity = easeOut(seg(t, c.wave, 0.24)).toFixed(3);
      const pl = (c.play != null) ? seg(t, c.play, 0.20) : 1;
      const s2 = 1 - (1 - meterScale(t))*pl;
      qa(".b1 .vb .wave i").forEach((bar)=>{
        bar.style.transform = `scaleY(${s2.toFixed(3)})`;
      });
    }
    const pi2 = q(".b1 .vb .play .pi"), rg = q(".b1 .vb .play .ring");
    if(pi2 && c.play != null) pi2.innerHTML = (t >= c.play) ? ICON_PAUSE : ICON_PLAY;
    if(rg && c.play != null) rg.style.opacity = (0.92*easeOut(seg(t, c.play, 0.30))).toFixed(3);
    const pl2 = q(".b1 .vb .play");
    if(pl2 && c.play != null){
      const p = Math.min(1, Math.max(0,(t - c.play)/0.34));
      pl2.style.transform = `scale(${(1 + 0.18*Math.sin(Math.PI*Math.min(1,p*1.25))).toFixed(3)})`;
    }
  }
