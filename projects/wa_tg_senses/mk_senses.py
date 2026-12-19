#!/usr/bin/env python3
"""The senses test: four sentences from the take, each with the object it is actually about.

    python3 mk_senses.py            # writes film.html
    python3 mk_senses.py --strip    # writes film.html with the S4 filmstrip from assets/strip/

The film is 11.14-16.72 of the take (5.58 s), standalone. Picture only: the mix is muxed later.
"""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = json.load(open(HERE.parent / "wa_tg_v2" / "voice_envelope.json", encoding="utf-8"))
FPS = 60
W, H = 1080, 1920

# absolute times in the take, and the film's own zero
T0 = 11.14
def rel(t): return round(t - T0, 3)

SHOTS = [
    dict(cls="s1", a=0.00, b=2.22, cap="ومعمارية full-duplex معناها", cw=[0.00, 0.74, 1.48]),
    dict(cls="s2", a=2.22, b=3.08, cap="إنه بيسمع", cw=[2.22, 2.50]),
    dict(cls="s3", a=3.08, b=3.94, cap="ويتكلم", cw=[3.08]),
    dict(cls="s4", a=3.94, b=5.58, cap="ويشوف الفيديو", cw=[3.94, 4.70]),
]


def env_at(t):
    """The envelope at a fractional time: linear between the two nearest 60 fps samples, so the shape is the audio."""
    f = t * FPS
    i = int(f)
    if i >= len(ENV) - 1:
        return ENV[-1]
    if i < 0:
        return ENV[0]
    frac = f - i
    return ENV[i] * (1 - frac) + ENV[i + 1] * frac


def lane(t_abs0, t_abs1, base, h, gamma=0.85):
    """One channel as the take's own envelope, at the rate the envelope actually has: one bar per 1/60 s."""
    n = max(2, int(round((t_abs1 - t_abs0) * FPS)))
    vals = [env_at(t_abs0 + (i / float(n - 1)) * (t_abs1 - t_abs0)) for i in range(n)]
    srt = sorted(vals)
    ref = srt[int(0.97 * (len(srt) - 1))] or 1.0
    pitch = W / float(n)
    bw = max(3.0, pitch * 0.62)
    out = []
    for i, v in enumerate(vals):
        a = min(1.0, v / ref) ** gamma
        hh = max(6.0, a * h)
        x = i * pitch + (pitch - bw) / 2.0
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'
                   % (x, base - hh, bw, 2 * hh, min(bw / 2.0, 3.0)))
    return "".join(out)


def svg(d, cls=""):
    return '<svg class="wf %s" viewBox="0 0 1080 1920" preserveAspectRatio="none"><g>%s</g></svg>' % (cls, d)


def ph(base, h, s, e):
    return ('<i class="ph" data-s="%.3f" data-e="%.3f" style="top:%dpx;height:%dpx"></i>'
            % (s, e, base - h - 24, 2 * h + 48))


def strip_html():
    d = HERE / "assets" / "strip"
    if not d.exists():
        return ""
    imgs = []
    for i in range(1, 4):
        p = d / ("f%d.png" % i)
        if not p.exists():
            return ""
        import base64
        imgs.append('<img class="stripf" src="data:image/png;base64,%s">' % base64.b64encode(p.read_bytes()).decode())
    return '<div class="strip">' + "".join(imgs) + "</div>" + ph(920, 260, 3.94, 5.58)


def build(strip=False):
    s1 = (svg(lane(11.14, 13.36, 720, 140), "a") + svg(lane(12.04, 13.36, 1010, 140), "b")
          + ph(720, 140, 0.00, 2.22) + ph(1010, 140, 0.90, 2.22))
    s2 = svg(lane(13.36, 14.22, 880, 210), "slide") + ph(880, 210, 2.48, 3.08)
    s3 = (svg(lane(13.36, 15.08, 700, 70), "ghost") + svg(lane(14.22, 15.08, 990, 175), "b")
          + ph(700, 70, 3.08, 3.94) + ph(990, 175, 3.10, 3.94))
    s4 = (strip_html() if strip else "") + ph(920, 260, 3.94, 5.58)

    body = []
    for sh, inner in zip(SHOTS, (s1, s2, s3, s4)):
        body.append('<section class="%s" data-a="%.2f" data-b="%.2f"><div class="stage">%s</div>'
                    '<div class="cap">%s</div></section>' % (sh["cls"], sh["a"], sh["b"], inner, sh["cap"]))

    caps = json.dumps([[sh["a"]] + sh["cw"] for sh in SHOTS], ensure_ascii=False)
    html = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>senses test</title>
<style>
@font-face { font-family:"Cairo"; src:url("assets/fonts/Cairo-Black.ttf") format("truetype"); font-weight:900; font-display:block; }
@font-face { font-family:"Kufi"; src:url("assets/fonts/NotoKufiArabic-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
html,body { margin:0; padding:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4;
  font-family:Cairo; }
body::before { content:""; position:fixed; inset:0;
  background:radial-gradient(120% 80% at 78% 8%, rgba(255,196,140,0.42), rgba(255,222,196,0.12) 45%, rgba(254,250,244,0) 70%),
             radial-gradient(90% 60% at 12% 96%, rgba(255,214,170,0.35), rgba(254,250,244,0) 62%); }
section { position:absolute; inset:0; opacity:0; }
section.on { opacity:1; }
.stage { position:absolute; inset:0; }
.wf { position:absolute; inset:0; width:1080px; height:1920px; }
.wf rect { fill:rgba(124,40,228,0.92); }
.wf.ghost rect { fill:rgba(124,40,228,0.40); }
.ph { position:absolute; left:0; width:6px; border-radius:3px; opacity:0; z-index:5;
  background:linear-gradient(180deg, rgba(255,255,255,0) 0%, #FFFFFF 16%, #FFFFFF 84%, rgba(255,255,255,0) 100%);
  box-shadow:0 0 22px rgba(180,120,255,0.95), 0 0 60px rgba(124,40,228,0.70); will-change:transform; }
.cap { position:absolute; left:65px; right:65px; top:1258px; text-align:center;
  font-family:Kufi; font-weight:700; font-size:62px; color:#171211; line-height:1.5;
  text-shadow:0 3px 0 rgba(255,252,248,0.96), 0 0 24px rgba(255,252,248,0.95), 0 14px 34px rgba(120,78,48,0.34); }
.strip { position:absolute; left:-30px; right:-30px; top:660px; height:520px; display:flex; gap:18px; justify-content:center; }
.stripf { width:330px; height:520px; border-radius:8px; object-fit:cover; box-shadow:0 12px 34px rgba(120,78,48,0.28); }
</style></head><body>
""" + "\n".join(body) + """
<script>
const CAPS = %s;
const secs = Array.from(document.querySelectorAll("section"));
function seg(t, a, b){ return Math.max(0, Math.min(1, (t - a) / (b - a))); }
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
    s.querySelectorAll("[data-rev]").forEach(function(el){
      const ps = parseFloat(el.dataset.s), pe = parseFloat(el.dataset.e);
      el.style.clipPath = "inset(0 " + ((1 - seg(t, ps, pe)) * 100).toFixed(2) + "%% 0 0)";
    });
    if(k === 0){
      const b2 = s.querySelector(".wf.b");
      if(b2) b2.style.clipPath = "inset(0 " + ((1 - seg(t, 0.90, 2.22)) * 100).toFixed(2) + "%% 0 0)";
    }
    if(k === 1){
      const w = s.querySelector(".wf.slide");
      if(w){ const e = 1 - Math.pow(1 - seg(t, 2.26, 2.56), 3);
        w.style.transform = "translateX(" + ((1 - e) * 1080).toFixed(1) + "px)"; w.style.opacity = (0.1 + 0.9 * e).toFixed(3); }
    }
    if(k === 2){
      const b2 = s.querySelector(".wf.b");
      if(b2) b2.style.clipPath = "inset(0 " + ((1 - seg(t, 3.10, 3.94)) * 100).toFixed(2) + "%% 0 0)";
    }
    if(k === 3){
      const st = s.querySelector(".strip");
      if(st) st.style.transform = "translateX(" + (-30 + 60 * seg(t, 3.94, 5.58)).toFixed(1) + "px)";
    }
    /* the caption line arrives with its first word and holds */
    const c = s.querySelector(".cap"), ca = CAPS[k][0];
    const p = seg(t, ca, ca + 0.22);
    c.style.opacity = p.toFixed(3);
    c.style.transform = "translateY(" + ((1 - p) * 14).toFixed(1) + "px)";
  });
};
window.setTime(0);
</script></body></html>""" % caps
    out = HERE / "film.html"
    out.write_text(html, encoding="utf-8")
    print("film.html written: %d bytes, strip=%s" % (len(html), strip))


if __name__ == "__main__":
    build("--strip" in sys.argv)
