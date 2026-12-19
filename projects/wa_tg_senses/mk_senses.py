#!/usr/bin/env python3
"""The object test: four sentences of the take, each frame the thing its sentence is about.

    python3 mk_senses.py

Standalone, 9:16, picture only (the mix is muxed later). The take is the generated one in /downloads;
its envelope is measured here at 60 fps, and the four shots are cut on the pauses that measurement finds.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
WAV = Path("/downloads/speech-20261219-122729-91077178.wav")
FPS = 60
W, H = 1080, 1920

# ---- measure the take -------------------------------------------------------------------------------
raw = HERE / "build" / "voice.f32"
raw.parent.mkdir(exist_ok=True)
if not raw.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(WAV), "-ac", "1", "-ar", "48000", "-f", "f32le", str(raw)], check=True)
a = np.fromfile(raw, dtype=np.float32)
SR = 48000
n = int(len(a) / SR * FPS) + 1
step = int(SR / FPS)
env = []
for i in range(n):
    seg = a[i * step:(i + 1) * step]
    env.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
env = np.array(env)
top = float(np.percentile(env, 97)) or 1.0
env = np.clip(env / max(top, 1e-6), 0.0, 1.0)
env = np.convolve(env, np.ones(3) / 3, mode="same")
env = np.clip((env - 0.08) / 0.92, 0.0, 1.0) ** 0.62
ENV = [round(float(x), 3) for x in env]
json.dump(ENV, open(HERE / "voice_envelope.json", "w"), separators=(",", ":"))

DUR = len(a) / float(SR)

# the pauses the take actually has, measured, not assumed
def segments():
    db = 20 * np.log10(np.maximum(env, 1e-9))
    thr = db.max() - 26
    voiced = db > thr
    runs, s = [], None
    for i, v in enumerate(voiced):
        if v and s is None:
            s = i
        if not v and s is not None:
            runs.append((s / float(FPS), i / float(FPS)))
            s = None
    if s is not None:
        runs.append((s / float(FPS), len(voiced) / float(FPS)))
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < 0.30:
            merged[-1] = (merged[-1][0], r[1])
        else:
            merged.append((r[0], r[1]))
    return [r for r in merged if r[1] - r[0] >= 0.60]

SEGS = segments()
print("speech segments:", [(round(a0, 2), round(a1, 2)) for a0, a1 in SEGS], "dur", round(DUR, 2))

# cut in the middle of each pause, so every shot owns one segment
cuts = [0.0]
for i in range(len(SEGS) - 1):
    cuts.append(round((SEGS[i][1] + SEGS[i + 1][0]) / 2.0, 3))
cuts.append(round(DUR, 3))
SHOTS = [dict(a=cuts[i], b=cuts[i + 1], seg=SEGS[i]) for i in range(len(SEGS))]
print("shots:", [(s["a"], s["b"]) for s in SHOTS])


def env_at(t):
    f = t * FPS
    i = int(f)
    if i >= len(ENV) - 1:
        return ENV[-1]
    if i < 0:
        return ENV[0]
    fr = f - i
    return ENV[i] * (1 - fr) + ENV[i + 1] * fr


def bars(t0, t1, base, h, gamma=0.85):
    """The take's own loudness, one bar per sixtieth of a second: the sound, not a drawing of sound."""
    k = max(2, int(round((t1 - t0) * FPS)))
    vals = [env_at(t0 + (i / float(k - 1)) * (t1 - t0)) for i in range(k)]
    srt = sorted(vals)
    ref = srt[int(0.97 * (len(srt) - 1))] or 1.0
    pitch = W / float(k)
    bw = max(3.0, pitch * 0.62)
    out = []
    for i, v in enumerate(vals):
        a = min(1.0, v / ref) ** gamma
        hh = max(5.0, a * h)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'
                   % (i * pitch + (pitch - bw) / 2.0, base - hh, bw, 2 * hh, min(bw / 2.0, 3.0)))
    return "".join(out)


def ph(top_px, h_px, s, e, cls=""):
    return ('<i class="ph %s" data-s="%.3f" data-e="%.3f" style="top:%dpx;height:%dpx"></i>'
            % (cls, s, e, top_px, h_px))


def svg(inner, cls=""):
    return '<svg class="wf %s" viewBox="0 0 1080 1920" preserveAspectRatio="none"><g>%s</g></svg>' % (cls, inner)


s1_seg = SHOTS[0]["seg"]; s2_seg = SHOTS[1]["seg"]; s3_seg = SHOTS[2]["seg"]; s4_seg = SHOTS[3]["seg"]

# 1 - the voice: the sentence is about the voice, so the frame is his own audio
s1 = svg(bars(s1_seg[0], s1_seg[1], 930, 330), "a") + ph(930 - 330 - 40, 2 * 330 + 80, s1_seg[0], s1_seg[1])

# 2 - what you are standing in front of: a real image, arriving and pushing in
s2 = '<img class="pic" src="assets/scene.jpg">'

# 3 - the same moment in picture and in sound: one playhead, both channels, nothing else
s3 = ('<div class="half"><img class="pic" src="assets/scene.jpg"></div>'
      + svg(bars(s3_seg[0], s3_seg[1], 1450, 150), "a")
      + ph(430, 1330, s3_seg[0], s3_seg[1], "full"))

# 4 - the name and the date, attached to the thing they belong to: the mark
s4 = ('<img class="mark" src="assets/openai.svg">'
      '<div class="model">GPT-Live-1.2</div>'
      '<div class="date">18 ديسمبر</div>')

body = []
for i, inner in enumerate((s1, s2, s3, s4)):
    body.append('<section class="q%d" data-a="%.3f" data-b="%.3f"><div class="stage">%s</div></section>'
                % (i + 1, SHOTS[i]["a"], SHOTS[i]["b"], inner))

html = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>object test</title>
<style>
@font-face { font-family:"Cairo"; src:url("assets/fonts/Cairo-Black.ttf") format("truetype"); font-weight:900; font-display:block; }
@font-face { font-family:"Kufi"; src:url("assets/fonts/NotoKufiArabic-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
@font-face { font-family:"Mono"; src:url("assets/fonts/DejaVuSansMono-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
html,body { margin:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4; font-family:Cairo; }
body::before { content:""; position:fixed; inset:0;
  background:radial-gradient(120% 80% at 78% 8%, rgba(255,196,140,0.40), rgba(255,222,196,0.10) 45%, rgba(254,250,244,0) 70%),
             radial-gradient(90% 60% at 12% 96%, rgba(255,214,170,0.32), rgba(254,250,244,0) 62%); }
section { position:absolute; inset:0; opacity:0; }
section.on { opacity:1; }
.stage { position:absolute; inset:0; }
.wf { position:absolute; inset:0; width:1080px; height:1920px; }
.wf rect { fill:rgba(124,40,228,0.94); }
.ph { position:absolute; left:0; width:6px; border-radius:3px; opacity:0; z-index:6;
  background:linear-gradient(180deg, rgba(255,255,255,0) 0%, #FFFFFF 14%, #FFFFFF 86%, rgba(255,255,255,0) 100%);
  box-shadow:0 0 22px rgba(180,120,255,0.95), 0 0 60px rgba(124,40,228,0.70); will-change:transform; }
.ph.full { background:linear-gradient(180deg, rgba(255,255,255,0) 0%, #7C28E4 8%, #7C28E4 92%, rgba(255,255,255,0) 100%); }
.pic { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; will-change:transform; }
.half { position:absolute; left:0; right:0; top:0; height:960px; overflow:hidden; }
.half .pic { height:1920px; }
.mark { position:absolute; left:340px; top:560px; width:400px; height:400px; }
.model { position:absolute; left:0; right:0; top:1010px; text-align:center; font-family:Mono; font-size:104px;
  color:#171211; letter-spacing:-2px; direction:ltr; }
.date { position:absolute; left:0; right:0; top:1160px; text-align:center; font-family:Kufi; font-size:64px; color:#7C28E4; }
</style></head><body>
""" + "\n".join(body) + """
<script>
const secs = Array.from(document.querySelectorAll("section"));
function seg(t,a,b){ return Math.max(0, Math.min(1, (t-a)/(b-a))); }
window.setTime = function(t){
  secs.forEach(function(s, k){
    const a = parseFloat(s.dataset.a), b = parseFloat(s.dataset.b);
    s.classList.toggle("on", t >= a - 0.001 && t < b - 0.001);
    s.querySelectorAll(".ph").forEach(function(ph){
      const ps = parseFloat(ph.dataset.s), pe = parseFloat(ph.dataset.e);
      if(t < ps){ ph.style.opacity = 0; ph.style.transform = "translateX(0px)"; return; }
      ph.style.opacity = 1;
      ph.style.transform = "translateX(" + (seg(t, ps, pe) * 1080).toFixed(1) + "px)";
    });
    if(k === 1){
      const im = s.querySelector(".pic");
      if(im){ const e = seg(t, a + 0.02, a + 0.42);
        im.style.transform = "scale(" + (1.10 - 0.10 * (1 - Math.pow(1 - e, 3))).toFixed(4) + ")";
        im.style.opacity = Math.pow(e, 0.7).toFixed(3); }
    }
    if(k === 2){
      const im = s.querySelector(".half .pic");
      if(im) im.style.transform = "translateY(" + (-120 * seg(t, a, b)).toFixed(1) + "px)";
    }
    if(k === 3){
      const m = s.querySelector(".mark"), mo = s.querySelector(".model"), d = s.querySelector(".date");
      const e1 = seg(t, a + 0.02, a + 0.34), e2 = seg(t, a + 0.42, a + 0.66), e3 = seg(t, a + 0.80, a + 1.04);
      if(m){ m.style.opacity = e1.toFixed(3); m.style.transform = "scale(" + (0.86 + 0.14 * e1).toFixed(4) + ")"; }
      if(mo){ mo.style.opacity = e2.toFixed(3); mo.style.transform = "translateY(" + ((1 - e2) * 18).toFixed(1) + "px)"; }
      if(d){ d.style.opacity = e3.toFixed(3); d.style.transform = "translateY(" + ((1 - e3) * 18).toFixed(1) + "px)"; }
    }
  });
};
window.setTime(0);
</script></body></html>"""
(HERE / "film.html").write_text(html, encoding="utf-8")
print("film.html written: %d bytes, %.2f s, %d shots" % (len(html), DUR, len(SHOTS)))
