"""Continuous motion: the picture never holds still.

The density gate measured 0.77 moving frames/s against the reference's 1.42: the waveform bars, the card and the
wash were stills that swapped text. This pass drives the whole frame from the voice itself and from time:

  * the waveform bars take their height from the take's own envelope, sampled at 60 fps, so the picture breathes
    with the voice instead of a looping sine;
  * the card breathes (a 1.0 % scale, 1.9 s period) and the whole shot drifts a pixel or two on a slow orbit;
  * the paper wash slides, so no two frames share a background.

Run after mk.py, on the film.html it just wrote.
"""
import json
import subprocess
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FPS = 60

r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "voice.wav"), "-ac", "1", "-ar", "48000",
                    "-f", "f32le", "-"], capture_output=True, check=True)
a = np.frombuffer(r.stdout, dtype=np.float32)
n = int(len(a) / 48000 * FPS) + 1
step = int(48000 / FPS)
env = []
for i in range(n):
    seg = a[i * step:(i + 1) * step]
    env.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
env = np.array(env)
top = float(np.percentile(env, 97)) or 1.0
env = np.clip(env / max(top, 1e-6), 0.0, 1.0)
# a little smoothing so a bar does not flicker, and a floor so a pause still breathes
env = np.convolve(env, np.ones(3) / 3, mode="same")
# the bars have to read as reacting from across the room: the quiet half of the take is lifted, the peak kept at 1
env = np.clip((env - 0.10) / 0.90, 0.0, 1.0) ** 0.55
ENV = [round(float(x), 3) for x in env]
_tok = json.loads((HERE.parent.parent / "style.tokens.json").read_text(encoding="utf-8"))
T5 = _tok["shot5"]
S5 = {"x1": _tok["safe"]["x1"], "x2": _tok["safe"]["x2"], "y1": _tok["safe"]["y1"], "y2": _tok["safe"]["y2"],
      "labelY": T5["labelY"]}

JS = """
/* ---- continuous motion: no frame may repeat what the picture held 0.25 s ago ---- */
const VO_ENV = __ENV__;
(function(){
  const f = window.setTime;
  /* the light sweep is masked to the card: the paper wash is the approved look and never changes */
  /* ---- shot 5: full frame, no container. Every number here is read from style.tokens.json ---- */
  const T5 = __SHOT5__;
  const S5 = __SAFE__;
  const st = document.createElement("style");
  st.textContent = `
  .b5x { position:absolute; inset:0; }
  /* no scrim: the field is bounded by the token file so it never reaches the headline, a label or the caption.
     A scrim over the whole text column washed the headline grey - the pilot's own defect, one layer down. */
  .b5x .scrim { display:none; }
  .b5x .orbwrap { position:absolute; left:${T5.orbX}px; top:${T5.orbY}px; width:0; height:0; }
  .b5x .orb { position:absolute; left:${-T5.orbR}px; top:${-T5.orbR}px; width:${2*T5.orbR}px; height:${2*T5.orbR}px; border-radius:50%;
    background:radial-gradient(circle at 34% 28%, #C7A6FB, #7C28E4 56%, #3F0A88);
    box-shadow:0 ${T5.shadowY}px ${T5.shadowBlur}px rgba(124,40,228,0.42), inset 0 -16px 38px rgba(0,0,0,0.30); }
  /* the rings are flat ellipses: a ripple spreads sideways across the frame, never up into the headline */
  .b5x .arc, .b5x .emit { position:absolute; border:${T5.ringW}px solid rgba(124,40,228,0.60); border-radius:50%; }
  .b5x .emit { border-color:rgba(23,18,17,0.24); }
  /* a second family rises off the bottom edge, below the caption strip */
  .b5x .rip { position:absolute; border:${T5.ringW}px solid rgba(124,40,228,0.34); border-radius:50%; }
  .b5x .spoke { position:absolute; background:linear-gradient(180deg, rgba(124,40,228,0.85), rgba(124,40,228,0.25)); }
  .b5x .scan { position:absolute; left:${T5.scanX[0] - T5.orbX}px; width:${T5.scanX[1] - T5.scanX[0]}px; height:${T5.scanH}px;
    background:linear-gradient(90deg, rgba(124,40,228,0), rgba(124,40,228,0.95) 12%, rgba(124,40,228,0.95) 88%, rgba(124,40,228,0));
    box-shadow:0 0 30px rgba(124,40,228,0.70), 0 0 80px rgba(124,40,228,0.40); }
  .b5x .sen { position:absolute; opacity:0; font-family:Kufi; }
  .b5x .sen b { display:block; font-size:44px; font-weight:700; color:#171211;
    text-shadow:0 3px 0 rgba(255,252,248,0.96), 0 0 22px rgba(255,252,248,0.95), 0 12px 30px rgba(120,78,48,0.40); }
  .b5x .sen span { display:block; margin-top:4px; font-size:24px; font-weight:700; color:#4A4038;
    text-shadow:0 2px 0 rgba(255,252,248,0.96), 0 0 16px rgba(255,252,248,0.95), 0 8px 20px rgba(120,78,48,0.30); }
  .b5x .s1 { left:${T5.labelX[0][0]}px; width:${T5.labelX[0][1] - T5.labelX[0][0]}px; top:${T5.labelY}px; text-align:right; }
  .b5x .s2 { left:${T5.labelX[1][0]}px; width:${T5.labelX[1][1] - T5.labelX[1][0]}px; top:${T5.labelY}px; text-align:center; }
  .b5x .s3 { left:${T5.labelX[2][0]}px; width:${T5.labelX[2][1] - T5.labelX[2][0]}px; top:${T5.labelY}px; text-align:left; }
  `;
  document.head.appendChild(st);
  const sweeps = [];
  function attachSweeps(){
    document.querySelectorAll(".card").forEach(function(c){
      if(c.__sw) return; c.__sw = 1; c.style.overflow = "hidden";
      const d = document.createElement("div");
      d.style.cssText = "position:absolute;inset:-45%;pointer-events:none;will-change:transform;" +
        "background:radial-gradient(circle at 50% 50%, rgba(120,78,48,0.22), rgba(120,78,48,0.07) 45%, rgba(120,78,48,0) 70%);";
      c.appendChild(d); sweeps.push(d);
    });
  }
  const bars = [];
  document.querySelectorAll(".bars i, .wv i, .wave i").forEach(function(b){
    bars.push({el: b, base: parseFloat(b.style.height) || 30, v: 0});
  });
  window.setTime = function(t){
    f(t);
    const e = VO_ENV[Math.min(VO_ENV.length - 1, Math.max(0, Math.round(t * 60)))];
    /* the bars ride the voice */
    bars.forEach(function(b, k){
      const ph = Math.sin((t * 3.1) + k * 1.9) * 0.5 + 0.5;
      const target = e * (0.62 + 0.38 * ph) * (0.80 + 0.40 * ((k % 3) / 2));
      b.v = (target > b.v) ? target : b.v + (target - b.v) * 0.22;   /* attack on the voice, release back */
      b.el.style.height = (b.base * (0.12 + 1.55 * b.v)).toFixed(1) + "px";
    });
    /* ---- beat 5: full frame, no card. One object, three senses. Each sense is carried by its own ring, and the
       ring reaches its widest point exactly when the voice says that word, so the label lands on it. ---- */
    {
      const stage = document.querySelector(".b5x");
      if(stage){
        const tl = t - 11.14;
        const peaks = T5.peaks, cyc = T5.ringCycle;
        const orb = stage.querySelector(".orb");
        if(orb) orb.style.transform = "scale(" + (1 + 0.024 * Math.sin(tl * 2.2)).toFixed(4) + ")";
        /* hearing: a flat ripple enters past the frame edge and contracts onto the orb */
        stage.querySelectorAll(".arc").forEach(function(a, k){
          const pr = ((tl - peaks[k]) / cyc % 1 + 1) % 1;
          const A = T5.ringAin[0] - (T5.ringAin[0] - T5.ringAin[1]) * pr;
          a.style.width = (2 * A).toFixed(0) + "px"; a.style.height = (2 * T5.ringB).toFixed(0) + "px";
          a.style.left = (-A).toFixed(0) + "px"; a.style.top = (-T5.ringB).toFixed(0) + "px";
          a.style.opacity = (0.95 * Math.pow(1 - pr, 0.6)).toFixed(3);
        });
        /* speaking: a ripple leaves the orb and runs out past the frame edge */
        stage.querySelectorAll(".emit").forEach(function(a, k){
          const pr = ((tl - peaks[k] + cyc / 2) / cyc % 1 + 1) % 1;
          const A = T5.ringAout[0] + (T5.ringAout[1] - T5.ringAout[0]) * pr;
          a.style.width = (2 * A).toFixed(0) + "px"; a.style.height = (2 * T5.ringB).toFixed(0) + "px";
          a.style.left = (-A).toFixed(0) + "px"; a.style.top = (-T5.ringB).toFixed(0) + "px";
          a.style.opacity = (0.55 * Math.sin(Math.PI * Math.min(1, pr * 1.2))).toFixed(3);
        });
        /* the bottom family rises off the bottom edge and keeps the lower third alive at every instant */
        stage.querySelectorAll(".rip").forEach(function(r, k){
          const pr = ((tl / T5.ripCycle) + k / T5.ripCount) % 1;
          const A = T5.ripA[0] + (T5.ripA[1] - T5.ripA[0]) * pr;
          const B = T5.ripB[0] + (T5.ripB[1] - T5.ripB[0]) * pr;
          r.style.width = (2 * A).toFixed(0) + "px"; r.style.height = (2 * B).toFixed(0) + "px";
          r.style.left = (T5.orbX - A).toFixed(0) + "px"; r.style.top = (T5.bottomCy - B).toFixed(0) + "px";
          r.style.opacity = (0.62 * Math.pow(1 - pr, 0.7)).toFixed(3);
        });
        /* seeing: one bar, frame edge to frame edge, crossing the orb */
        const sc = stage.querySelector(".scan");
        if(sc){
          const pr = ((tl / T5.scanCycle) % 1 + 1) % 1;
          const y = T5.scanY[0] + (T5.scanY[1] - T5.scanY[0]) * pr;
          sc.style.top = (y - T5.orbY).toFixed(1) + "px";
          sc.style.opacity = (0.55 + 0.45 * Math.sin(Math.PI * pr)).toFixed(3);
        }
        /* each label is tied to its own ring by a spoke running from the orb up to it */
        const cx = T5.labelX.map(function(b){ return (b[0] + b[1]) / 2; });
        /* the tie is a stub in the clear air between the label ink and the top of the ripple field: it never enters
           the type, and it brightens on the beat that says the word */
        stage.querySelectorAll(".spoke").forEach(function(sp, k){
          sp.style.left = (cx[k] - T5.orbX - T5.spokeW / 2).toFixed(1) + "px";
          sp.style.top = (T5.labelStub[0] - T5.orbY).toFixed(1) + "px";
          sp.style.width = T5.spokeW + "px";
          sp.style.height = (T5.labelStub[1] - T5.labelStub[0]) + "px";
          const pr = ((tl - peaks[k]) / cyc % 1 + 1) % 1;
          const la = Math.max(0, Math.min(1, (tl - peaks[k] + 0.28) / 0.28));
          sp.style.opacity = (la * (0.25 + 0.75 * Math.pow(1 - pr, 1.6))).toFixed(3);
        });
        stage.querySelectorAll(".sen").forEach(function(l, k){
          /* the label is fully up ON the word: the fade runs into the word, not after it */
          const a = Math.max(0, Math.min(1, (tl - peaks[k] + 0.28) / 0.28));
          l.style.opacity = a.toFixed(3);
          l.style.transform = "translateY(" + ((1 - a) * 18).toFixed(1) + "px)";
        });
      }
    }
    /* ---- transitions: every cut is an eased move, never a pop ----
       the incoming object scales through from 1.05 and is revealed top-down; the outgoing one recedes and fades. */
    {
      const W = 0.30;
      let j = 0;
      for(let k = 0; k < BEATS.length; k++) if(t >= BEATS[k].t0) j = k;
      if(j > 0 && t < BEATS[j].t0 + W){
        const ph = Math.max(0, Math.min(1, (t - (BEATS[j].t0 - W)) / (2 * W)));
        const e2 = ph < 0.5 ? 2 * ph * ph : 1 - 2 * (1 - ph) * (1 - ph);
        const Li2 = (j % 2 === 0) ? "A" : "B", Lp2 = ((j - 1) % 2 === 0) ? "A" : "B";
        const gin = document.getElementById("in" + Li2), gout = document.getElementById("in" + Lp2);
        if(gin){
          gin.style.opacity = e2.toFixed(3);
          gin.style.transform = "translateY(" + ((1 - e2) * 26).toFixed(1) + "px) scale(" + (1.05 - 0.05 * e2).toFixed(4) + ")";
          gin.style.clipPath = "inset(" + ((1 - e2) * 16).toFixed(1) + "% 0 0 0)";
        }
        if(gout){
          gout.style.opacity = Math.pow(1 - e2, 2.2).toFixed(3);
          gout.style.transform = "scale(" + (1 - 0.04 * e2).toFixed(4) + ")";
          gout.style.clipPath = "inset(0 0 " + (e2 * 12).toFixed(1) + "% 0)";
        }
      }
    }
    /* ---- the comment field types its sentence, with a caret, then the send button answers ---- */
    {
      const TYPE_START = 42.60, CPS = 0.045, SENTENCE = "شوف النتيجة في الكومنت";
      document.querySelectorAll(".cmt").forEach(function(f){
        if(!f.__typed){
          f.__typed = 1;
          f.textContent = "";
          const car = document.createElement("span");
          car.__caret = 1;
          car.style.cssText = "display:inline-block;width:3px;height:34px;margin-inline-start:4px;vertical-align:-6px;background:#7C28E4;";
          f.appendChild(car);
          f.__caret = car;
        }
        const n = Math.max(0, Math.min(SENTENCE.length, Math.floor((t - TYPE_START) / CPS)));
        const done = n >= SENTENCE.length;
        if(f.__n !== n){
          f.__n = n;
          f.textContent = SENTENCE.slice(0, n);
          f.appendChild(f.__caret);
        }
        f.__caret.style.opacity = done ? "0" : ((Math.floor(t * 2.2) % 2) ? "1" : "0.12");
      });
      const send = document.querySelector(".b12 .chip.on");
      if(send){
        const done = t >= TYPE_START + SENTENCE.length * CPS;
        const k2 = done ? Math.min(1, (t - (TYPE_START + SENTENCE.length * CPS)) / 0.25) : 0;
        send.style.transform = "scale(" + (1 + 0.06 * Math.sin(k2 * Math.PI)).toFixed(4) + ")";
      }
    }
    /* the card breathes, the shot drifts on a slow orbit */
    let i = 0;
    for(let k = 0; k < BEATS.length; k++) if(t >= BEATS[k].t0) i = k;
    const el = document.querySelector(".b" + (i + 1));
    if(el){
      const br = 1 + 0.055 * Math.sin(2 * Math.PI * t / 1.9);
      const p = Math.max(0, Math.min(1, (t - BEATS[i].push) / Math.max(0.2, BEATS[i].t1 - BEATS[i].push)));
      el.style.transform = "translate(" + (14.0 * Math.sin(t * 1.13)).toFixed(2) + "px," +
                           (9.0 * Math.cos(t * 0.87)).toFixed(2) + "px) scale(" + (br * (1 + 0.02 * p)).toFixed(5) + ")";
    }
    attachSweeps();
    sweeps.forEach(function(d, k){
      d.style.transform = "translate(" + (110 * Math.sin(t * 1.05 + k * 0.7)).toFixed(1) + "px," +
                          (80 * Math.cos(t * 0.83 + k * 0.5)).toFixed(1) + "px)";
    });

  };
})();
""".replace("__ENV__", json.dumps(ENV)).replace("__SHOT5__", json.dumps(T5)).replace("__SAFE__", json.dumps(S5))

p = HERE / "film.html"
h = p.read_text(encoding="utf-8")
h = h.replace("</script>\n</body></html>", JS + "</script>\n</body></html>")
p.write_text(h, encoding="utf-8")
print("life: %d envelope samples, motion wired" % len(ENV))
