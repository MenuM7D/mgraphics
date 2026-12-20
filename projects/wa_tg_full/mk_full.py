#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The full film: 23 shots, each on the first word of the clause it serves, every word of the take in the frame.

    python3 mk_full.py && python3 ../..//engine/locked/render.py --html film.html --dur 47.62 --fps 60 --out build/frames

Picture only here; the mix is muxed after. The clock is the alignment (alignment_A.json): a shot starts on the
measured start of its anchor word, and a caption starts on the measured start of its own first word. Nothing in this
file is timed by character count.
"""
import json, subprocess
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
WAV = Path("/downloads/speech-20261220-024800-68e6ff0a.wav")
FPS = 60
W, H = 1080, 1920
TAIL = 0.94

raw = HERE / "build" / "voice.f32"
raw.parent.mkdir(exist_ok=True)
if not raw.exists():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(WAV), "-ac", "1", "-ar", "48000", "-f", "f32le", str(raw)], check=True)
a = np.fromfile(raw, dtype=np.float32)
SR = 48000
DUR = round(len(a) / float(SR) + TAIL, 2)
step = int(SR / FPS)
n = int(len(a) / SR * FPS) + 1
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

SHOTS = json.load(open(HERE / "shots_A.json", encoding="utf-8"))
CAPS = json.load(open(HERE / "caption_chunks.json", encoding="utf-8"))
for i, s in enumerate(SHOTS):
    s["a"] = 0.0 if i == 0 else s["start"]
    s["b"] = s["end"] + (TAIL if i == len(SHOTS) - 1 else 0.0)
# A section runs until the next shot begins, not until its sentence stops: the pause between two clauses belongs to the
# shot that is on screen when the words stop, and that is what carries the pause. A section that ended at its own last
# word left the 15 clause gaps with no picture at all - a blank cream frame in every pause.
for i in range(len(SHOTS) - 1):
    SHOTS[i]["b"] = SHOTS[i + 1]["a"]
SHOTS[-1]["b"] = DUR


def env_at(t):
    f = t * FPS
    i = int(f)
    if i >= len(ENV) - 1:
        return ENV[-1]
    if i < 0:
        return ENV[0]
    fr = f - i
    return ENV[i] * (1 - fr) + ENV[i + 1] * fr


def bars(t0, t1, base, h, grow=True, tbase=None, tspan=None):
    """The take's own loudness, one bar per frame of it. With grow=True every bar is drawn at zero and grows to its
    height as the playhead reaches it (data-t is the bar's own moment), so the waveform moves with the voice instead of
    sitting still behind a travelling line."""
    k = max(2, int(round((t1 - t0) * FPS)))
    vals = [env_at(t0 + (i / float(k - 1)) * (t1 - t0)) for i in range(k)]
    srt = sorted(vals)
    ref = srt[int(0.97 * (len(srt) - 1))] or 1.0
    pitch = W / float(k)
    bw = max(3.0, pitch * 0.62)
    out = []
    for i, v in enumerate(vals):
        aa = min(1.0, v / ref) ** 0.85
        hh = max(5.0, aa * h)
        # tbase lets a shot draw the same wave on its own clock: the closing frame is shot 1's geometry, growing from
        # zero at the closing shot's own start, so the film ends on the identical drawing it opened with
        span = tspan if tspan is not None else (t1 - t0)
        tt = (tbase if tbase is not None else t0) + (i / float(k - 1)) * span
        attrs = (' data-t="%.3f" data-h="%.1f" data-base="%.1f"' % (tt, hh, base)) if grow else ""
        out.append('<rect%s x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f"/>'
                   % (attrs, i * pitch + (pitch - bw) / 2.0, base - hh, bw, 2 * hh, min(bw / 2.0, 3.0)))
    return "".join(out)


def svg(inner, cls=""):
    return ('<svg class="wf %s" data-plot="waveform" data-source="voice_envelope.json" '
            'viewBox="0 0 1080 1920" preserveAspectRatio="none"><g>%s</g></svg>' % (cls, inner))


def ph(top_px, h_px, s, e, cls=""):
    return ('<i class="ph %s" data-s="%.3f" data-e="%.3f" style="top:%dpx;height:%dpx"></i>' % (cls, s, e, top_px, h_px))


def head(html):
    return '<div class="head">%s</div>' % html


def cap_for(t):
    for c in CAPS:
        if c["start"] - 0.001 <= t < c["tout"] - 0.001:
            return c
    return CAPS[-1]


def cap(t, cls=""):
    c = cap_for(t)
    return '<div class="cap %s">%s</div>' % (cls, c["text"])


# --- the objects ------------------------------------------------------------------------------------------------
def o_wave(i):
    s = SHOTS[i]
    return (head(HEADS[i]) + svg(bars(s["a"], s["b"], 895, 425), "a")
            + ph(430, 900, s["a"], s["b"], "tall") + cap(s["a"]))


def o_room(i, close=False, over=False, pan=False):
    s = SHOTS[i]
    cls = "cam pan" if pan else ("cam close" if close else "cam")
    inner = ('<div class="%s"><img class="pic" src="assets/scene_crop.jpg"><i class="grain"></i><i class="lift"></i>'
             '<i class="tint"></i><i class="scrim t"></i><i class="scrim b"></i>' % cls)
    if not close:
        inner += ('<div class="vf"><i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i>'
                  '<i class="fo"></i></div>')
    inner += '</div>'
    if over:
        inner += svg(bars(s["a"], s["b"], 1010, 150), "over") + ph(440, 800, s["a"], s["b"], "full")
    return head(HEADS[i]) + inner + cap(s["a"])


def o_ident(i):
    s = SHOTS[i]
    date = ' class="dt on"' if i >= 5 else ' class="dt"'
    return (head(HEADS[i]) + '<div class="ident"><img class="mark" src="assets/openai.svg">'
            '<div class="nm">GPT-Live-1.2</div><i class="rule"></i><div%s>18 ديسمبر</div></div>' % date + cap(s["a"]))


def o_channels(i):
    s = SHOTS[i]
    rows = [("بيسمع", 0.00), ("بيتكلم", 0.12), ("بيشوف", 0.24)]
    out = ['<div class="chans %s">' % ("closed" if i == 8 else "open")]
    for k, (label, off) in enumerate(rows):
        out.append('<div class="ch"><span class="lb">%s</span><i class="trk"><i class="dot" data-off="%.2f" '
                   'data-s="%.3f" data-e="%.3f"></i></i></div>' % (label, off, s["a"] + off, s["b"]))
    out.append('</div>')
    if i == 8:
        out.append('<div class="closing"><i></i><span>دوره</span></div>')
    return head(HEADS[i]) + "".join(out) + cap(s["a"])


def o_chips(i):
    s = SHOTS[i]
    cells = []
    for k in range(15):
        cls = "chip eg" if k == 6 else "chip"
        cells.append('<i class="%s" data-k="%d" style="--k:%d"></i>' % (cls, k, k))
    return (head(HEADS[i]) + '<div class="chips">%s</div>' % "".join(cells)
            + '<div class="chiplb">صوت مصري</div>' + cap(s["a"]))


def o_counter(i):
    s = SHOTS[i]
    if i == 10:
        langs = "".join('<i class="lang" data-k="%d" style="--k:%d"></i>' % (k, k) for k in range(11))
        return (head(HEADS[i]) + '<div class="big41" data-to="41">0</div><div class="sub41">صوت</div>'
                '<div class="langs">%s</div><div class="langlb">11 لغة</div>' % langs + cap(s["a"]))
    return (head(HEADS[i]) + '<div class="cmp"><div class="ln native">مصري</div>'
            '<div class="ln trans"><s>إنجليزي مترجم</s></div></div>' + cap(s["a"]))


TIERS = [("Free", 1), ("Go", 1), ("Plus", 2), ("Pro", 2), ("Business", 2)]


def o_tier(i):
    s = SHOTS[i]
    lit = {12: (1,), 13: (1,), 14: (1,), 15: (2,), 16: (2,), 17: (2,)}.get(i, (1,))
    rows = []
    for name, tier in TIERS:
        cls = "row on" if tier in lit else "row"
        rows.append('<div class="%s" data-k="%d"><span class="tn">%s</span><i class="bar" style="--t:%d"></i></div>' % (cls, len(rows), name, tier))
    extra = ""
    if i == 13:
        extra = '<div class="tag">GPT-Live-1.2 Quip</div>'
    if i == 14:
        extra = '<div class="tag lighter">أخف</div>'
    if i in (16, 17):
        extra = ('<div class="marks"><span class="mk">كاميرا</span><span class="mk">مشاركة الشاشة</span></div>')
    return head(HEADS[i]) + '<div class="tiers">%s</div>' % "".join(rows) + extra + cap(s["a"])


def o_menu(i):
    s = SHOTS[i]
    rows = [("إنجليزي", 0), ("مصري", 1), ("فرنساوي", 0), ("ألماني", 0)]
    out = ['<div class="menu"><div class="mtitle">Voice mode</div>']
    for name, on in rows:
        out.append('<div class="mrow" data-k="%d"><i class="dotv"></i><span>%s</span></div>' % (len(out) - 1, name))
    out.append('</div>')
    return head(HEADS[i]) + "".join(out) + cap(s["a"])


def o_comment(i):
    s = SHOTS[i]
    if i == 21:
        return (head(HEADS[i]) + '<div class="cbox"><i class="caret"></i><div class="cline" data-type="شات جي بي تي بقى بيتكلم مصري"></div>'
                '<div class="cbtn">إرسال</div></div>' + cap(s["a"]))
    # the film ends by becoming the next one: the comment's own line is the headline, and the waveform has just begun
    return ('<div class="head nexthead">شات جي بي تي بقى بيتكلم مصري</div>'
            + svg(bars(SHOTS[0]["a"], SHOTS[0]["b"], 895, 425, tbase=s["a"],
                        tspan=(s["b"] - s["a"])), "a") + cap(s["a"]))


HEADS = ["بيتكلم <span class=\"ac\">مصري</span>", "اللي إنت <span class=\"ac\">واقف قصاده</span>",
         "<span class=\"ac\">بكاميرا</span> موبايلك", "في <span class=\"ac\">نفس اللحظة</span>",
         "الموديل <span class=\"ac\">اسمه</span>", "<span class=\"ac\">نزل</span> يوم",
         "<span class=\"ac\">تلات قنوات</span> في نفس الثانية", "بيسمع ويتكلم <span class=\"ac\">ويشوف</span>",
         "<span class=\"ac\">من غير</span> ما يستنى دوره", "<span class=\"ac\">15</span> صوت",
         "<span class=\"ac\">41</span> صوت", "مش <span class=\"ac\">إنجليزي مترجم</span>",
         "على <span class=\"ac\">Free</span> أو <span class=\"ac\">Go</span>", "اسمه <span class=\"ac\">Quip</span>",
         "بيشتغل <span class=\"ac\">أخف</span>", "النسخة <span class=\"ac\">المدفوعة</span>",
         "النسخة <span class=\"ac\">الكاملة</span>", "الكاميرا <span class=\"ac\">ومشاركة الشاشة</span>",
         "<span class=\"ac\">Voice mode</span>", "الصوت <span class=\"ac\">المصري</span>",
         "<span class=\"ac\">وري</span> الكاميرا", "النتيجة <span class=\"ac\">في كومنت</span>",
         "<span class=\"ac\">الحلقة</span> الجاية"]

BUILDERS = [o_wave, lambda i: o_room(i), lambda i: o_room(i, close=True), lambda i: o_room(i, over=True),
             o_ident, o_ident, o_channels, o_channels, o_channels, o_chips, o_counter, o_counter,
             o_tier, o_tier, o_tier, o_tier, o_tier, o_tier, o_menu, o_menu, lambda i: o_room(i, pan=True), o_comment, o_comment]

sections = []
for i, s in enumerate(SHOTS):
    sections.append('<section class="q%d" data-a="%.3f" data-b="%.3f"><div class="stage">%s</div></section>'
                    % (i + 1, s["a"], s["b"], BUILDERS[i](i)))

CSS = """
@font-face { font-family:"Cairo"; src:url("assets/fonts/Cairo-Black.ttf") format("truetype"); font-weight:900; font-display:block; }
@font-face { font-family:"Mono"; src:url("assets/fonts/DejaVuSansMono-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
@font-face { font-family:"Kufi"; src:url("assets/fonts/NotoKufiArabic-Bold.ttf") format("truetype"); font-weight:700; font-display:block; }
html, body { --accent:#7C28E4; margin:0; width:1080px; height:1920px; overflow:hidden; background:#FEFAF4; font-family:Cairo; }
#dots { display:none !important; }
#handle { position:absolute; left:0; right:0; text-align:right; top:174px; padding-right:251px;
  font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; line-height:1; color:#171211; letter-spacing:0;
  direction:ltr; unicode-bidi:isolate; z-index:7; }
#handle:before { content:""; position:absolute; right:176px; top:14px; width:46px; height:3px; border-radius:2px; background:var(--accent,#7C28E4); }
body::before { content:""; position:fixed; inset:0; z-index:0;
  background:radial-gradient(120% 80% at 78% 8%, rgba(255,196,140,0.40), rgba(255,222,196,0.10) 45%, rgba(254,250,244,0) 70%),
             radial-gradient(90% 60% at 12% 96%, rgba(255,214,170,0.32), rgba(254,250,244,0) 62%); }
section { position:absolute; inset:0; opacity:0; }
section.on { opacity:1; }
.stage { position:absolute; inset:0; }
.head { position:absolute; z-index:5; left:65px; right:65px; top:300px; text-align:center; font-family:Cairo; font-weight:900;
  font-size:88px; line-height:1.30; color:#171211;
  text-shadow:0 3px 0 rgba(255,252,248,0.98), 0 0 18px rgba(255,252,248,1), 0 0 40px rgba(255,252,248,0.92), 0 16px 38px rgba(120,78,48,0.40); }
.head .ac { color:var(--accent,#7C28E4); }
#capscrim { position:absolute; left:0; right:0; top:1180px; height:460px; z-index:4;
  background:linear-gradient(180deg, rgba(254,250,244,0) 0%, rgba(254,250,244,0.72) 30%, rgba(254,250,244,0.90) 46%, rgba(254,250,244,0.90) 64%, rgba(254,250,244,0.66) 82%, rgba(254,250,244,0) 100%); }
.cap { position:absolute; z-index:5; left:34px; right:34px; top:1385px; text-align:center; font-family:Kufi; font-weight:700;
  font-size:38px; line-height:1.45; color:#171211;
  text-shadow:0 3px 0 rgba(255,252,248,0.96), 0 0 24px rgba(255,252,248,0.95), 0 14px 34px rgba(120,78,48,0.34); }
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
.cam.pan .pic { left:-330px; top:-40px; width:1740px; height:2000px; object-position:22% 62%;
  filter:sepia(0.34) saturate(0.74) brightness(0.86) contrast(1.10); }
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
.vf .fo { position:absolute; left:14px; top:470px; width:400px; height:540px; border:3px solid rgba(23,18,17,0.50); border-radius:10px; }
.cam .grain { position:absolute; inset:0; opacity:0.10; mix-blend-mode:multiply;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/></filter><rect width='160' height='160' filter='url(%23n)' opacity='0.55'/></svg>"); }
.ident { position:absolute; left:110px; right:110px; top:575px; text-align:center; }
.mark { width:250px; height:250px; }
.nm { margin-top:44px; font-family:Cairo; font-weight:900; font-size:104px; color:#171211; direction:ltr; }
.rule { display:block; width:300px; height:3px; margin:34px auto 26px; background:linear-gradient(90deg, rgba(124,40,228,0), #7C28E4, rgba(124,40,228,0)); }
.dt { font-family:Kufi; font-weight:700; font-size:58px; color:#7C28E4; opacity:0; }
.dt.on { opacity:1; }
/* three channels: the same second, three tracks, one phase */
.chans { position:absolute; left:90px; right:90px; top:600px; }
.ch { position:relative; height:150px; margin-bottom:44px; }
.ch .lb { position:absolute; right:0; top:0; font-family:Kufi; font-weight:700; font-size:44px; color:#171211; }
.ch .trk { position:absolute; right:0; left:0; top:78px; height:8px; border-radius:4px; background:rgba(23,18,17,0.12); display:block; }
.ch .dot { position:absolute; top:-11px; width:30px; height:30px; border-radius:50%; background:var(--accent,#7C28E4);
  box-shadow:0 0 26px rgba(124,40,228,0.55); will-change:left; }
.chans.closed .trk { background:rgba(124,40,228,0.26); }
.closing { position:absolute; left:90px; right:90px; top:1090px; height:90px; }
.closing i { position:absolute; left:0; right:0; top:44px; height:3px; background:var(--accent,#7C28E4); }
.closing span { position:absolute; left:50%; transform:translateX(-50%); top:0; padding:0 22px; background:#FEFAF4;
  font-family:Kufi; font-weight:700; font-size:38px; color:#171211; }
/* the 15 voices: one row of chips, the Egyptian one marked */
.chips { position:absolute; left:105px; right:105px; top:590px; display:flex; flex-wrap:wrap; gap:20px; justify-content:center; }
.chip { width:152px; height:152px; transform-origin:center center; border-radius:60px; background:rgba(23,18,17,0.08); display:block; }
.chip.eg { background:var(--accent,#7C28E4); box-shadow:0 0 40px rgba(124,40,228,0.45); }
.chiplb { position:absolute; left:0; right:0; top:1160px; text-align:center; font-family:Kufi; font-weight:700;
  font-size:40px; color:var(--accent,#7C28E4); }
/* the counter */
.big41 { position:absolute; left:0; right:0; top:560px; text-align:center; font-family:Cairo; font-weight:900;
  font-size:360px; line-height:1; color:#171211; direction:ltr; }
.sub41 { position:absolute; left:0; right:0; top:930px; text-align:center; font-family:Kufi; font-weight:700; font-size:52px; color:#171211; }
.langs { position:absolute; left:150px; right:150px; top:1040px; display:flex; gap:12px; justify-content:center; }
.lang { width:44px; height:44px; border-radius:6px; background:rgba(124,40,228,0.30); display:block; }
.langlb { position:absolute; left:0; right:0; top:1110px; text-align:center; font-family:Kufi; font-weight:700; font-size:40px; color:var(--accent,#7C28E4); }
.cmp { position:absolute; left:120px; right:120px; top:660px; }
.cmp .ln { font-family:Cairo; font-weight:900; font-size:96px; line-height:1.5; color:#171211; text-align:center; }
.cmp .trans { color:rgba(23,18,17,0.42); position:relative; }
.cmp .trans s { text-decoration:none; }
.cmp .trans::after { content:""; position:absolute; left:8%; top:54%; height:6px; width:var(--strike,0%);
  background:rgba(23,18,17,0.72); border-radius:3px; }
/* the tier table */
.tiers { position:absolute; left:110px; right:110px; top:600px; }
.row { position:relative; height:92px; margin-bottom:10px; }
.row .tn { position:absolute; right:0; top:20px; font-family:Mono; font-weight:700; font-size:48px; color:rgba(23,18,17,0.40); direction:ltr; }
.row.on .tn { color:#171211; }
.row .bar { position:absolute; right:290px; left:0; top:42px; height:10px; border-radius:5px; background:rgba(23,18,17,0.08);
  display:block; transform-origin:right center; }
.row.on .bar { background:var(--accent,#7C28E4); }
.tag { position:absolute; left:0; right:0; top:1180px; text-align:center; font-family:Kufi; font-weight:700; font-size:42px; color:var(--accent,#7C28E4); }
.tag.lighter { color:#171211; }
.marks { position:absolute; left:110px; right:110px; top:1170px; display:flex; gap:24px; justify-content:center; }
.mk { font-family:Kufi; font-weight:700; font-size:36px; color:#FEFAF4; background:var(--accent,#7C28E4); padding:14px 26px; border-radius:8px; }
/* the voice menu */
.menu { position:absolute; left:120px; right:120px; top:590px; background:rgba(255,252,248,0.86); border-radius:18px;
  box-shadow:0 18px 50px rgba(120,78,48,0.18); padding:34px 40px; }
.mtitle { font-family:Mono; font-weight:700; font-size:40px; color:rgba(23,18,17,0.55); direction:ltr; text-align:right; margin-bottom:20px; }
.mrow { position:relative; height:110px; }
.mrow .dotv { position:absolute; right:0; top:40px; width:28px; height:28px; border-radius:50%; background:rgba(23,18,17,0.16); display:block; }
.mrow span { position:absolute; right:56px; top:26px; font-family:Kufi; font-weight:700; font-size:44px; color:rgba(23,18,17,0.55); }
.mrow.on .dotv { background:var(--accent,#7C28E4); box-shadow:0 0 22px rgba(124,40,228,0.5); }
.mrow.on span { color:#171211; }
/* the comment box, and the next episode */
.cbox { position:absolute; left:110px; right:110px; top:640px; background:rgba(255,252,248,0.90); border-radius:20px;
  border:3px solid rgba(23,18,17,0.14); padding:40px 44px 150px; box-shadow:0 18px 50px rgba(120,78,48,0.16); }
.cline { font-family:Kufi; font-weight:700; font-size:40px; color:#171211; line-height:1.5; }
.caret { display:inline-block; width:4px; height:46px; background:var(--accent,#7C28E4); }
.cbtn { position:absolute; left:44px; bottom:40px; font-family:Kufi; font-weight:700; font-size:34px; color:#FEFAF4;
  background:var(--accent,#7C28E4); padding:12px 30px; border-radius:8px; }
.next { position:absolute; left:0; right:0; top:640px; text-align:center; }
.nf { position:relative; width:420px; height:740px; margin:0 auto; border:4px solid #171211; border-radius:16px; overflow:hidden; }
.nfb { position:absolute; inset:0; background:radial-gradient(120% 80% at 78% 8%, rgba(255,196,140,0.55), rgba(254,250,244,0) 70%); }
.head.nexthead { font-size:76px; }
.nf .nfc { position:absolute; left:0; right:0; top:40px; font-family:Kufi; font-weight:700; font-size:30px; color:#171211; padding:0 24px; }
.nf span { position:absolute; left:0; right:0; bottom:24px; font-family:Kufi; font-weight:700; font-size:34px; color:#171211; }
.arrow { position:absolute; left:50%; top:-90px; width:3px; height:80px; background:var(--accent,#7C28E4); }
"""

html = ('<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>wa_tg_full</title><style>'
        + CSS + '</style></head><body><div id="handle">@mesh3arf.official</div><div id="capscrim"></div>'
        + "\n".join(sections) + """
<script>
const W = 0.27;
const secs = Array.from(document.querySelectorAll("section"));
function seg(t,a,b){ return Math.max(0, Math.min(1, (t-a)/(b-a))); }
window.setTime = function(t){
  secs.forEach(function(s){
    const a = parseFloat(s.dataset.a), b = parseFloat(s.dataset.b);
    const on = t >= a - 0.001 && t < b - 0.001;
    s.classList.toggle("on", on);
    if(!on) return;
    s.querySelectorAll(".ph").forEach(function(ph){
      const ps = parseFloat(ph.dataset.s), pe = parseFloat(ph.dataset.e);
      if(t < ps){ ph.style.opacity = 0; return; }
      ph.style.opacity = 1;
      ph.style.transform = "translateX(" + (seg(t, ps, pe) * 1080).toFixed(1) + "px)";
    });
    s.querySelectorAll(".dot").forEach(function(d){
      const ds = parseFloat(d.dataset.s), de = parseFloat(d.dataset.e);
      d.style.left = (seg(t, ds, de) * 880).toFixed(1) + "px";
    });
    const hd = s.querySelector(".head"), cp = s.querySelector(".cap");
    [hd, cp].forEach(function(el){
      if(!el) return;
      const e = seg(t, a + 0.03, a + 0.30);
      el.style.opacity = e.toFixed(3);
      el.style.transform = "translateY(" + ((1 - e) * 20).toFixed(1) + "px)";
    });
    const im = s.querySelector(".cam .pic");
    if(im){
      const u = t - a;
      if(s.querySelector(".cam.pan")){
        /* the fourth look at the room: a slow pan across it, so it is a new view and not a replay of the framing the
           first three shots used */
        im.style.transform = "translate(" + (-260 + 520*seg(t,a,b)).toFixed(1) + "px," + (26*Math.sin(u*0.4)).toFixed(1)
          + "px) rotate(" + (1.1*seg(t,a,b)).toFixed(2) + "deg) scale(1.06)";
      } else {
        im.style.transform = "translate(" + (9*Math.sin(u*0.9)).toFixed(1) + "px," + (7*Math.cos(u*0.7)).toFixed(1)
          + "px) rotate(" + (0.6*Math.sin(u*0.5)).toFixed(2) + "deg) scale(" + (1.03 + 0.07*seg(t,a,b)).toFixed(4) + ")";
      }
    }
    /* NO SHOT IS EVER STILL. The entrance is the first thing an object does, not the only thing: everything below runs
       on the shot's own progress u, so the object is still moving on the frame before the cut. This is the rule the
       still gate measures (gates/still_gate.py): no run of more than 8 frames below the motion floor. */
    const u = seg(t, a, b);
    /* every object also keeps a slow life of its own for the whole shot: the drivers above can finish (a bar reaches its
       length, a strike crosses the line), and an object that finishes is an object that freezes. These never finish. */
    const st = s.querySelector(".stage");
    if(st) st.style.transform = "scale(" + (1.0 + 0.012*u).toFixed(4) + ") translateY(" + (-8*u).toFixed(1) + "px)";
    const breathe = function(el, amp, rate, phase){
      if(!el) return;
      // transform, not margin: a margin write forces layout on every frame, which is what made the render crawl
      el.style.transform = "translateY(" + (amp * Math.sin(u*rate + (phase||0))).toFixed(2) + "px)";
    };
    breathe(s.querySelector(".cmp .native"), 6, 2.2, 0);
    breathe(s.querySelector(".cmp .trans"), 6, 2.2, 1.6);
    breathe(s.querySelector(".big41"), 4, 1.8, 0);
    breathe(s.querySelector(".chiplb"), 3, 2.6, 0);
    const idb = s.querySelector(".ident");
    if(idb) idb.style.transform = "translateY(" + (-16*u).toFixed(1) + "px) scale(" + (1 + 0.02*u).toFixed(3) + ")";
    const fo = s.querySelector(".vf .fo");
    if(fo){ fo.style.left = (14 + 70*u).toFixed(1) + "px"; fo.style.top = (470 - 60*u).toFixed(1) + "px"; }
    s.querySelectorAll(".chip").forEach(function(c, k){
      const p = Math.max(0, Math.min(1, (u - k / 20) * 6));
      c.style.opacity = (0.16 + 0.84*p).toFixed(2);
      c.style.transform = "scale(" + (0.86 + 0.14*p).toFixed(3) + ")";
    });
    const eg = s.querySelector(".chip.eg");
    if(eg) eg.style.transform = "scale(" + (1 + 0.06*Math.sin(u*Math.PI*3)).toFixed(3) + ")";
    const b41 = s.querySelector(".big41");
    if(b41) b41.textContent = Math.round(parseFloat(b41.dataset.to) * Math.min(1, u*1.15));
    s.querySelectorAll(".lang").forEach(function(l, k){
      l.style.opacity = (u*11 > k ? 1 : 0.14).toFixed(2);
    });
    const tr = s.querySelector(".cmp .trans");
    if(tr) tr.style.setProperty("--strike", (Math.min(1, u*1.25)*100).toFixed(1) + "%");
    s.querySelectorAll(".tiers .row").forEach(function(r, k){
      const p = Math.max(0, Math.min(1, (u - k*0.10) * 4));
      r.style.opacity = (0.14 + 0.86*p).toFixed(2);
      r.style.transform = "translateX(" + ((1-p)*44).toFixed(1) + "px)";
      const bar = r.querySelector(".bar");
      if(bar) bar.style.transform = "scaleX(" + (p * (1 + 0.012*Math.sin(u*9 + k))).toFixed(3) + ")";
    });
    const mrows = s.querySelectorAll(".menu .mrow");
    if(mrows.length){
      /* the highlight travels down the list without stopping: a stepped highlight is still for most of the shot */
      const pos = u * (mrows.length - 1);
      mrows.forEach(function(r, k){
        const dd = Math.max(0, 1 - Math.abs(pos - k));
        r.style.background = "rgba(124,40,228," + (0.16*dd).toFixed(3) + ")";
        r.style.transform = "translateX(" + (-10*dd).toFixed(1) + "px)";
        const dot = r.querySelector(".dotv");
        if(dot){ dot.style.background = dd > 0.5 ? "#7C28E4" : "rgba(23,18,17,0.16)";
                 dot.style.transform = "scale(" + (1 + 0.35*dd).toFixed(3) + ")"; }
      });
    }
    const cl = s.querySelector(".cline");
    if(cl && cl.dataset.type) cl.textContent = cl.dataset.type.slice(0, Math.round(cl.dataset.type.length * Math.min(1, u*1.12)));
    const cb = s.querySelector(".cbtn");
    if(cb) cb.style.transform = "scale(" + (1 + 0.05*Math.sin(u*Math.PI*4)).toFixed(3) + ")";
    /* the bars grow as the playhead reaches them: the waveform is the voice, so it moves like the voice */
    s.querySelectorAll("rect[data-t]").forEach(function(r){
      const tb = parseFloat(r.dataset.t), hh = parseFloat(r.dataset.h), base = parseFloat(r.dataset.base);
      const g = Math.max(0, Math.min(1, (t - tb) / 0.14));
      r.setAttribute("y", (base - hh * g).toFixed(1));
      r.setAttribute("height", (2 * hh * g).toFixed(1));
    });
  });
};
window.setTime(0);
</script></body></html>""")

(HERE / "film.html").write_text(html, encoding="utf-8")

# the declaration, extended with what the frame gates need from the film itself
decl = json.load(open(HERE / "gates" / "declaration.json", encoding="utf-8"))
SEL = [".wf.a", ".cam", ".cam.close", ".cam", ".ident", ".ident", ".chans", ".chans", ".chans", ".chips", ".big41",
       ".cmp", ".tiers", ".tiers", ".tiers", ".tiers", ".tiers", ".tiers", ".menu", ".menu", ".cam", ".cbox", ".next"]
BOX = [(1080, 1920), (1080, 1920), (1080, 1920), (1080, 1920), (860, 550), (860, 550), (900, 460), (900, 460),
       (900, 520), (720, 400), (600, 460), (840, 300), (860, 560), (860, 560), (860, 560), (860, 560), (860, 560),
       (860, 560), (840, 520), (840, 520), (1080, 1920), (860, 400), (420, 740)]
for i, s in enumerate(decl["shots"]):
    s["headline"] = HEADS[i]
    s["object"] = {"selector": SEL[i], "w": BOX[i][0], "h": BOX[i][1], "radius": 0, "continues": i + 1 in {3, 6, 8, 9, 14, 15, 17, 18, 20}}
decl["film"] = "film.html"
decl["canvas"] = {"w": W, "h": H, "fps": FPS}
decl["duration"] = DUR
decl["generated_by"] = "projects/wa_tg_full/mk_full.py (shots and captions from mk_plan.py, extended with the film's own selectors)"
json.dump(decl, open(HERE / "gates" / "declaration.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

(HERE / "build").mkdir(exist_ok=True)
json.dump({"generated_by": "projects/wa_tg_full/mk_full.py", "fps": FPS,
           "starts": [round(s["a"], 3) for s in SHOTS], "durs": [round(s["b"] - s["a"], 3) for s in SHOTS],
           "total": DUR, "lead": [0.0] * len(SHOTS), "env": ENV, "ons": [round(s["a"], 3) for s in SHOTS]},
          open(HERE / "build" / "timeline.json", "w", encoding="utf-8"))
print("film.html: %d bytes, %.2f s, %d shots, %d captions" % (len(html), DUR, len(SHOTS), len(CAPS)))
