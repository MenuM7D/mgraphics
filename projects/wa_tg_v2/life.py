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
  /* ---- shot 5 is the film's own sound made visible, because the sentence is about the sound ----
     A lane is one channel drawn from the take's measured envelope: the voice on the top lane, the reply on the
     one below it. The shape is the actual audio of the sentence, so it cannot be dropped into another film and it
     needs no explanation. A thin bright playhead runs the lane in real time; the lane is only lit where it has
     played, so "still running" is visible without a progress bar. */
  .wf { position:absolute; inset:0; width:1080px; height:1920px; }
  .wf path { fill:rgba(124,40,228,0.92); }
  .wf.ghost path { fill:rgba(124,40,228,0.42); }
  .ph { position:absolute; left:0; width:4px; border-radius:2px; opacity:0;
    background:linear-gradient(180deg, rgba(255,255,255,0) 0%, #FFFFFF 18%, #FFFFFF 82%, rgba(255,255,255,0) 100%);
    box-shadow:0 0 18px rgba(180,120,255,0.85), 0 0 44px rgba(124,40,228,0.55); will-change:transform; }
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
        /* every lane is driven by its own window: the playhead's position IS the audio position, in real time */
        stage.querySelectorAll(".ph").forEach(function(ph){
          const s = parseFloat(ph.dataset.s), e = parseFloat(ph.dataset.e);
          if(t < s){ ph.style.opacity = 0; ph.style.transform = "translateX(0px)"; return; }
          const p = Math.min(1, (t - s) / Math.max(0.01, e - s));
          ph.style.opacity = 1;
          ph.style.transform = "translateX(" + (p * 1080).toFixed(1) + "px)";
        });
        /* a lane that is still being spoken is only lit behind its playhead */
        stage.querySelectorAll("[data-rev]").forEach(function(el){
          const s = parseFloat(el.dataset.s), e = parseFloat(el.dataset.e);
          const p = Math.max(0, Math.min(1, (t - s) / Math.max(0.01, e - s)));
          el.style.clipPath = "inset(0 " + ((1 - p) * 100).toFixed(2) + "% 0 0)";
        });
        /* 5b: the voice lane arrives from beyond the right edge and then runs */
        if(cls === "b5b"){
          const a = Math.max(0, Math.min(1, (tl - 0.04) / 0.30));
          const e2 = 1 - Math.pow(1 - a, 3);
          stage.querySelectorAll(".wf").forEach(function(w){
            w.style.transform = "translateX(" + ((1 - e2) * 1080).toFixed(1) + "px)";
            w.style.opacity = (0.10 + 0.90 * e2).toFixed(3);
          });
        }
        /* 5d: the picture arrives as an image, the way a frame arrives in a video call */
        if(cls === "b5d"){
          const im = stage.querySelector(".vid");
          if(im){
            const a = Math.max(0, Math.min(1, (tl - 0.04) / 0.34));
            const e2 = 1 - Math.pow(1 - a, 3);
            im.style.transform = "translateX(" + ((1 - e2) * 220).toFixed(1) + "px) scale(" + (1.10 - 0.10 * e2 + 0.04 * Math.min(1, tl / (T5.t1 - T5.t0[3]))).toFixed(4) + ")";
            im.style.opacity = e2.toFixed(3);
          }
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
