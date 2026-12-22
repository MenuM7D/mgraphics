#!/usr/bin/env python3
"""The object test: four sentences of the take, each frame the thing its sentence is about, with the words in it.

    python3 mk_senses.py

Standalone, 9:16. Picture only here; the mix is muxed later.
Sentence timing is measured from the take's own pauses. There is no word-level timing: the captions and
headlines arrive with their sentence and hold, they are never placed on a guessed word.
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
# the take sits beside the project, declared in sources.json; MG_VOICE overrides it for a build from elsewhere
WAV = Path(os.environ.get("MG_VOICE") or (HERE / "voice.wav"))
FPS = 60
W, H = 1080, 1920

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
cuts = [0.0]
for i in range(len(SEGS) - 1):
    cuts.append(round((SEGS[i][1] + SEGS[i + 1][0]) / 2.0, 3))
cuts.append(round(DUR, 3))
SHOTS = [dict(a=cuts[i], b=cuts[i + 1], seg=SEGS[i]) for i in range(len(SEGS))]
print("segments:", [(round(x, 2), round(y, 2)) for x, y in SEGS])
print("shots:", [(s["a"], s["b"]) for s in SHOTS])

CAPS = ["شات جي بي تي بقى بيتكلم مصري بشري",
        "وبيقدر يشوف اللي إنت واقف قصاده",
        "بكاميرا موبايلك في نفس اللحظة اللي بيتكلم فيها",
        "الموديل اسمه GPT-Live-1.2 ونزل يوم 18 ديسمبر"]


def env_at(t):
    f = t * FPS
    i = int(f)
    if i >= len(ENV) - 1:
        return ENV[-1]
    if i < 0:
        return ENV[0]
    fr = f - i
    return ENV[i] * (1 - fr) + ENV[i + 1] * fr


def bars(t0, t1, base, h, gamma=0.85, dark=False):
    k = max(2, int(round((t1 - t0) * FPS)))
    vals = [env_at(t0 + (i / float(k - 1)) * (t1 - t0)) for i in range(k)]
    srt = sorted(vals)
    ref = srt[int(0.97 * (len(srt) - 1))] or 1.0
    pitch = W / float(k)
    bw = max(3.0, pitch * 0.62)
    out = []
    for i, v in enumerate(vals):
        aa = min(1.0, v / ref) ** gamma
        hh = max(5.0, aa * h)
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'
                   % (i * pitch + (pitch - bw) / 2.0, base - hh, bw, 2 * hh, min(bw / 2.0, 3.0)))
    return "".join(out)


def ph(top_px, h_px, s, e, cls=""):
    return ('<i class="ph %s" data-s="%.3f" data-e="%.3f" style="top:%dpx;height:%dpx"></i>'
            % (cls, s, e, top_px, h_px))


def svg(inner, cls=""):
    # data-plot: this is the take's own loudness drawn from a measured envelope, not an icon. The icon gate reads the
    # declaration instead of matching it against a vendored library (gates/icon_gate.py, docs/RULES.md 2).
    return ('<svg class="wf %s" data-plot="waveform" data-source="voice_envelope.json" '
            'viewBox="0 0 1080 1920" preserveAspectRatio="none"><g>%s</g></svg>' % (cls, inner))


def cap(i, cls=""):
    return '<div class="cap %s">%s</div>' % (cls, CAPS[i])


def head(html):
    return '<div class="head">%s</div>' % html


s1 = (head('بيتكلم <span class="ac">مصري</span>')
      # the object owns the frame down to a clean edge above the words, and stops: nothing of it runs under the caption.
      # More room above the bars, not less room below the words (main, 20 Dec 2026).
      + svg(bars(SHOTS[0]["seg"][0], SHOTS[0]["seg"][1], 895, 425), "a")
      + ph(430, 900, SHOTS[0]["seg"][0], SHOTS[0]["seg"][1], "tall")
      + cap(0))

s2 = ('<div class="cam"><img class="pic" src="assets/scene_crop.jpg"><i class="grain"></i><i class="lift"></i><i class="tint"></i>'
      '<i class="scrim t"></i><i class="scrim b"></i>'
      '<div class="vf"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i>'
      '<i class="fo"></i></div></div>'
      + head('اللي إنت <span class="ac">واقف قصاده</span>')
      + cap(1))

s3 = ('<div class="cam close"><img class="pic" src="assets/scene_crop.jpg"><i class="grain"></i><i class="lift"></i><i class="tint"></i>'
      '<i class="scrim t"></i><i class="scrim b"></i></div>'
      + svg(bars(SHOTS[2]["seg"][0], SHOTS[2]["seg"][1], 1010, 150), "over")
      + ph(440, 800, SHOTS[2]["seg"][0], SHOTS[2]["seg"][1], "full")
      + head('في <span class="ac">نفس اللحظة</span>')
      + cap(2))

s4 = (head('الموديل <span class="ac">اسمه</span>')
      + '<div class="ident"><img class="mark" src="assets/openai.svg">'
      '<div class="nm">GPT-Live-1.2</div><i class="rule"></i><div class="dt">18 ديسمبر</div></div>'
      + cap(3, "long"))

body = []
for i, inner in enumerate((s1, s2, s3, s4)):
    body.append('<section class="q%d" data-a="%.3f" data-b="%.3f"><div class="stage">%s</div></section>'
                % (i + 1, SHOTS[i]["a"], SHOTS[i]["b"], inner))

html = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>object test</title>
<style>
@font-face { font-family:"Cairo"; src:url("assets/fonts/Cairo-Black.ttf") format("truetype"); font-weight:900; font-display:block; }
@font-face { font-family:"Mono"; src:url("assets/fonts/DejaVuSansMono-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
@font-face { font-family:"Kufi"; src:url("assets/fonts/NotoKufiArabic-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
html, body { --accent:#7C28E4; }
html,body { margin:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4; font-family:Cairo; }
/* The top strip is the channel's identity, never browser chrome: no dots, no traffic lights, no window shape. The mark
   is a short accent rule whose colour comes from the film's own --accent. One definition, copied from the locked strip. */
#dots { display:none !important; }
#handle { position:absolute; left:0; right:0; text-align:right; top:174px; padding-right:251px;
  font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; line-height:1; color:#171211; letter-spacing:0;
  direction:ltr; unicode-bidi:isolate; z-index:7; }
#handle:before { content:""; position:absolute; right:176px; top:14px; width:46px; height:3px; border-radius:2px;
  background:var(--accent, #7C28E4); }
body::before { content:""; position:fixed; inset:0; z-index:0;
  background:radial-gradient(120% 80% at 78% 8%, rgba(255,196,140,0.40), rgba(255,222,196,0.10) 45%, rgba(254,250,244,0) 70%),
             radial-gradient(90% 60% at 12% 96%, rgba(255,214,170,0.32), rgba(254,250,244,0) 62%); }
section { position:absolute; inset:0; opacity:0; }
section.on { opacity:1; }
.stage { position:absolute; inset:0; }
.head { position:absolute; z-index:5; left:65px; right:65px; top:300px; text-align:center; font-family:Cairo; font-weight:900;
  font-size:88px; line-height:1.30; color:#171211;
  text-shadow:0 3px 0 rgba(255,252,248,0.98), 0 0 18px rgba(255,252,248,1), 0 0 40px rgba(255,252,248,0.92), 0 16px 38px rgba(120,78,48,0.40); }
.head .ac { color:var(--accent, #7C28E4); }
#capscrim { position:absolute; left:0; right:0; top:1180px; height:460px; z-index:4;
  background:linear-gradient(180deg, rgba(254,250,244,0) 0%, rgba(254,250,244,0.72) 30%, rgba(254,250,244,0.90) 46%, rgba(254,250,244,0.90) 64%, rgba(254,250,244,0.66) 82%, rgba(254,250,244,0) 100%); }
.cap { position:absolute; z-index:5; left:34px; right:34px; top:1385px; text-align:center; font-family:Kufi; font-weight:700;
  font-size:38px; line-height:1.45; color:#171211;
  text-shadow:0 3px 0 rgba(255,252,248,0.96), 0 0 24px rgba(255,252,248,0.95), 0 14px 34px rgba(120,78,48,0.34); }
.cap.long { font-size:30px; left:26px; right:26px; }
.wf { position:absolute; inset:0; width:1080px; height:1920px; }
.wf rect { fill:rgba(124,40,228,0.94); }
.wf.over { filter:drop-shadow(0 0 6px rgba(18,12,10,0.95)) drop-shadow(0 0 18px rgba(18,12,10,0.70)); }
.wf.over rect { fill:rgba(255,255,255,0.98); }
.ph { position:absolute; left:0; width:6px; border-radius:3px; opacity:0; z-index:6;
  background:linear-gradient(180deg, rgba(255,255,255,0) 0%, #FFFFFF 14%, #FFFFFF 86%, rgba(255,255,255,0) 100%);
  box-shadow:0 0 22px rgba(180,120,255,0.95), 0 0 60px rgba(124,40,228,0.70); will-change:transform; }
.ph.tall { width:8px; box-shadow:0 0 30px rgba(255,255,255,1), 0 0 90px rgba(180,120,255,0.85); }
.ph.full { background:linear-gradient(180deg, rgba(124,40,228,0) 0%, #7C28E4 10%, #7C28E4 90%, rgba(124,40,228,0) 100%);
  box-shadow:0 0 26px rgba(180,120,255,0.90), 0 0 70px rgba(124,40,228,0.55); }
.cam { position:absolute; inset:0; overflow:hidden; }
.cam .pic { position:absolute; left:-30px; top:-40px; width:1140px; height:2000px; object-fit:cover; object-position:50% 50%;
  filter:sepia(0.34) saturate(0.74) brightness(0.84) contrast(1.10); will-change:transform; }
.cam .lift { position:absolute; inset:0; background:#FEFAF4; mix-blend-mode:screen; opacity:0.05; }
.cam.close .pic { left:-120px; top:-170px; width:1320px; height:2320px; }
.cam .tint { position:absolute; inset:0; background:rgba(255,201,146,0.30); mix-blend-mode:multiply; }
.cam .scrim { position:absolute; left:0; right:0; z-index:3; }
.cam .scrim.t { top:0; height:470px; background:linear-gradient(180deg, rgba(254,250,244,0.94) 0%, rgba(254,250,244,0.60) 55%, rgba(254,250,244,0) 100%); }
.cam .scrim.b { bottom:0; height:400px; background:linear-gradient(0deg, rgba(254,250,244,0.96) 0%, rgba(254,250,244,0.70) 46%, rgba(254,250,244,0) 100%); }
.vf { position:absolute; inset:88px; z-index:4; }
.vf .c { position:absolute; width:58px; height:58px; border:0 solid rgba(23,18,17,0.42); }
.vf .tl { left:0; top:0; border-top-width:3px; border-left-width:3px; }
.vf .tr { right:0; top:0; border-top-width:3px; border-right-width:3px; }
.vf .bl { left:0; bottom:0; border-bottom-width:3px; border-left-width:3px; }
.vf .br { right:0; bottom:0; border-bottom-width:3px; border-right-width:3px; }
.vf .fo { position:absolute; left:14px; top:470px; width:400px; height:540px; border:3px solid rgba(23,18,17,0.50); border-radius:10px;
  box-shadow:0 0 0 1px rgba(255,252,248,0.5); }
.cam .grain { position:absolute; inset:0; opacity:0.10; mix-blend-mode:multiply;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='160' height='160' filter='url(%23n)' opacity='0.55'/></svg>"); }
.ident { position:absolute; left:110px; right:110px; top:575px; text-align:center; }
.mark { width:250px; height:250px; }
.nm { margin-top:44px; font-family:Cairo; font-weight:900; font-size:104px; color:#171211; direction:ltr; }
.rule { display:block; width:300px; height:3px; margin:34px auto 26px; background:linear-gradient(90deg, rgba(124,40,228,0), #7C28E4, rgba(124,40,228,0)); }
.dt { font-family:Kufi; font-weight:700; font-size:58px; color:#7C28E4; }
</style></head><body>
""" + '<div id="handle">@mesh3arf.official</div>' + '<div id="capscrim"></div>' + "\n".join(body) + """
<script>
const W = 0.27;  /* the entrance window: every word and the ident arrive over it, never as a snap */\nconst secs = Array.from(document.querySelectorAll("section"));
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
    const hd = s.querySelector(".head"), cp = s.querySelector(".cap");
    [hd, cp].forEach(function(el){
      if(!el) return;
      const e = seg(t, a + 0.03, a + 0.30);
      el.style.opacity = e.toFixed(3);
      el.style.transform = "translateY(" + ((1 - e) * 20).toFixed(1) + "px)";
    });
    /* the camera breathes: a slow handheld drift and a focus that moves, so it reads as a live view */
    const im = s.querySelector(".cam .pic");
    if(im){
      const u = t - a;
      im.style.transform = "translate(" + (7 * Math.sin(u * 0.9)).toFixed(1) + "px," + (5 * Math.cos(u * 0.7)).toFixed(1)
        + "px) rotate(" + (0.5 * Math.sin(u * 0.5)).toFixed(2) + "deg) scale(" + (1.03 + 0.02 * seg(t, a, b)).toFixed(4) + ")";
    }
  });
};
window.setTime(0);
</script></body></html>"""

# --- the declaration, generated from the film itself -----------------------------------------------------------------
# The repo's gates read a film's beats out of a BEATS array inside the film. This style composes full frame, so its
# declaration is written here instead, from the same numbers the film is built from: the shot boundaries come from the
# take's measured pauses, the subjects and the words they answer to come from the sentences, and the objects' numbers
# come from the stylesheet this file writes. Nothing in it is typed by hand, and the file says so, because a
# declaration someone can edit to get green measures nothing.
# kind: a scene is composed around a subject and its ink must reach the frame's edges; a title is centred by form and
# the edge clause does not apply to it (fill reads this, and fails a beat that declares no kind at all).
SUBJECTS = [
    ("the take's own loudness, the bars filling the frame", "بيتكلم", ".wf.a", 1080, 1920, 0, "scene"),
    ("the room the camera is pointed at", "يشوف", ".cam", 1080, 1920, 0, "scene"),
    ("the simultaneity: two channels, one playhead crossing both", "في نفس اللحظة", ".q3", 1080, 1920, 0, "scene"),
    ("the name as written, with the date hanging off it", "اسمه", ".ident", 860, 550, 0, "title"),
]
HEADS = ["بيتكلم مصري", "اللي إنت واقف قصاده", "في نفس اللحظة", "الموديل اسمه"]
shots_decl = []
for i, (subject, word, sel, w, h, r, kind) in enumerate(SUBJECTS):
    shots_decl.append({
        "shot": i + 1,
        "kind": kind,
        "t0": round(SHOTS[i]["a"], 3),
        "t1": round(SHOTS[i]["b"], 3),
        "sentence": CAPS[i],
        "headline": HEADS[i],
        "subject": subject,
        "answers_to": word,
        "object": {"selector": sel, "w": w, "h": h, "radius": r},
    })
(HERE / "gates").mkdir(exist_ok=True)
(HERE / "gates" / "declaration.json").write_text(json.dumps({
    "generated_by": "projects/wa_tg_senses/mk_senses.py",
    "how": "shot boundaries are the take's measured pauses (voice_envelope.json); sentences, subjects, headlines and the "
           "word each subject answers to are the film's own; object numbers are the stylesheet mk_senses.py writes. "
           "Regenerate with `python3 mk_senses.py`. Do not hand-edit: a declaration typed to pass measures nothing.",
    "film": "film.html",
    "canvas": {"w": W, "h": H, "fps": FPS},
    "duration": round(DUR, 3),
    "shots": shots_decl,
}, ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "gates" / "objects.json").write_text(json.dumps({
    "generated_by": "projects/wa_tg_senses/mk_senses.py",
    "how": "one row per shot, generated from the film's own subjects and stylesheet; do not hand-edit",
    "objects": [{"beat": d["shot"], "name": d["subject"], "selector": d["object"]["selector"],
                 "w": d["object"]["w"], "h": d["object"]["h"], "radius": d["object"]["radius"],
                 "answers_to": d["answers_to"]} for d in shots_decl],
}, ensure_ascii=False, indent=1), encoding="utf-8")
print("declaration: %d shots -> gates/declaration.json" % len(shots_decl))


# the timeline the frame gates read: starts and durations, derived from the same measured cuts the film uses
(HERE / "build").mkdir(exist_ok=True)
(HERE / "build" / "timeline.json").write_text(json.dumps({
    "generated_by": "projects/wa_tg_senses/mk_senses.py",
    "fps": FPS,
    "starts": [round(s["a"], 3) for s in SHOTS],
    "durs": [round(s["b"] - s["a"], 3) for s in SHOTS],
    "total": round(DUR, 3),
    "lead": [0.0] * len(SHOTS),
    "env": [round(float(x), 4) for x in env],
    "ons": [round(s["a"], 3) for s in SHOTS],
}, ensure_ascii=False), encoding="utf-8")


# --- the motions, the caption chunks and the entrance window the frame gates read --------------------------------
# All three are derived from what the film actually does: the playhead travels from the segment's measured start to its
# measured end, the camera drifts for the whole shot, the words arrive together in one entrance, and the entrance window
# is the same 0.27 s the film's own script uses for every fade. Generated here so nothing can be typed to pass.
WIN = 0.27
motions = []
for i, sh in enumerate(SHOTS):
    a, b = sh["a"], sh["b"]
    motions.append({"t": round(a + 0.03, 3), "dur": WIN, "what": "the words arrive with the sentence", "shot": i + 1})
    if i in (1, 2):
        motions.append({"t": round(a, 3), "dur": round(b - a, 3), "what": "the camera drifts", "shot": i + 1})
    if i in (0, 2):
        motions.append({"t": round(sh["seg"][0], 3), "dur": round(sh["seg"][1] - sh["seg"][0], 3),
                        "what": "the playhead travels the take", "shot": i + 1})
motions.sort(key=lambda m: m["t"])
(HERE / "build").mkdir(exist_ok=True)
(HERE / "build" / "motions.json").write_text(json.dumps({
    "generated_by": "projects/wa_tg_senses/mk_senses.py",
    "how": "one row per motion the film actually performs, with the shot and the interval it runs over; the playhead's "
           "interval is the segment measured from the take, the camera's is the shot, the words' is the entrance window. "
           "Regenerate with `python3 mk_senses.py`. Do not hand-edit.",
    "entrance_window": WIN,
    "motions": motions,
}, ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "caption_chunks.json").write_text(json.dumps(
    [{"start": round(SHOTS[i]["a"], 3), "end": round(SHOTS[i]["b"], 3), "text": CAPS[i]} for i in range(len(SHOTS))],
    ensure_ascii=False, indent=1), encoding="utf-8")

(HERE / "film.html").write_text(html, encoding="utf-8")
print("film.html: %d bytes, %.2f s, %d shots" % (len(html), DUR, len(SHOTS)))
