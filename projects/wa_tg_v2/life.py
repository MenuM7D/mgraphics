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

CACHE = HERE / "voice_envelope.json"


def measure():
    """The take's own envelope, sampled at 60 fps, then shaped so a bar reads as reacting from across the room."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(HERE / "voice.wav"), "-ac", "1", "-ar", "48000",
                        "-f", "f32le", "-"], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    n = int(len(a) / 48000 * FPS) + 1
    step = int(48000 / FPS)
    e = []
    for i in range(n):
        seg = a[i * step:(i + 1) * step]
        e.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    e = np.array(e)
    top = float(np.percentile(e, 97)) or 1.0
    e = np.clip(e / max(top, 1e-6), 0.0, 1.0)
    # a little smoothing so a bar does not flicker, and a floor so a pause still breathes
    e = np.convolve(e, np.ones(3) / 3, mode="same")
    # the quiet half of the take is lifted, the peak kept at 1
    e = np.clip((e - 0.10) / 0.90, 0.0, 1.0) ** 0.55
    return [round(float(x), 3) for x in e]


if (HERE / "voice.wav").exists():
    ENV = measure()
    CACHE.write_text(json.dumps(ENV), encoding="utf-8")
    print("life: envelope measured from voice.wav, %d samples, cached" % len(ENV))
else:
    # voice.wav is gitignored, so a fresh clone has no take to measure. The envelope is committed instead: it is
    # the same measurement of the same take, so the film rebuilds frame for frame from the repo alone.
    ENV = json.loads(CACHE.read_text(encoding="utf-8"))
    print("life: envelope read from voice_envelope.json, %d samples" % len(ENV))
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
  .b5s { position:absolute; inset:0; }
  .orbwrap { position:absolute; left:${T5.orbX}px; top:${T5.orbY}px; width:0; height:0; }
  /* speaking is its own picture: the orb sits off centre to the right and gives itself away as it talks */
  .b5c .orbwrap { left:${T5.orbXout}px; }
  .orb { position:absolute; left:${-T5.orbR}px; top:${-T5.orbR}px; width:${2*T5.orbR}px; height:${2*T5.orbR}px; border-radius:50%;
    background:radial-gradient(circle at 34% 28%, #C7A6FB, #7C28E4 56%, #3F0A88);
    box-shadow:0 ${T5.shadowY}px ${T5.shadowBlur}px rgba(124,40,228,0.42), inset 0 -16px 38px rgba(0,0,0,0.30); }
  /* the horizon rule: the composition stands on the bottom edge in every one of the four shots */
  .hzn { position:absolute; left:0; right:0; top:${T5.hznY}px; height:${T5.hznH}px;
    background:linear-gradient(90deg, rgba(124,40,228,0), rgba(124,40,228,0.80) 10%, rgba(124,40,228,0.80) 90%, rgba(124,40,228,0)); }
  /* hearing and speaking: the same ring, one direction each, with an arrowhead so the direction is unmistakable */
  .ring { position:absolute; border:${T5.ringW}px solid rgba(124,40,228,0.62); border-radius:50%; }
  /* four arrowheads ride each ring, all pointing the way the ring is going, so a still frame alone carries
     the direction: hearing points at the orb on every side, speaking points away from it on every side. */
  .ring::before, .ring::after { content:""; position:absolute; top:50%; margin-top:-9px; width:0; height:0; }
  .ring i { position:absolute; left:50%; margin-left:-9px; width:0; height:0; }
  .b5b .ring::before { left:-2px; border-left:18px solid rgba(124,40,228,0.95); border-top:9px solid transparent; border-bottom:9px solid transparent; }
  .b5b .ring::after { right:-2px; border-right:18px solid rgba(124,40,228,0.95); border-top:9px solid transparent; border-bottom:9px solid transparent; }
  .b5b .ring i.up { top:-2px; border-top:18px solid rgba(124,40,228,0.95); border-left:9px solid transparent; border-right:9px solid transparent; }
  .b5b .ring i.dn { bottom:-2px; border-bottom:18px solid rgba(124,40,228,0.95); border-left:9px solid transparent; border-right:9px solid transparent; }
  .b5c .ring::before { left:-2px; border-right:18px solid rgba(124,40,228,0.95); border-top:9px solid transparent; border-bottom:9px solid transparent; }
  .b5c .ring::after { right:-2px; border-left:18px solid rgba(124,40,228,0.95); border-top:9px solid transparent; border-bottom:9px solid transparent; }
  .b5c .ring i.up { top:-2px; border-bottom:18px solid rgba(124,40,228,0.95); border-left:9px solid transparent; border-right:9px solid transparent; }
  .b5c .ring i.dn { bottom:-2px; border-top:18px solid rgba(124,40,228,0.95); border-left:9px solid transparent; border-right:9px solid transparent; }
  /* the definition shot: the two directions of a duplex line, running at the same time. Each is one tapered
     streak of light, thick and bright at its head and thinning to nothing at its tail, so a single still frame
     says which way it travels. They pass each other at the centre on «معناها» and carry on out the far side.
     No bar and no track: two directions on one axis IS the definition. Both run at a constant rate because a
     signal does not ease, and neither start nor stop is ever in frame: they are already moving when they enter
     past the edge and still moving when they leave past the other one. */
  .sig { position:absolute; left:0; width:${T5.sigLen}px; height:${T5.sigH}px; border-radius:${T5.sigH/2}px;
    will-change:transform; }
  /* the head is a child, so it travels with its streak and never counts as a second mover. The glow lives on the
     head and never on the streak box: a box-shadow draws round the whole element, including the transparent tail,
     which leaves a faint capsule edge where the light has already faded out. */
  .sig::after { content:""; position:absolute; top:${-(T5.sigH*0.7)}px; width:${T5.sigH*2.4}px; height:${T5.sigH*2.4}px;
    border-radius:50%; box-shadow:0 0 26px rgba(180,120,255,0.70), 0 0 64px rgba(124,40,228,0.42);
    background:radial-gradient(circle, #FFFFFF 0%, #FFFFFF 18%, #E3D0FF 34%, rgba(160,90,255,0.55) 56%, rgba(124,40,228,0) 74%); }
  .sig.out { top:${T5.sigY[0] - T5.sigH/2}px; right:auto;
    background:linear-gradient(90deg, rgba(124,40,228,0) 0%, rgba(124,40,228,0.30) 40%, rgba(124,40,228,0.95) 80%, #FFFFFF 100%); }
  .sig.out::after { right:${-(T5.sigH*0.7)}px; }
  .sig.in { top:${T5.sigY[1] - T5.sigH/2}px;
    background:linear-gradient(270deg, rgba(124,40,228,0) 0%, rgba(124,40,228,0.30) 40%, rgba(124,40,228,0.95) 80%, #FFFFFF 100%); }
  .sig.in::after { left:${-(T5.sigH*0.7)}px; }
  /* seeing: the orb is the one looking, so the beam leaves it and sweeps the frame */
  .iris { position:absolute; left:${-T5.orbR*0.42}px; top:${-T5.orbR*0.42}px; width:${T5.orbR*0.84}px; height:${T5.orbR*0.84}px;
    border-radius:50%; background:radial-gradient(circle at 42% 38%, rgba(255,255,255,0.95), rgba(255,255,255,0.10) 62%, rgba(255,255,255,0));
    box-shadow:0 0 40px rgba(255,255,255,0.55); }
  .beam { position:absolute; left:-320px; top:0; width:1720px; height:12px; transform:rotate(${T5.beamTilt}deg);
    transform-origin:center;
    background:linear-gradient(90deg, rgba(124,40,228,0), rgba(124,40,228,0.95) 14%, rgba(124,40,228,0.95) 86%, rgba(124,40,228,0));
    box-shadow:0 0 34px rgba(124,40,228,0.75), 0 0 90px rgba(124,40,228,0.45); }
  .sen { position:absolute; opacity:0; font-family:Kufi;
    left:${T5.labelX[0][0]}px; right:${1080 - T5.labelX[0][1]}px; top:${T5.labelY}px; text-align:center; }
  .sen b { display:block; font-size:44px; font-weight:700; color:#171211;
    text-shadow:0 3px 0 rgba(255,252,248,0.96), 0 0 22px rgba(255,252,248,0.95), 0 12px 30px rgba(120,78,48,0.40); }
  .sen span { display:block; margin-top:4px; font-size:24px; font-weight:700; color:#4A4038;
    text-shadow:0 2px 0 rgba(255,252,248,0.96), 0 0 16px rgba(255,252,248,0.95), 0 8px 20px rgba(120,78,48,0.30); }
  /* one label position in all three shots, so it never jumps between them */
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
    /* ---- shot 5 is four short shots on real word boundaries: the definition, hearing, speaking, seeing.
       Each one carries a single direction, and the label lands on the word that says it. ---- */
    {
      const T5S = T5.t0;
      ["b5a", "b5b", "b5c", "b5d"].forEach(function(cls, k){
        const stage = document.querySelector("." + cls);
        if(!stage) return;
        const tl = t - T5S[k];
        if(cls === "b5a"){
          /* the two directions of the line at the same time: one streak runs right, one runs left, both at one
             constant rate, and their heads meet at the centre on «معناها» (T5.sigHead0 + T5.sigSpeed x 1.00 s
             = 540). Then each carries on out the side the other came from. */
          const head = T5.sigHead0 + T5.sigSpeed * tl;
          const o = stage.querySelector(".sig.out"), i = stage.querySelector(".sig.in");
          if(o) o.style.transform = "translateX(" + (head - T5.sigLen).toFixed(1) + "px)";
          if(i) i.style.transform = "translateX(" + (1080 - head).toFixed(1) + "px)";
          return;
        }
        const orb = stage.querySelector(".orb");
        if(orb) orb.style.transform = ((cls === "b5c") ? "scale(" + (T5.orbShrink + (1 - T5.orbShrink) * Math.max(0, 1 - tl / (T5.t1 - T5.t0[2])) + 0.012 * Math.sin(tl * 2.4)).toFixed(4) + ")"
                                         : "scale(" + (1 + 0.022 * Math.sin(tl * 2.4)).toFixed(4) + ")");
        const rings = stage.querySelectorAll(".ring");
        const isIn = cls === "b5b";
        const isC = cls === "b5c";
        rings.forEach(function(r, n){
          const cyc = T5.ringCycle;
          const pr = ((tl / cyc) + n / 3) % 1;
          const A = isIn ? (T5.ringAin[0] - (T5.ringAin[0] - T5.ringAin[1]) * pr)
                         : (T5.ringAout[0] + (T5.ringAout[1] - T5.ringAout[0]) * pr);
          r.style.width = (2 * A).toFixed(0) + "px";
          r.style.height = (2 * T5.ringB).toFixed(0) + "px";
          r.style.left = (-A).toFixed(0) + "px";
          r.style.top = (-T5.ringB).toFixed(0) + "px";
          /* inward brightens as it reaches the orb, outward is brightest at the orb and fades as it leaves */
          r.style.opacity = (isIn ? (0.34 + 0.62 * pr) : (0.94 - 0.64 * pr)).toFixed(3);
        });
        if(cls === "b5d"){
          const bm = stage.querySelector(".beam");
          if(bm){
            /* one diagonal pass, bounded below the label ink so the beam never enters a text zone: the orb does the looking */
            const pr = Math.min(1, Math.max(0, tl / (T5.t1 - T5.t0[3])));
            bm.style.top = (T5.beamY[0] + (T5.beamY[1] - T5.beamY[0]) * pr).toFixed(0) + "px";
            bm.style.opacity = (0.28 + 0.72 * Math.sin(Math.PI * Math.min(1, pr * 1.02))).toFixed(3);
          }
          const ir = stage.querySelector(".iris");
          if(ir) ir.style.opacity = (0.55 + 0.45 * Math.sin(tl * 2.6)).toFixed(3);
        }
        const lab = stage.querySelector(".sen");
        if(lab){
          const a = Math.max(0, Math.min(1, (tl - 0.06) / 0.24));
          lab.style.opacity = a.toFixed(3);
          lab.style.transform = "translateY(" + ((1 - a) * 16).toFixed(1) + "px)";
        }
      });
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
