// convert-card: the applyAnim branch from projects/reel_ref_clone/film12.html. b.t0 is the beat clock, b.cue the word times.
{
    const cv = q(".b2 .cv"), bg = q(".b2 .cv .bg"), inp = q(".b2 .cv .in"), arw = q(".b2 .cv .arw");
    const gA = (c.arw != null) ? easeOut(seg(t, c.arw - 0.26, 0.34)) : 0;
    const gO = (c.out != null) ? easeOut(seg(t, c.out - 0.22, 0.42)) : 0;
    const cardH = 192 + 60*gA + 128*gO;
    if(cv) cv.style.height = cardH.toFixed(1) + "px";
    if(c.out != null){ const ou = q(".b2 .cv .out"); if(ou) ou.style.height = (102*gO).toFixed(1) + "px"; }
    if(inp && c.in != null){
      const pa = easeOut(seg(t, c.in, 0.14));
      inp.style.opacity = pa.toFixed(3);
      if(bg){
        const pg = easeOut(seg(t, c.in + 0.01, 0.50));
        const cw = inp.offsetWidth || 300, ch = inp.offsetHeight || 112;
        const cx = inp.offsetLeft + cw/2, cy = inp.offsetTop + ch/2;
        const w0 = cw + 34, h0 = ch + 36;
        const w = w0 + (560 - w0)*pg, h = h0 + (cardH - h0)*pg;
        const ex = 280, ey = cardH/2;
        const mx = cx + (ex - cx)*pg, my = cy + (ey - cy)*pg;
        bg.style.opacity = pa.toFixed(3);
        bg.style.width = w.toFixed(1) + "px";
        bg.style.height = h.toFixed(1) + "px";
        bg.style.left = (mx - w/2).toFixed(1) + "px";
        bg.style.top = (my - h/2).toFixed(1) + "px";
        bg.style.borderRadius = (42 + 12*pg).toFixed(1) + "px";
      }
    }
    if(arw && c.arw != null){ const p = easeOut(seg(t, c.arw, 0.34)); arw.style.opacity = p.toFixed(3); arw.style.transform = `translateY(${((1-p)*-14).toFixed(1)}px) scale(${(0.7+0.3*p).toFixed(3)})`; }
    qa(".b2 .cv .out .ln").forEach((el,k)=>{
      if(c.out == null) return;
      const p = easeOut(seg(t, c.out + k*0.14, 0.28));
      el.style.opacity = (0.92*p).toFixed(3);
      el.style.transform = `scaleX(${(0.35+0.65*p).toFixed(3)})`;
    });
  }
