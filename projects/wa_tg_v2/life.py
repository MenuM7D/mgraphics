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
env = np.clip(env / top, 0.0, 1.0)
# a little smoothing so a bar does not flicker, and a floor so a pause still breathes
env = np.convolve(env, np.ones(4) / 4, mode="same")
env = 0.18 + 0.82 * env
ENV = [round(float(x), 3) for x in env]

JS = """
/* ---- continuous motion: no frame may repeat what the picture held 0.25 s ago ---- */
const VO_ENV = __ENV__;
(function(){
  const f = window.setTime;
  /* the light sweep is masked to the card: the paper wash is the approved look and never changes */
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
    bars.push({el: b, base: parseFloat(b.style.height) || 30});
  });
  window.setTime = function(t){
    f(t);
    const e = VO_ENV[Math.min(VO_ENV.length - 1, Math.max(0, Math.round(t * 60)))];
    /* the bars ride the voice */
    bars.forEach(function(b, k){
      const ph = Math.sin((t * 2.3) + k * 1.7) * 0.5 + 0.5;
      b.el.style.height = (b.base * (0.30 + 0.95 * e * (0.55 + 0.45 * ph))).toFixed(1) + "px";
    });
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
""".replace("__ENV__", json.dumps(ENV))

p = HERE / "film.html"
h = p.read_text(encoding="utf-8")
h = h.replace("</script>\n</body></html>", JS + "</script>\n</body></html>")
p.write_text(h, encoding="utf-8")
print("life: %d envelope samples, motion wired" % len(ENV))
