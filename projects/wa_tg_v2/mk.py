"""Head of the build: the film's own constants (headlines, markup, style, motion), assembled into mk.py.

Fourteen spoken lines of the WhatsApp/Telegram comparison, in the locked style of the project: the cream ground, the
headline over the object band, the karaoke caption, no cuts, and a real icon wherever an app is named. Every beat's
object comes from its own sentence, and every object sits on the band centred on the frame.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(ROOT, "projects", "reel_ref_clone", "film12.html")
ICONS = os.path.join(HERE, "assets", "icons")

KINDS = ["obj","obj","obj","obj","obj","obj","obj","obj","count","count","obj","obj","obj","obj","obj"]

HEADLINES = [
    ["ChatGPT", 'بقى <span class="accent">مصري</span>'],
    ["بيشوف", 'اللي <span class="accent">قصادك</span>'],
    ["في نفس <span class=\"accent\">الثانية</span>", ""],
    ["GPT-Live-1.2", '<span class="accent">18</span> ديسمبر'],
    ["full-duplex", 'سمع وكلام <span class="accent">ورؤية</span>'],
    ["إنه", '<span class="accent">بيسمع</span>'],
    ["ويتكلم", ""],
    ["ويشوف", '<span class="accent">الفيديو</span>'],
    ["مفيش دور", '<span class="accent">مستني</span>'],
    ["15 صوت", 'منهم <span class="accent">مصري</span>'],
    ["41 صوت", 'في <span class="accent">11</span> لغة'],
    ["Free / Go", 'نسخة <span class="accent">Quip</span>'],
    ["Plus / Pro / Business", 'النسخة <span class="accent">الكاملة</span>'],
    ["Voice mode", 'اختار <span class="accent">المصري</span>'],
    ["النتيجة", 'في <span class="accent">كومنت</span>'],
]

_ICON_N = [0]


def icon(name, cls="ic", w=None):
    """A vendored icon, inline, with its own attributes kept and only class/size replaced.

    A vendored file may carry gradient ids of its own, and inlining the same mark twice would give the frame two
    elements with one id: each instance's ids are suffixed, so the second copy paints its own gradient.
    """
    s = open(os.path.join(ICONS, "%s.svg" % name), encoding="utf-8").read()
    _ICON_N[0] += 1
    sfx = "-i%d" % _ICON_N[0]
    for gid in sorted(set(re.findall(r'id="([^"]+)"', s))):
        s = s.replace('id="%s"' % gid, 'id="%s%s"' % (gid, sfx)).replace("url(#%s)" % gid, "url(#%s%s)" % (gid, sfx))
    # an svg with width/height and no viewBox does not scale: drawn smaller, its artwork is clipped at the element
    # box, which is how the OpenAI mark lost its right edge while every bounds check passed. The box is declared here.
    if "viewBox" not in s:
        m = re.search(r'<svg[^>]*\bwidth="([\d.]+)"[^>]*\bheight="([\d.]+)"', s)
        if m:
            s = re.sub(r"<svg", '<svg viewBox="0 0 %s %s"' % (m.group(1), m.group(2)), s, count=1)
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<(title|desc|metadata)\b.*?</\1>", "", s, flags=re.S | re.I)
    m = re.search(r"<svg\b[^>]*>", s)
    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0)).replace("<svg", '<svg class="%s"' % cls, 1)
    out = re.sub(r"\s+", " ", s[:m.start()] + tag + s[m.end():]).strip()
    if w:
        out = out.replace('<svg class="%s"' % cls, '<svg class="%s" style="width:%dpx;height:%dpx"' % (cls, w, w), 1)
    return out


def _cls(parts):
    return " ".join(p for p in parts if p)


def el(role, word, inner, cls="", **attrs):
    """An element that arrives on a word: mk.py replaces data-w with the word's measured time."""
    extra = "".join(' %s="%s"' % (k.rstrip("_").replace("_", "-"), v) for k, v in attrs.items())
    return '<div class="%s" data-w="%s"%s>%s</div>' % (_cls(["el", role, cls]), word, extra, inner)


def leaf(role, word, inner, cls="", **attrs):
    """Content on screen pale from the object's arrival and coming up on its own word."""
    extra = "".join(' %s="%s"' % (k.rstrip("_").replace("_", "-"), v) for k, v in attrs.items())
    return '<div class="%s" data-w="%s"%s>%s</div>' % (_cls(["lf", role, cls]), word, extra, inner)


def tile(app, size=190, label=None):
    """One app tile: its real mark and its name, on the style's white card."""
    px = int(size * 0.54)
    name = label if label is not None else ("واتساب" if app == "wa" else "تيليجرام")
    return ('<div class="tile" style="width:%dpx;height:%dpx;border-radius:%dpx">'
            '<span class="mk">%s</span><span class="nm">%s</span></div>'
            % (size, size, int(size * 0.27), icon({"wa": "whatsapp", "tg": "telegram"}[app], "ic", px), name))


def filechip(size="2 GB", px=30):
    return ('<div class="file"><span class="fi">%s</span><span class="sz">%s</span></div>'
            % (icon("file-text", "ic", px), size))


MARKUP = [
    # 1
    ('<div class="b1">' + el("o1", "بقى", '<div class="card tall"><div style="display:flex;align-items:center;gap:18px">' + icon("openai", "ic", 128) + '<span class="nm" style="font-family:Cairo;font-weight:900;font-size:44px;color:#171211">ChatGPT</span></div><div class="bars"><i style="height:26px"></i><i style="height:75px"></i><i style="height:54px"></i><i style="height:33px"></i><i style="height:82px"></i><i style="height:61px"></i><i style="height:40px"></i></div></div>', dy="0") + '</div>'),

    # 2
    ('<div class="b2">' + el("o2", "يشوف", '<div class="card tall"><div class="phone"><div class="view"><span class="seen"></span></div><div class="focus"><i></i><i></i><i></i><i></i></div></div></div>', dy="0") + '</div>'),

    # 3
    ('<div class="b3">' + el("o3", "اللحظة", '<div class="card"><div class="num">1<em> ثانية</em></div><div class="row"><div class="bars"><i style="height:24px"></i><i style="height:52px"></i><i style="height:40px"></i><i style="height:28px"></i><i style="height:56px"></i></div></div></div>', dy="0") + '</div>'),

    # 4
    ('<div class="b4">' + el("o4", "الموديل", '<div class="card"><div class="chip on" style="font-size:40px">GPT-Live-1.2</div><div class="row"><div class="chip">18 ديسمبر</div></div></div>', dy="0") + '</div>'),

    # 5a - the definition, no orb: the two directions of a duplex line run at the same time, one streak right and
    # one left, passing each other at the centre on «معناها». Every number comes from style.tokens.json (shot5 + safe).
    ('<div class="b5a">' + el("o5", "ومعمارية", (
        '<div class="b5s">'
        '<i class="sig out"></i><i class="sig in"></i>'
        '<div class="hzn"></div>'
        '</div>'), dy="0") + '</div>'),

    # 5b - hearing: arcs arrive from beyond the frame edges and converge on the orb. Direction is inward.
    ('<div class="b5b">' + el("o5", "إنه", (
        '<div class="b5s">'
        '<div class="orbwrap"><div class="orb"></div>'
        '<div class="ring in r1"><i class="up"></i><i class="dn"></i></div><div class="ring in r2"><i class="up"></i><i class="dn"></i></div><div class="ring in r3"><i class="up"></i><i class="dn"></i></div></div>'
        '<div class="hzn"></div>'
        '<div class="sen"><b>سمع</b><span>الصوت جاي منك</span></div>'
        '</div>'), dy="0") + '</div>'),

    # 5c - speaking: the same language leaves the orb and exits past the edges. Direction is outward.
    ('<div class="b5c">' + el("o5", "ويتكلم", (
        '<div class="b5s">'
        '<div class="orbwrap"><div class="orb"></div>'
        '<div class="ring out r1"><i class="up"></i><i class="dn"></i></div><div class="ring out r2"><i class="up"></i><i class="dn"></i></div><div class="ring out r3"><i class="up"></i><i class="dn"></i></div></div>'
        '<div class="hzn"></div>'
        '<div class="sen"><b>كلام</b><span>بيرد في نفس اللحظة</span></div>'
        '</div>'), dy="0") + '</div>'),

    # 5d - seeing: the orb is the thing doing the looking; a beam leaves it and sweeps the frame.
    ('<div class="b5d">' + el("o5", "ويشوف", (
        '<div class="b5s">'
        '<div class="orbwrap"><div class="orb"></div><div class="iris"></div></div>'
        '<div class="beam"></div>'
        '<div class="hzn"></div>'
        '<div class="sen"><b>رؤية</b><span>وشايف الكادر</span></div>'
        '</div>'), dy="0") + '</div>'),

    # 6
    ('<div class="b6">' + el("o6", "يستنى", '<div class="card"><div class="loop"><span class="ar"></span><span class="ar" style="background:#171211"></span></div><div class="num" style="font-size:84px">0<em> انتظار</em></div></div>', dy="0") + '</div>'),

    # 7
    ('<div class="b7">' + el("o7", "15", '<div class="card tall"><div class="num">15<em> صوت</em></div><div class="dots"><i class="on"></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div><div class="row"><div class="chip on">مصري</div></div></div>', dy="0") + '</div>'),

    # 8
    ('<div class="b8">' + el("o8", "41", '<div class="card"><div class="num">41<em> صوت</em></div><div class="row"><div class="chip">11 لغة</div></div></div>', dy="0") + '</div>'),

    # 9
    ('<div class="b9">' + el("o9", "Free", '<div class="card"><div class="row"><div class="chip">Free</div><div class="chip">Go</div></div><div class="chip on" style="font-size:40px">GPT-Live-1.2 Quip</div></div>', dy="0") + '</div>'),

    # 10
    ('<div class="b10">' + el("o10", "الكاملة", '<div class="card tall"><div class="row"><div class="chip">Plus</div><div class="chip">Pro</div><div class="chip">Business</div></div><div class="chip on" style="font-size:38px">النسخة الكاملة</div><div class="row"><div class="chip">الكاميرا</div><div class="chip">مشاركة الشاشة</div></div></div>', dy="0") + '</div>'),

    # 11
    ('<div class="b11">' + el("o11", "الصوت", '<div class="card tall"><div class="row"><div class="chip">Voice mode</div></div><div class="row"><div class="chip dim">إنجليزي</div><div class="chip on">مصري</div><div class="chip dim">فرنساوي</div></div><div class="row"><div class="chip">الكاميرا شغالة</div></div></div>', dy="0") + '</div>'),

    # 12
    ('<div class="b12">' + el("o12", "كومنت", '<div class="card tall"><div class="cmt">اكتب النتيجة…</div><div class="row"><div class="chip on">النتيجة</div></div><div class="brand" dir="ltr" style="direction:ltr;unicode-bidi:isolate">@mesh3arf.official</div></div>', dy="0") + '</div>'),

]


SUBJECTS_ALL = [
    {"name": "Telegram", "kind": "LOGO", "file": "assets/icons/telegram.svg",
     "source": "https://telegram.org/img/t_logo.svg",
     "licence": "trademark, the mark itself, unmodified, downloaded from Telegram's own site", "date": "2026-12-18"},
    {"name": "WhatsApp", "kind": "LOGO", "file": "assets/icons/whatsapp.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg",
     "licence": "trademark, the mark itself, unmodified; the file is WhatsApp Media Library's own vector",
     "date": "2026-12-18"},
]

CSS = """
.b1,.b2,.b3,.b4,.b5,.b6,.b7,.b8,.b9,.b10,.b11,.b12 { position:absolute; left:0; top:0; width:1080px; height:1920px; }
.card { position:absolute; left:176px; top:700px; width:728px; height:420px; border-radius:44px; background:#FFFDF9;
  box-shadow:0 18px 46px rgba(120,78,48,0.13), inset 0 0 0 2px rgba(120,78,48,0.07);
  display:flex; flex-direction:column; align-items:center; justify-content:center; gap:22px; }
.card.tall { height:520px; }
.row { display:flex; align-items:center; justify-content:center; gap:18px; }
.chip { display:inline-flex; align-items:center; gap:12px; padding:16px 26px; border-radius:26px;
  background:#FBF1E6; font-family:Cairo,sans-serif; font-weight:800; font-size:34px; color:#171211;
  box-shadow:inset 0 0 0 2px rgba(120,78,48,0.10); white-space:nowrap; }
.chip.on { background:#7C28E4; color:#FFFDF9; box-shadow:0 12px 26px rgba(124,40,228,0.28); }
.chip.dim { opacity:0.45; }
.num { font-family:Cairo,sans-serif; font-weight:900; font-size:132px; line-height:1; color:#171211; }
.num em { font-style:normal; font-size:52px; color:#7C28E4; }
.lbl { font-family:Kufi,sans-serif; font-weight:700; font-size:34px; color:#6B5B4E; }
.bars { display:flex; align-items:center; gap:10px; height:120px; }
.bars i { display:block; width:18px; border-radius:9px; background:#7C28E4; }
.phone { width:300px; height:470px; border-radius:46px; background:#FFFDF9; box-shadow:0 18px 40px rgba(120,78,48,0.18),
  inset 0 0 0 3px rgba(120,78,48,0.12); position:relative; }
.phone .view { position:absolute; inset:26px; border-radius:30px; background:#FBF1E6; }
.phone .seen { position:absolute; left:50%; top:50%; width:150px; height:190px; margin:-95px 0 0 -75px;
  border-radius:22px; background:#FFFDF9; box-shadow:0 10px 24px rgba(120,78,48,0.18), inset 0 0 0 2px rgba(120,78,48,0.10); }
.phone .seen:after { content:""; position:absolute; left:50%; top:34px; width:74px; height:74px; margin-left:-37px;
  border-radius:37px; background:rgba(124,40,228,0.35); }
.focus { position:absolute; left:50%; top:50%; width:190px; height:190px; margin:-95px 0 0 -95px; }
.focus i { position:absolute; width:46px; height:46px; border:6px solid #7C28E4; border-radius:10px; }
.focus i:nth-child(1){ left:0; top:0; border-right:0; border-bottom:0; }
.focus i:nth-child(2){ right:0; top:0; border-left:0; border-bottom:0; }
.focus i:nth-child(3){ left:0; bottom:0; border-right:0; border-top:0; }
.focus i:nth-child(4){ right:0; bottom:0; border-left:0; border-top:0; }
.dots { display:flex; flex-wrap:wrap; gap:14px; width:520px; justify-content:center; }
.dots i { display:block; width:34px; height:34px; border-radius:17px; background:rgba(124,40,228,0.22); }
.dots i.on { background:#7C28E4; transform:scale(1.15); }
.lanes { display:flex; flex-direction:column; gap:18px; width:560px; }
.lane { display:flex; align-items:center; gap:16px; }
.lane .nm2 { font-family:Kufi,sans-serif; font-weight:700; font-size:30px; color:#6B5B4E; width:96px; text-align:right; }
.lane .wv { display:flex; align-items:center; gap:8px; height:44px; }
.lane .wv i { display:block; width:12px; border-radius:6px; background:#7C28E4; }
.cmt { width:560px; height:96px; border-radius:26px; background:#FBF1E6; box-shadow:inset 0 0 0 2px rgba(120,78,48,0.10);
  display:flex; align-items:center; padding:0 24px; font-family:Kufi,sans-serif; font-weight:700; font-size:30px; color:#9A8B7E; }
.brand { font-family:Cairo,sans-serif; font-weight:800; font-size:30px; color:#6B5B4E; }
.loop { display:flex; align-items:center; gap:24px; }
.loop .ar { width:190px; height:20px; border-radius:6px; background:#7C28E4; position:relative; }
.loop .ar:after { content:""; position:absolute; right:-2px; top:-11px; border:17px solid transparent; border-left-color:#7C28E4; }
/* the caption is plain type on the ground with a shadow, never a box: the engine's #pill carries a white
   background and a shadow of its own, and the project's rule is no box behind the caption */
#pill { background:transparent !important; box-shadow:none !important; }
/* the headline face has to cover Arabic too: Cairo Black alone has no و, and the fallback drew a Latin g */
.hl, .hl *, #g .hl, #g .hl * { font-family:"Noto Kufi Arabic","Cairo",sans-serif !important; }
#capwrap, #capwrap * { font-family:"Noto Kufi Arabic",sans-serif !important; }
/* the brand's mark is the film's accent, not a green of its own */
#handle:before { background:#7C28E4 !important; }
"""

APPLY = r"""
function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i], c = b.c || {};
  const q = function(s){ return iRoot.querySelector(s); };
  const qa = function(s){ return Array.from(iRoot.querySelectorAll(s)); };

  /* every .el is an object or a group of them, and it arrives on the word that names it */
  qa(".el").forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const dur = parseFloat(e.dataset.dur || "0.32");
    const a = easeOut(seg(t, at, dur));
    const dx = parseFloat(e.dataset.dx || "0"), dy = parseFloat(e.dataset.dy || "-46");
    e.style.opacity = a.toFixed(3);
    if (b.reserve) { e.style.transform = "none"; return; }
    e.style.transform = "translate(" + ((1-a)*dx).toFixed(1) + "px," + ((1-a)*dy).toFixed(1) + "px)";
  });
  /* .lf is content the object carries from its first frame: real, pale, and up to strength on its own word */
  qa(".lf").forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const a = easeOut(seg(t, at, 0.30));
    e.style.opacity = (0.78 + 0.22*a).toFixed(3);
  });

  if(b.kind === "pair"){
    const pair = q(".pair");
    if(pair){ pair.style.gap = (44 + 44*easeOut(seg(t, c.split, 0.44))).toFixed(1) + "px"; }
  }

  if(b.kind === "count"){
    const f = q(".fill");
    if(f){ const p = easeOut(seg(t, c.wave, Math.max(0.6, (b.t1 - c.wave) * 0.6)));
      f.style.clipPath = "inset(0 " + ((1-p)*100).toFixed(2) + "% 0 0)"; }
  }

  if(b.kind === "small"){
    /* three blocks that arrive one after another: 500, 500, 24, and the number under them is their sum */
    qa(".blk").forEach(function(k){
      const at = parseFloat(k.dataset.t || "0");
      const p = easeOut(seg(t, at, 0.26));
      k.style.opacity = p.toFixed(3);
      k.style.transform = "scale(" + (0.72 + 0.28*p).toFixed(3) + ")";
    });
  }

  if(b.kind === "flow"){
    const gt = c.walk;
    qa(".dot").forEach(function(d, n){
      const g = easeOut(seg(t, gt + n*0.04, 0.70));
      const x = (+d.dataset.sx) + ((+d.dataset.ex) - (+d.dataset.sx))*g;
      const y = (+d.dataset.sy) + ((+d.dataset.ey) - (+d.dataset.sy))*g;
      d.style.left = x.toFixed(1) + "px";
      d.style.top = y.toFixed(1) + "px";
      d.style.opacity = (0.15 + 0.85*g).toFixed(3);
    });
    const m = q(".mini");
    if(m){ m.style.opacity = (1 - 0.5*easeOut(seg(t, gt + 0.25, 0.6))).toFixed(3); }
    const bd = q(".badge");
    if(bd){ const p = easeOut(seg(t, c.answer, 0.34)); bd.style.opacity = p.toFixed(3);
      bd.style.transform = "scale(" + (0.7 + 0.3*p).toFixed(3) + ")"; }
  }

  if(b.kind === "premium"){
    const g = q(".file.grow");
    if(g){ const p = easeOut(seg(t, c.double, 0.42)); g.style.transform = "scale(" + (1 + 0.414*p).toFixed(4) + ")"; }
    const pm = q(".chip.prem");
    if(pm){ const p = easeOut(seg(t, c.premium, 0.30)); pm.style.opacity = p.toFixed(3);
      pm.style.transform = "scale(" + (0.6 + 0.4*p).toFixed(3) + ")"; }
  }

  if(b.kind === "cloud"){
    const fly = q(".fly");
    if(fly){ const p = easeOut(seg(t, c.lift, 0.62));
      fly.style.transform = "translate(0px," + (-150*p).toFixed(1) + "px)";
      fly.style.opacity = (1 - 0.9*p).toFixed(3); }
  }

  if(b.kind === "linked"){
    const br = q(".bridge");
    if(br){ const p = easeOut(seg(t, c.tie, 0.40)); br.style.transform = "scaleX(" + p.toFixed(3) + ")"; }
  }

  if(b.kind === "encrypt"){
    const seal = q(".seal");
    if(seal){ const p = easeOut(seg(t, c.seal, 0.34)); seal.style.opacity = p.toFixed(3);
      seal.style.transform = "scale(" + (0.55 + 0.45*p).toFixed(3) + ")"; }
    const ring = q(".sealring");
    if(ring){ const p = easeOut(seg(t, c.all, 0.42)); ring.style.opacity = (0.9*p).toFixed(3);
      ring.style.transform = "scale(" + (0.94 + 0.06*p).toFixed(3) + ")"; }
  }

  if(b.kind === "fork"){
    [["a", c.pickwa], ["b", c.picktg]].forEach(function(kv){
      const r = q(".ring." + kv[0]);
      if(!r) return;
      const p = easeOut(seg(t, kv[1], 0.34));
      r.style.opacity = (0.95*p).toFixed(3);
      r.style.transform = "scale(" + (0.92 + 0.08*p).toFixed(3) + ")";
    });
  }

  if(b.kind === "egypt"){
    qa(".av").forEach(function(a, n){
      const at = parseFloat(a.dataset.t || "0") + n*0.07;
      const p = easeOut(seg(t, at, 0.30));
      a.style.opacity = p.toFixed(3);
      a.style.transform = "scale(" + (0.6 + 0.4*p).toFixed(3) + ")";
    });
  }

  if(b.kind === "summary"){
    const pair = q(".pair");
    if(pair){ pair.style.gap = (60 - 18*easeOut(seg(t, c.level, 0.44))).toFixed(1) + "px"; }
  }
}
"""

# the word each special motion happens on, per beat
CUES = {}
# a beat whose object has absolutely positioned children fades rather than drops: a transform on the wrapper would make
# it the containing block for them and move the object's own parts to the wrong corner
RESERVE = {}
# where each beat's push starts: the beat's own camera move, 100% to 102% across the rest of the beat
PUSH = [1.4, 3.53, 6.33, 9.75, 11.80, 13.70, 14.60, 15.50, 17.84, 20.2, 24.87, 29.91, 35.42, 40.62, 44.09]


# what each motion of the film IS: the type the table knows, and the family this film names for it
MOTION_TYPE = {
    "o1": ("appears", "whoosh"),
    "o2": ("appears", "whoosh"),
    "o3": ("appears", "whoosh"),
    "o4": ("appears", "whoosh"),
    "o5": ("appears", "whoosh"),
    "o6": ("appears", "whoosh"),
    "o7": ("appears", "whoosh"),
    "o8": ("appears", "whoosh"),
    "o9": ("appears", "whoosh"),
    "o10": ("appears", "whoosh"),
    "o11": ("appears", "whoosh"),
    "o12": ("appears", "whoosh"),
    "push": ("camera_push", "tail"),
}
FAMILY_OVERRIDE = {}

MOTION_LABEL = {
    "o1": "the beat's object",
    "o2": "the beat's object",
    "o3": "the beat's object",
    "o4": "the beat's object",
    "o5": "the beat's object",
    "o6": "the beat's object",
    "o7": "the beat's object",
    "o8": "the beat's object",
    "o9": "the beat's object",
    "o10": "the beat's object",
    "o11": "the beat's object",
    "o12": "the beat's object",
    "push": "the beat's object growing under its own beat",
}
def words_global(tm):
    """timing.json holds one entry per script line; the film wants one flat word list and one span per line"""
    words, beats = [], []
    for ln in tm["lines"]:
        first = len(words)
        for w in ln["words"]:
            words.append({"w": w["w"], "s": w["s"], "e": w["e"]})
        beats.append({"i": ln["i"] - 1, "t0": ln["t0"], "t1": ln["t1"],
                      "first_word": first, "last_word": len(words) - 1})
    return words, beats


def chunks_for(tm):
    """caption lines: a new line at every measured pause of 0.20 s or more, three to six words a line"""
    words = tm["words"]
    pauses = tm["pauses"]
    lines, start = [], 0
    for s, e in pauses:
        # the first word that starts after the pause opens is the first word of the next line. The take's own word
        # timings are contiguous (a whisper word ends where the next begins), so asking for a word that ENDS before
        # the pause found nothing and the whole script came out as one line across the frame.
        cut = None
        for k in range(start, len(words)):
            if words[k]["s"] >= s - 0.02:
                cut = k
                break
        if cut is None or cut <= start:
            continue
        lines.append((start, cut))
        start = cut
    lines.append((start, len(words)))
    # a caption line is a whole phrase: it breaks where the script has a comma, never past six words, and never
    # ends on a connector. The three defects the owner read off the film: a line cut mid-sentence at 5.2 s, and
    # lines ending on «من», «أو», «على».
    CONNECTORS = {"من", "في", "على", "عن", "أو", "و", "اللي", "إن", "أن", "مع", "ما", "ال", "بـ", "لـ",
                  "لو", "عشان", "علشان", "لكن", "زي", "بعد", "قبل", "عند", "ونزل", "اللي"}
    segs, cur = [], []
    for w in words:
        # a chunk never spans a prepositional phrase: «بالكاميرا» and «للـ…» open a new line
        if len(cur) >= 2 and (w["w"].startswith("بال") or w["w"].startswith("لل")):
            segs.append(cur); cur = []
        cur.append(w)
        if w["w"].strip().endswith(("،", ".", "؟", "!")) or len(cur) >= (3 if any(re.search(r"[A-Za-z]", x["w"]) for x in cur) else 6):
            segs.append(cur); cur = []
    if cur:
        segs.append(cur)
    merged = []
    for c in segs:
        if len(c) == 1 and merged:
            merged[-1].extend(c)          # never a line of one word
        else:
            merged.append(c)
    segs = merged
    chunks, pos = [], 0
    for k, c in enumerate(segs):
        while len(c) > 1 and c[-1]["w"].strip("،.:") in CONNECTORS and k + 1 < len(segs):
            segs[k + 1].insert(0, c.pop())
        if c:
            chunks.append({"first": pos, "start": c[0]["s"], "w": [x["w"] for x in c]})
        pos += len(c)
    return chunks


ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")
TRAP_HAA = re.compile("[\u0647]")
TRAP_NUN = re.compile("\u0646(?=\u064A)")


def write_config(beats, lines):
    """Declare the film to the sourcing gate: one scene per beat, its script, its composition, its image decisions."""
    scenes = []
    for k, b in enumerate(beats):
        n = k + 1
        line = lines[k] if k < len(lines) else ""
        scenes.append({"beat": n, "kind": b["kind"], "comp": "scenes/beat_%d.html" % n,
                       "text": " ".join(HEADLINES[k]) + " " + line.strip(), "subjects": SUBJECTS_ALL})
    json.dump({"film": "film.html", "image_policy": "smart", "scenes": scenes},
              open(os.path.join(HERE, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def write_declarations(beats, tm, lines):
    for d in ("build", "content", "scenes"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    starts = [round(b["t0"], 3) for b in beats]
    durs = [round(b["t1"] - b["t0"], 3) for b in beats]
    json.dump({"fps": 60, "starts": starts, "durs": durs, "lead": [0.0] * len(beats),
               "total": round(tm["dur"], 3)},
              open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf-8"), indent=1)
    acts, seen = [], set()
    for k, b in enumerate(beats):
        n = k + 1
        open(os.path.join(HERE, "scenes", "beat_%d.html" % n), "w", encoding="utf-8").write(b["html"])
        acts.append({"id": "b%d" % n, "start": starts[k], "end": round(starts[k] + durs[k], 3), "dur": durs[k],
                     "text": (lines[k] if k < len(lines) else "").strip()})
        for m in ARABIC_RUN.findall(re.sub(r"<[^>]*>", "\n", b["html"])):
            m = " ".join(m.split()).strip(" .-")
            if len(m) > 1:
                seen.add(m)
    json.dump({"audio": "voice", "duration": round(tm["dur"], 3), "acts": acts},
              open(os.path.join(HERE, "content", "acts.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"status": "built for the owner to watch; not approved for publishing",
               "approved": [], "experiment": sorted(seen)},
              open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def write_gate_decls(beats, tm):
    """The two declarations the motion gates read: the stage objects, and what each element waits for."""
    objs = [
        {"beat": 1, "name": "the pair of app tiles", "selector": ".b1 .tile", "w": 196, "h": 196, "radius": 53},
        {"beat": 2, "name": "the group panel", "selector": ".b2 .panel", "w": 640, "h": 360, "radius": 40},
        {"beat": 3, "name": "the same panel on WhatsApp", "selector": ".b3 .panel", "w": 640, "h": 360,
         "radius": 40},
        {"beat": 4, "name": "the small group", "selector": ".b4 .mini", "w": 200, "h": 200, "radius": 28},
        {"beat": 5, "name": "the two app columns", "selector": ".b5 .tile", "w": 168, "h": 168, "radius": 45},
        {"beat": 6, "name": "the two app columns, one dimmed", "selector": ".b6 .tile", "w": 176, "h": 176,
         "radius": 48},
        {"beat": 7, "name": "the phone the file leaves", "selector": ".b7 .dev", "w": 150, "h": 190, "radius": 34},
        {"beat": 8, "name": "the phone it is tied to", "selector": ".b8 .dev.big", "w": 200, "h": 240, "radius": 40},
        {"beat": 9, "name": "the conversation", "selector": ".b9 .chatcard", "w": 600, "h": 330, "radius": 40},
        {"beat": 10, "name": "the server rack", "selector": ".b10 .rack", "w": 520, "h": 260, "radius": 40},
        {"beat": 11, "name": "the two choices", "selector": ".b11 .tile", "w": 150, "h": 150, "radius": 41},
        {"beat": 12, "name": "the WhatsApp tile", "selector": ".b12 .tile", "w": 200, "h": 200, "radius": 54},
        {"beat": 13, "name": "the Telegram tile", "selector": ".b13 .tile", "w": 170, "h": 170, "radius": 46},
        {"beat": 14, "name": "the pair again", "selector": ".b14 .tile", "w": 180, "h": 180, "radius": 49},
    ]
    json.dump({"note": "one stage object per beat, declared so object_gate can check the numbers against the CSS",
               "objects": objs}, open(os.path.join(HERE, "gates", "objects.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    decls = []
    for k, b in enumerate(beats):
        for role, t in sorted(list(b["roles"].items()) + list(b["leaves"].items()), key=lambda kv: kv[1]):
            entrance = 0.30 if role in b["leaves"] else 0.32
            decls.append({"beat": k + 1, "selector": ".b%d .%s.%s"
                          % (k + 1, "lf" if role in b["leaves"] else "el", role), "kind": role,
                          "t0": round(b["t0"], 3), "trigger": round(t, 3),
                          "trigger_name": "the word that names it", "active_end": round(b["t1"], 3),
                          "motion_start": round(t, 3), "motion_end": round(t + entrance, 3),
                          "prop": "opacity" if (role in b["leaves"] or b.get("reserve")) else "transform",
                          "why": "arrives on its own word: the move is its %.2f s entrance" % entrance,
                          "moves": False})
    json.dump({"note": "every animated element, with the word it waits for: trigger_gate samples each one from the "
                       "beat's start to its trigger and fails if it moves early",
               "new_components": [{"kind": k, "why": w} for k, w in [
                   ("pair", "two app tiles, the chat they both are, and the line that says they differ"),
                   ("count", "a group panel whose member field fills to 200,000"),
                   ("small", "the same panel on WhatsApp, 1024 members"),
                   ("flow", "the members walking out of the small group and into the app"),
                   ("files", "the file each app takes, the same 2 GB on both sides"),
                   ("premium", "the Telegram file doubling under Premium"),
                   ("cloud", "the file leaving the phone and the account opening on any device"),
                   ("linked", "the phone it is tied to, and the device you link to it"),
                   ("encrypt", "a conversation and the seal closing on it"),
                   ("server", "the servers holding the ordinary chats, and the secret chat outside them"),
                   ("fork", "the two choices, each ringed on the clause that names it"),
                   ("egypt", "the everyday people on WhatsApp"),
                   ("tgrows", "the three things Telegram is for"),
                   ("summary", "the two tiles level, with what each one is for")]],
               "film": "film.html", "decls": decls},
              open(os.path.join(HERE, "gates", "motion.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def write_motions(beats):
    """Every motion the film makes, in the table's terms, for engine/motion_sound.py to score."""
    out = []
    for k, b in enumerate(beats):
        items = ([(t, role) for role, t in b["roles"].items()]
                 + [(t, role) for role, t in b["leaves"].items()]
                 + [(t, key) for key, t in b["c"].items()])
        items = items + [(b["push"], "push")]
        for t, key in sorted(items):
            mtype, fam = MOTION_TYPE[key]
            fam = FAMILY_OVERRIDE.get((k + 1, key), fam)
            out.append({"t": round(t, 3), "type": mtype, "family": fam,
                        "label": "beat %d %s" % (k + 1, MOTION_LABEL[key])})
    json.dump({"film": "chat_apps", "motions": out},
              open(os.path.join(HERE, "build", "decl_motions.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return out


def main():
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    words, beat_spans = words_global(tm)
    tm["words"] = words
    tm["beats"] = beat_spans
    # shot 5 is four short shots on real word boundaries, not one 5.58 s slide. The boundaries are the measured word
    # starts, not round numbers: «ومعمارية» 11.14, «إنه» 13.36, «ويتكلم» 14.22, «ويشوف» 15.08, end 16.72.
    _i = 4
    _old = beat_spans[_i]
    _cuts = [(29, 31, 11.14, 13.36), (32, 33, 13.36, 14.22), (34, 34, 14.22, 15.08), (35, 39, 15.08, 16.72)]
    _new = []
    for _fw, _lw, _t0, _t1 in _cuts:
        _new.append({"i": _old["i"], "t0": _t0, "t1": _t1, "first_word": _fw, "last_word": _lw})
    beat_spans = beat_spans[:_i] + _new + beat_spans[_i + 1:]
    # cues and reserves are keyed by beat number: everything after the split moves by three
    globals()["RESERVE"] = {(k + 3 if k > _i + 1 else k): v for k, v in RESERVE.items()}
    globals()["CUES"] = {(k + 3 if k > _i + 1 else k): v for k, v in CUES.items()}
    assert len(beat_spans) == len(KINDS), (len(beat_spans), len(KINDS))
    lines = [ln["text"] for ln in tm["lines"]]

    def word_time(span, w):
        for x in words[span["first_word"]:span["last_word"] + 1]:
            if re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", x["w"]) == w:
                return x["s"]
        raise SystemExit("no word %r in beat %d" % (w, span["i"] + 1))

    beats, roles_all = [], []
    for i, (kind, span) in enumerate(zip(KINDS, beat_spans)):
        html = MARKUP[i]
        roles = {}
        for w in set(re.findall(r'data-w="([^"]+)"', html)):
            t = word_time(span, w)
            html = html.replace('data-w="%s"' % w, 'data-t="%.3f"' % t)
        # a shot may not hold an empty middle: the object enters with its title, never after it. Every «el» is
        # clamped to the beat's first 0.35 s - the Plus/Pro shot held a bare headline for 3.5 s because its card was
        # anchored to a word deep inside the beat.
        def _clamp(m):
            # beat 1 is the thumbnail everywhere he posts it: its object is on screen at t = 0, not at 0.35
            lead = -0.45 if i == 0 else 0.35
            return m.group(0).replace('data-t="%s"' % m.group(2), 'data-t="%.3f"' % min(float(m.group(2)), span["t0"] + lead))
        html = re.sub(r'class="el ([a-z0-9]+)" data-t="([0-9.]+)"', _clamp, html)
        leaves = {}
        for m in re.finditer(r'class="(el|lf) ([a-z0-9]+)" data-t="(-?[0-9.]+)"', html):
            (roles if m.group(1) == "el" else leaves)[m.group(2)] = float(m.group(3))
        cues = {}
        for key, w in CUES.get(i + 1, {}).items():
            cues[key] = round(word_time(span, w), 3)
        beats.append({"t0": span["t0"], "t1": span["t1"], "push": PUSH[i], "fw": span["first_word"], "hl": HEADLINES[i],
                      "html": html, "kind": kind, "reserve": RESERVE.get(i + 1, False), "c": cues, "roles": roles,
                      "leaves": leaves})
        roles_all += [(i + 1, r) for r in roles]

    engine = open(ENGINE, encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", engine, re.S).group(1)
    stage = "\n".join(r for r in re.split(r"(?<=\})\s*", style) if r.strip() and not re.search(r"\.b[1-7]\b", r))

    js = re.search(r"<script>(.*)</script>", engine, re.S).group(1)
    js = js.replace("const W = 0.18;", "const W = 0.30;")
    js = js.replace("""    const w1 = Math.ceil(wrap.scrollWidth);
    wrap.style.width = w1 + "px";""",
"""    let w1 = Math.ceil(wrap.scrollWidth);
    wrap.style.width = w1 + "px";
    for(let k=0;k<10;k++){
      if(wrap.scrollWidth <= w1 + 1) break;
      const f = parseFloat(wrap.style.fontSize), g = parseFloat(wrap.style.gap);
      wrap.style.fontSize = (f*0.95).toFixed(1) + "px";
      wrap.style.gap = (g*0.95).toFixed(1) + "px";
      w1 = Math.ceil(wrap.scrollWidth);
      wrap.style.width = w1 + "px";
    }""")
    js = js.replace("""  const outO = Math.max(0, 1 - ph/0.5);
  const inO  = (prev === i) ? 1 : Math.max(0, (ph - 0.50)/0.50);""",
"""  const outO = (prev === i) ? 1 : (1 - ph);
  const inO  = (prev === i) ? 1 : Math.min(1, ph * 1.7);
  const hlIn = (prev === i) ? 1 : (ph >= 0.62 ? 1 : 0);
  const hlOut = (prev === i) ? 1 : (ph >= 0.62 ? 0 : Math.max(0, 1 - ph / 0.62));""")
    js = js.replace("gi.style.opacity = inO.toFixed(4); ii.style.opacity = inO.toFixed(4);",
                    "gi.style.opacity = hlIn.toFixed(4); ii.style.opacity = inO.toFixed(4);")
    js = js.replace("gp.style.opacity = outO.toFixed(4); ip.style.opacity = outO.toFixed(4);",
                    "gp.style.opacity = hlOut.toFixed(4); ip.style.opacity = outO.toFixed(4);")
    assert "const W = 0.30;" in js and "hlIn" in js

    js = re.sub(r"function buildLayer\(name, i\)\{.*?\n\}\n",
                "function buildLayer(name, i){\n"
                "  const g = document.getElementById(\"g\"+name), inn = document.getElementById(\"in\"+name);\n"
                "  const b = BEATS[i];\n"
                "  g.querySelector(\".l1\").innerHTML = b.hl[0];\n"
                "  g.querySelector(\".l2\").innerHTML = b.hl[1];\n"
                "  inn.innerHTML = b.html;\n"
                "  Array.from(g.querySelectorAll(\".hl\")).forEach((el,k)=>{ el.style.top = (412 + (k ? 113 : 0)) + \"px\"; });\n"
                "  built[name] = i;\n}\n", js, flags=re.S)
    i0 = js.index("function applyAnim(")
    depth, j = 0, js.index("{", i0)
    while j < len(js):
        if js[j] == "{":
            depth += 1
        elif js[j] == "}":
            depth -= 1
            if depth == 0:
                break
        j += 1
    js = js[:i0] + APPLY.strip() + js[j + 1:]
    js = re.sub(r'const ICON_\w+ = ".*?";\n', "", js, flags=re.S)
    assert "ICON_" not in js, "an icon constant survived and is not drawn by this film"
    # caption contrast: future words darker, the current word marked, the pill edged so it separates
    # the owner's caption rule, quoted in docs/STYLE_LOCK.md 3: one wide line of ink with a shadow, no boxes, and
    # NOT word by word. The engine colours the spoken word and greys the rest; both are removed here, so the whole
    # line is #171211 from the frame it arrives on.
    js = js.replace('if(t < st) c = "rgb(201,190,180)";', 'if(t < st) c = "#171211";')
    js = js.replace("    sp.style.color = c;",
                    '    sp.style.color = "#171211";\n    sp.style.boxShadow = "none";')
    # the caption line is centred on the frame and carries a shadow, so it needs no box behind it
    old_wrap = ("position:absolute;top:0;bottom:0;inset-inline-end:${PAD}px;display:flex;align-items:center;"
                "justify-content:flex-end;gap:${GAP}px;opacity:0;font-family:Kufi;font-weight:700;font-size:45px;"
                "line-height:1;color:#171211;white-space:nowrap;")
    new_wrap = ("position:absolute;top:0;bottom:0;left:0;right:0;display:flex;align-items:center;"
                "justify-content:center;gap:${GAP}px;opacity:0;font-family:Kufi;font-weight:700;font-size:45px;"
                "line-height:1;color:#171211;white-space:nowrap;"
                "text-shadow:0 2px 0 rgba(255,252,248,0.95), 0 6px 18px rgba(120,78,48,0.38);")
    assert old_wrap in js, "the caption wrap changed: the no-box caption would not be centred"
    js = js.replace(old_wrap, new_wrap)
    js = js.replace("const MAXPILL = 660, PAD = 41, GAP = 12, FONT = '700 45px Kufi';",
                    "const MAXPILL = 840, PAD = 41, GAP = 12, FONT = '700 45px Kufi';")
    # a word with a trapped join is set in Kufi inside the same line (docs/ARABIC_FONT_TRAPS.md)
    traps = sorted({w for w in (x["w"] for x in words) if TRAP_HAA.search(w) or TRAP_NUN.search(w)})
    js = js.replace('const KUFI_WORDS = new Set(["في","الشات","فيها"]);',
                    "const KUFI_WORDS = new Set(%s);" % json.dumps([re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", t)
                                                                   for t in traps], ensure_ascii=False))
    assert "KUFI_WORDS = new Set(" in js
    js = js + r"""
/* the push: every beat's object grows from 100% to 102% across its own beat, from the beat's push time to its end.
   It is a camera move on the object, not a device drawn beside it. */
(function(){
  const f = window.setTime;
  window.setTime = function(t){
    f(t);
    BEATS.forEach(function(b, k){
      const el = document.querySelector(".b" + (k + 1));
      if(!el) return;
      const p = Math.max(0, Math.min(1, (t - b.push) / Math.max(0.2, b.t1 - b.push)));
      el.style.transformOrigin = "50% 42%";
      el.style.transform = "scale(" + (1 + 0.02*p).toFixed(5) + ")";
    });
  };
})();
"""
    js = re.sub(r"const BEATS = \[.*?\];\nconst WORDS",
                "const BEATS = " + json.dumps(beats, ensure_ascii=False) + ";\nconst WORDS", js, flags=re.S)
    js = re.sub(r"const WORDS = \[.*?\];\nconst CHUNKS_ALL",
                "const WORDS = " + json.dumps([{"w": w["w"], "s": w["s"]} for w in words],
                                              ensure_ascii=False) + ";\nconst CHUNKS_ALL", js, flags=re.S)
    # «no punctuation» is sentence punctuation: a version number's dot belongs to the product's name, so a
    # token with Latin letters is never stripped and never broken into pieces
    js = js.replace('const clean = w.replace(/[\\u060c.,\\u061f!\\u2026:]/g,"");',
                    'const clean = /\\d+\\.\\d+/.test(w) ? w : w.replace(/[\\u060c.,\\u061f!\\u2026:]/g,"");')
    # a run of Latin tokens is ONE span, isolated LTR: an RTL line lays atomic inlines right to left, which is
    # what reversed «mode Voice» and scrambled «والـPlus». Arabic tokens keep one span each.
    # the line is measured once the wrap has its type, and it is never drawn wider than the safe width
    _old = "    const w1 = Math.ceil(wrap.scrollWidth);\n    wrap.style.width = w1 + \"px\";"
    _new = ("    for(let fs=parseFloat(wrap.style.fontSize); fs>=30; fs-=2){ wrap.style.fontSize = fs+\"px\"; "
            "if(wrap.scrollWidth <= 878) break; }\n    const w1 = Math.ceil(wrap.scrollWidth);\n"
            "    wrap.style.width = w1 + \"px\";")
    js = js.replace(_old, _new)
    _i = js.index("const spans = c.w.map")
    _j = js.index("return sp; });", _i) + len("return sp; });")
    js = js[:_i] + (
        "const clean1 = (w)=> /\\d+\\.\\d+/.test(w) ? w : w.replace(/[\\u060c.,\\u061f!\\u2026:]/g,\"\");\n"
        "    const groups = [];\n"
        "    c.w.forEach((w,k)=>{ const lat = /^[A-Za-z]/.test(w) || w.startsWith(\"والـ\");\n"
        "      if(lat && groups.length && groups[groups.length-1].lat) groups[groups.length-1].idx.push(k);\n"
        "      else groups.push({lat:lat, idx:[k]}); });\n"
        "    const spans = groups.map((g)=>{ const sp=document.createElement(\"span\"); sp.style.display=\"inline-block\";\n"
        "      sp.textContent = g.idx.map((k)=>clean1(c.w[k]).replace(/^والـ/,\"\")).join(\" \");\n"
        "      if(g.lat){ sp.setAttribute(\"dir\",\"ltr\"); sp.style.unicodeBidi=\"isolate\"; sp.style.fontFamily=\"DejaVu Sans, sans-serif\"; sp.style.fontWeight=\"700\"; }\n"
        "      if(!g.lat && KUFI_WORDS.has(sp.textContent)){ sp.style.fontFamily = \"Kufi\"; sp.style.fontWeight = \"700\"; }\n"
        "      wrap.appendChild(sp); return sp; });\n"
        "    /* a line with no Arabic word is laid out left to right, or the flex row reverses its Latin runs */\n"
        "    wrap.style.direction = c.w.some((w)=>/[\\u0600-\\u06FF]/.test(w)) ? \"rtl\" : \"ltr\";\n"
        "    /* a caption line is never drawn wider than the safe width: measure it and step the type down */\n"
        "    for(let fs=45; fs>=34; fs-=2){ wrap.style.fontSize = fs+\"px\"; if(wrap.scrollWidth <= 878) break; }") + js[_j:]
    # The caption draws each token as its own atomic inline, and an RTL line lays atomic inlines right to left:
    # a run of Latin tokens therefore came out reversed («mode Voice»). The run is reversed once more here so it
    # reads in the order it was spoken, and «والـPlus» is drawn as «و Plus» inside one token, so the number of
    # tokens - which the drawing code indexes word times by - never changes.
    def _display(ws):
        # one isolation per Latin token: Arabic lines read correctly, and a single Latin word keeps its own
        # direction. A RUN of two Latin words still comes out reversed - that needs the drawing code to map a
        # display string to a time index, which is a change to the caption renderer, not to this string.
        # no isolation characters here: the group builder isolates a whole Latin run, and a token that
        # starts with «والـ» has to stay recognisable as one
        return list(ws)
    js = re.sub(r"const CHUNKS_ALL = (\[.*?\])\.flat\(\);",
                "const CHUNKS_ALL = " + json.dumps([{"first": c["first"], "start": c["start"], "w": _display(c["w"])}
                                                    for c in chunks_for(tm)], ensure_ascii=False) + ";", js, flags=re.S)

    body = engine[engine.index("<body>"):engine.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>chat apps</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
    # the handle sits at the top of the safe box (owner, 12 Dec 2026): read it from the tokens, never the template's 172
    _tokens = json.load(open(os.path.join(HERE, "..", "..", "style.tokens.json"), encoding="utf-8"))
    # the gap under the handle is a token: the headline ink starts safe.handleGap below the handle ink, and the Kufi ink
    # box sits 24 px above the element top, so the element goes 24 px lower than the ink line.
    _hl_ink = int(_tokens["safe"]["y1"]) + 56 + int(_tokens["safe"]["handleGap"])
    out = re.sub(r"\.hl \{ position:absolute; inset-inline-end:209px; top:\d+px;",
                 ".hl { position:absolute; inset-inline-end:209px; top:%dpx;" % (_hl_ink + 24), out)
    out = re.sub(r"#handle \{ position:absolute; left:0; right:0; text-align:right; top:\d+px;",
                 # the Kufi ink box starts 13 px above the element's top edge, so the element sits 13 px lower than the
                 # safe box to put the ink itself on y1 - measured on the rendered frame, not guessed.
                 "#handle { position:absolute; left:0; right:0; text-align:right; top:%dpx;" % (int(_tokens["safe"]["y1"]) + 13),
                 out)
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)
    write_config(beats, lines)
    write_declarations(beats, tm, lines)
    write_gate_decls(beats, tm)
    motions = write_motions(beats)
    print("film.html: %d beats, %d words, %.2f s, %d caption chunks, %d motions, Kufi words %s"
          % (len(beats), len(words), tm["dur"], len(chunks_for(tm)), len(motions), traps))
    for k, b in enumerate(beats):
        print("  beat %d %-9s %6.3f-%6.3f  roles %s  cues %s"
              % (k + 1, b["kind"], b["t0"], b["t1"],
                 ", ".join("%s@%.2f" % (r, t) for r, t in sorted(
                     list(b["roles"].items()) + list(b["leaves"].items()), key=lambda kv: kv[1])),
                 ", ".join("%s@%.2f" % (kk, vv) for kk, vv in b["c"].items())))


if __name__ == "__main__":
    main()


# the gate reads caption_chunks.json, and a stale one made twelve caption offsets look wrong on a film whose
# captions were already correct: the sidecar is written from the same chunk list the film draws.
import json as _json2
_h = (OUT / "film.html").read_text(encoding="utf-8") if 'OUT' in globals() else open("film.html", encoding="utf-8").read()
_i = _h.index("const CHUNKS_ALL = "); _j = _h.index(";\n", _i)
_ch = _json2.loads(_h[_i + len("const CHUNKS_ALL = "):_j])
_json2.dump([{"first": c["first"], "start": c["start"], "text": " ".join(c["w"])} for c in _ch],
            open("caption_chunks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("caption_chunks.json: %d lines" % len(_ch))
