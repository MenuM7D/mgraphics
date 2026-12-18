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

KINDS = ["pair", "count", "small", "flow", "files", "premium", "cloud", "linked", "encrypt", "server", "fork",
         "egypt", "tgrows", "summary"]

HEADLINES = [
    ["واتساب وتيليجرام", 'الاتنين <span class="accent">شات</span>'],
    ["تيليجرام", '<span class="accent">200 ألف</span> عضو'],
    ["واتساب", '<span class="accent">1024</span> عضو'],
    ["جروب بآلاف؟", '<span class="accent">تيليجرام</span>'],
    ["الملفات", 'الاتنين <span class="accent">2 جيجا</span>'],
    ["تيليجرام بريميوم", '<span class="accent">4 جيجا</span>'],
    ["تيليجرام", '<span class="accent">كلاود</span>'],
    ["واتساب", 'مربوط <span class="accent">بجهازك</span>'],
    ["واتساب", '<span class="accent">مشفّر</span> من الأول'],
    ["تيليجرام", '<span class="accent">على السيرفر</span>'],
    ["الخصوصية أولوية", '<span class="accent">واتساب</span> أسهل'],
    ["في مصر", 'الناس على <span class="accent">واتساب</span>'],
    ["تيليجرام", 'قنوات <span class="accent">وجروبات</span> وملفات'],
    ["واتساب للناس", 'وتيليجرام <span class="accent">للحاجة الكبيرة</span>'],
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
    # 1  the two of them, both chat, and each one better at something different
    ('<div class="b1">'
     + '<div class="pair">'
     + el("wa", "واتساب", tile("wa", 196), dy="-40")
     + el("tg", "وتيليجرام", tile("tg", 196), dy="-40")
     + '</div>'
     + '<div class="el chat" data-w="شات"><span class="bub a"></span><span class="bub b"></span></div>'
     + '<div class="el div" data-w="مختلفة"><span class="vline"></span></div>'
     + '</div>'),

    # 2  Telegram's group: a field of members that fills, and the number printed under it
    ('<div class="b2">'
     + el("box", "تيليجرام", '<div class="panel">'
          + '<div class="hd"><span class="mk">' + icon("tg", "ic", 50) + '</span><span class="nm">تيليجرام</span>'
          + '<span class="chip g">جروب</span></div>'
          + '<div class="field big"><span class="fill"></span></div>'
          + '<div class="foot"><span class="num">200,000</span><span class="lbl">عضو</span></div>'
          + '</div>', dy="0")
     + '</div>'),

    # 3  the same group on WhatsApp: 1024 members, counted on the screen
    ('<div class="b3">'
     + el("box", "واتساب", '<div class="panel">'
          + '<div class="hd"><span class="mk">' + icon("wa", "ic", 54) + '</span><span class="nm">واتساب</span>'
          + '<span class="chip g">جروب</span></div>'
          + '<div class="field blocks">'
          + '<span class="blk b500" data-w="الجروب"><span class="n">500</span></span>'
          + '<span class="blk b500" data-w="لحد"><span class="n">500</span></span>'
          + '<span class="blk b24" data-w="1024"><span class="n">24</span></span>'
          + '</div>'
          + '<div class="foot"><span class="num">1024</span><span class="lbl">عضو</span></div>'
          + '</div>', dy="0")
     + '</div>'),

    # 4  the answer is a movement: the members walk out of the small group and into the app
    ('<div class="b4">'
     + '<div class="stream">'
     + "".join('<span class="dot" data-sx="%d" data-sy="%d" data-ex="%d" data-ey="%d"></span>' % (sx, sy, ex, ey)
               for sx, sy, ex, ey in [(330, 150, 600, 140), (360, 180, 630, 175), (330, 210, 660, 130),
                                      (370, 240, 610, 200), (340, 270, 650, 185), (380, 300, 680, 215),
                                      (350, 330, 620, 240), (390, 355, 690, 255), (360, 380, 640, 275),
                                      (400, 400, 700, 300), (370, 420, 660, 330)])
     + '</div>'
     + el("small", "يعني", '<div class="mini">' + ("<i></i>" * 36) + '<span class="cap">1024</span></div>', dy="0")
     + el("tg", "جروب", '<div class="bigtile">' + tile("tg", 250) + '<span class="badge">جروب</span></div>',
          dy="0")
     + '</div>'),

    # 5  the files: the same 2 GB on both sides
    ('<div class="b5">'
     + el("tg", "الاتنين", '<div class="col">' + tile("tg", 180) + filechip("2 GB") + '</div>', dy="-34")
     + el("wa", "والملفات", '<div class="col">' + tile("wa", 180) + filechip("2 GB") + '</div>', dy="-34")
     + '</div>'),

    # 6  and with Premium the Telegram file is twice the size
    ('<div class="b6">'
     + el("tg", "بس", '<div class="col">' + tile("tg", 176) + filechip("4 GB", 34)
          + '<span class="chip prem">بريميوم</span></div>', dy="-30")
     + el("wa", "تيليجرام", '<div class="col dim">' + tile("wa", 150) + filechip("2 GB", 26) + '</div>', dy="-30")
     + '</div>'),

    # 7  cloud: the file leaves the phone and the account opens on any device
    ('<div class="b7">'
     + el("cloud", "كلاود", '<div class="cloudrow"><span class="ci">' + icon("cloud", "ic", 44)
          + '</span><span class="t">كلاود</span><span class="chip">تيليجرام</span></div>', dy="34")
     + el("phone", "تيليجرام", '<div class="devrow">'
          + '<div class="dev"><span class="d">' + icon("smartphone", "ic", 34) + '</span><span class="t">موبايل</span></div>'
          + '<div class="dev"><span class="d">' + icon("monitor", "ic", 34) + '</span><span class="t">لابتوب</span></div>'
          + '<div class="dev"><span class="d">' + icon("monitor", "ic", 34) + '</span><span class="t">تابلت</span></div>'
          + '</div>', dy="34")
     + el("lift", "كلاود", '<div class="fly">' + filechip("2 GB", 26) + '</div>', dy="0")
     + el("devs", "جهاز", '<span class="chip anydev">أي جهاز</span>', dy="34")
     + '</div>'),

    # 8  WhatsApp is tied to the phone it is on, plus the devices you link to it
    ('<div class="b8">'
     + el("main", "واتساب", '<div class="dev big"><span class="d">' + icon("smartphone", "ic", 50)
          + '</span><span class="t">جهازك</span><span class="chip">الأساسي</span></div>', dy="0")
     + el("bridge", "مربوط", '<span class="bridge"><i></i></span>', dy="0")
     + el("link", "أجهزة", '<div class="dev"><span class="d">' + icon("monitor", "ic", 34)
          + '</span><span class="t">مرتبط</span></div>', dy="0")
     + '</div>'),

    # 9  encryption: the conversation is sealed where it is
    ('<div class="b9">'
     + el("box", "الخصوصية", '<div class="chatcard">'
          + '<div class="hd"><span class="mk">' + icon("wa", "ic", 42) + '</span><span class="nm">واتساب</span></div>'
          + '<div class="msgs"><span class="m r">تمام</span><span class="m l">وصلت</span></div>'
          + '<div class="seal"><span class="sk">' + icon("lock", "ic", 30) + '</span>'
          + '<span class="t">مشفّر</span></div>'
          + '</div>', dy="0")
     + el("ring", "المحادثات", '<span class="sealring"></span>', dy="0")
     + '</div>'),

    # 10 Telegram keeps the ordinary chats on its servers, and encrypts the secret chats
    ('<div class="b10">'
     + el("box", "تيليجرام", '<div class="rack">'
          + '<div class="hd"><span class="mk">' + icon("server", "ic", 38) + '</span><span class="nm">سيرفر</span></div>'
          + '<div class="slots">'
          + '<span class="slot"><i></i><i></i><i></i></span>'
          + '<span class="slot"><i></i><i></i><i></i></span>'
          + '<span class="slot secret"><i></i><i></i></span>'
          + '</div></div>', dy="0")
     + '<div class="chips">'
     + el("sec", "السيكرت", '<div class="secchip">' + icon("lock", "ic", 26) + '<span class="t">سيكرت شات</span></div>',
          dy="20")
     + el("call", "والمكالمات", '<span class="chip call">مكالمات مشفّرة</span>', dy="20")
     + '</div>'
     + '</div>'),

    # 11 the fork: privacy first means WhatsApp, a secret chat means Telegram
    ('<div class="b11">'
     + el("wa", "الخصوصية", '<div class="choice"><span class="ring a"></span>' + tile("wa", 160)
          + '<span class="cl">أسهل</span></div>', dy="0")
     + el("tg", "فلو", '<div class="choice"><span class="ring b"></span>' + tile("tg", 160)
          + '<span class="cl">سيكرت شات</span></div>', dy="0")
     + '</div>'),

    # 12 in Egypt the people you talk to every day are on WhatsApp
    ('<div class="b12">'
     + el("wa", "وفي", tile("wa", 190), dy="-30")
     + el("ppl", "الناس", '<div class="ppl">'
          + "".join('<span class="av">%s</span>' % ch for ch in ["أ", "م", "س", "ن", "ر"])
          + '</div>', dy="30")
     + el("day", "يوم", '<span class="chip">كل يوم</span>', dy="30")
     + '</div>'),

    # 13 Telegram is the one for channels, big groups and files
    ('<div class="b13">'
     + el("tg", "وتيليجرام", tile("tg", 176), dy="-24")
     + el("rows", "للقنوات", '<div class="rows">'
          + '<div class="row"><span class="ri">' + icon("megaphone", "ic", 28) + '</span><span class="t">قنوات</span></div>'
          + '<div class="row"><span class="ri">' + icon("users", "ic", 28) + '</span><span class="t">جروبات كبيرة</span></div>'
          + '<div class="row"><span class="ri">' + icon("folder", "ic", 28) + '</span><span class="t">ملفات</span></div>'
          + '</div>', dy="24")
     + '</div>'),

    # 14 the summary: WhatsApp for the people, Telegram for the big thing
    ('<div class="b14">'
     + el("pair", "الخلاصة", '<div class="pair">' + tile("wa", 180) + tile("tg", 180) + '</div>', dy="-20")
     + '<div class="chips">'
     + el("c1", "واتساب", '<span class="chip c1">للناس</span>', dy="26")
     + el("c2", "وتيليجرام", '<span class="chip c2">للحاجة الكبيرة</span>', dy="26")
     + '</div></div>'),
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
/* the film's accent: the top strip's dash, the accent word and every highlight read from here */
html, body { --accent: #7C28E4; }
.hl .accent { color:#7C28E4; }
.el { opacity:0; }
.lf { opacity:0; }

/* the caption is one wide line on the ground with a shadow, not a box */
#capwrap { top:1372px; height:97px; }
#pill { width:1080px !important; background:transparent !important; box-shadow:none !important; border:0 !important;
  border-radius:0 !important; overflow:visible !important; }

/* shared parts: the app tile, the card, the file chip, the labels */
.tile { background:#FEFBFA; display:flex; flex-direction:column; align-items:center; justify-content:center; gap:8px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.tile .mk { display:flex; align-items:center; justify-content:center; }
.tile .mk svg { display:block; }
.tile .nm { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#3B322B; }
.card, .panel, .chatcard, .rack { background:#FEFBFA; border-radius:40px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), 0 4px 14px rgba(120,78,48,0.06), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.chip { font-family:"Kufi",sans-serif; font-weight:700; font-size:24px; color:#3B322B; background:#F1E9E0;
  padding:8px 18px; border-radius:18px; display:inline-block; }
.num { font-family:"Mono",monospace; font-weight:700; font-size:46px; color:#171211; direction:ltr; }
.lbl { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#6E625A; }
.ic { color:#3B322B; }
.file { display:flex; align-items:center; gap:10px; background:#F7F0E7; border-radius:20px; padding:10px 18px;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.05); }
.file .fi { display:flex; color:#6E625A; }
.file .sz { font-family:"Mono",monospace; font-weight:700; font-size:26px; color:#171211; direction:ltr; }

/* the band: every beat's object is centred on the frame, between the headline and the caption */
.b1, .b2, .b3, .b4, .b5, .b6, .b7, .b8, .b9, .b10, .b11, .b12, .b13, .b14 {
  position:absolute; left:0; right:0; top:790px; height:400px; display:flex; align-items:center;
  justify-content:center; }

/* 1  the two marks, the chat they both are, and the line that says they differ */
.b1 { flex-direction:column; gap:18px; }
.b1 .pair { display:flex; align-items:center; gap:44px; }
.b1 .chat { display:flex; gap:18px; align-items:flex-end; }
.b1 .bub { display:block; width:112px; height:56px; border-radius:24px 24px 24px 8px; background:#D9C4A8;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.16), 0 12px 26px rgba(120,78,48,0.16); }
.b1 .bub.b { width:146px; border-radius:24px 24px 8px 24px; }
.b1 .div { display:flex; align-items:center; justify-content:center; height:12px; }
.b1 .vline { display:block; width:240px; height:5px; border-radius:3px; background:#7C28E4; }

/* 2 and 3  one panel per app: the group, its member field, its number */
.panel { width:660px; height:380px; padding:26px 30px; display:flex; flex-direction:column; gap:16px; }
.panel .hd { display:flex; align-items:center; gap:14px; height:54px; }
.panel .hd .mk { display:flex; }
.panel .hd .nm { font-family:"Cairo",sans-serif; font-weight:900; font-size:34px; color:#171211; }
.panel .hd .chip.g { margin-inline-start:auto; }
.panel .field { position:relative; height:196px; border-radius:24px; background:#F7F0E7; overflow:hidden; }
.panel .fill { position:absolute; inset:0; display:block;
  background-image:radial-gradient(circle at 3px 3px, rgba(124,40,228,0.55) 2.1px, transparent 2.2px);
  background-size:11px 11px; background-position:4px 4px; }
.panel .field.blocks { display:flex; align-items:center; justify-content:center; gap:20px; }
.panel .blk { position:relative; display:block;
  background-image:radial-gradient(circle at 2.5px 2.5px, rgba(124,40,228,0.55) 1.9px, transparent 2px);
  background-size:6px 6px; background-position:0 0; }
.panel .blk.b500 { width:150px; height:120px; }
.panel .blk.b24 { width:36px; height:24px; }
.panel .blk .n { position:absolute; left:0; right:0; bottom:-30px; text-align:center; font-family:"Mono",monospace;
  font-weight:700; font-size:20px; color:#8A7C70; direction:ltr; }
.panel .foot { display:flex; align-items:baseline; gap:12px; height:56px; }

/* 4  the members walk out of the small group and into the app */
.b4 { gap:120px; }
.b4 .stream { position:absolute; left:0; top:0; right:0; bottom:0; }
.b4 .dot { position:absolute; width:18px; height:18px; border-radius:9px; background:rgba(124,40,228,0.6);
  opacity:0; }
.b4 .mini { position:relative; width:200px; height:200px; border-radius:26px; background:#FEFBFA; padding:12px;
  display:grid; grid-template-columns:repeat(6,1fr); grid-template-rows:repeat(6,1fr); gap:3px;
  box-shadow:0 22px 52px rgba(120,78,48,0.13), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b4 .mini i { background:rgba(124,40,228,0.5); border-radius:2px; }
.b4 .mini .cap { position:absolute; left:0; right:0; bottom:-46px; text-align:center;
  font-family:"Mono",monospace; font-weight:700; font-size:30px; color:#6E625A; }
.b4 .bigtile { position:relative; }
.b4 .badge { position:absolute; right:-16px; top:-12px; font-family:"Kufi",sans-serif; font-weight:700; font-size:24px;
  color:#fff; background:#7C28E4; padding:8px 18px; border-radius:18px; opacity:0; }

/* 5 and 6  the file each app takes, and the one that doubles */
.b5, .b6 { gap:70px; }
.b5 .col, .b6 .col { display:flex; flex-direction:column; align-items:center; gap:18px; }
.b6 .col.dim { opacity:0.5; }
.file.grow { box-shadow:inset 0 0 0 2px rgba(124,40,228,0.45); background:#FBF5FF; }
.chip.prem { background:#7C28E4; color:#fff; }

/* 7  cloud: the file leaves the phone, the account opens on any device */
.b7 { flex-direction:column; gap:30px; }
.b7 .cloudrow { display:flex; align-items:center; gap:14px; background:#FEFBFA; border-radius:26px; padding:16px 24px;
  box-shadow:0 22px 52px rgba(120,78,48,0.13), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b7 .cloudrow .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:30px; color:#171211; }
.b7 .devrow { display:flex; align-items:center; gap:18px; }
.b7 .dev { width:130px; height:150px; border-radius:30px; background:#FEFBFA; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:10px;
  box-shadow:0 22px 52px rgba(120,78,48,0.13), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b7 .dev .d { display:flex; color:#3B322B; }
.b7 .dev .t, .b8 .dev .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:24px; color:#6E625A; }
.b7 .fly { position:absolute; left:50%; margin-left:-70px; top:330px; }
.b7 .chip.anydev { position:absolute; left:50%; margin-left:-56px; bottom:-6px; }

/* 8  the phone it is tied to, and the device you link */
.b8 { gap:28px; }
.b8 .dev.big { width:230px; height:280px; border-radius:40px; background:#FEFBFA; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:10px;
  box-shadow:0 26px 64px rgba(120,78,48,0.13), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b8 .dev.big .d { display:flex; color:#3B322B; }
.b8 .dev.big .t { font-family:"Cairo",sans-serif; font-weight:900; font-size:30px; color:#171211; }
.b8 .dev { width:190px; height:210px; border-radius:32px; background:#FEFBFA; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:10px;
  box-shadow:0 22px 52px rgba(120,78,48,0.13), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b8 .dev .d { display:flex; color:#3B322B; }
.b8 .bridge { display:block; width:210px; height:6px; border-radius:3px; background:rgba(124,40,228,0.5);
  transform-origin:100% 50%; }

/* 9  the conversation, and the seal that closes on it */
.b9 { flex-direction:column; gap:0; }
.chatcard { position:relative; width:620px; height:340px; padding:24px 28px; display:flex; flex-direction:column;
  gap:14px; }
.chatcard .hd { display:flex; align-items:center; gap:12px; }
.chatcard .hd .nm { font-family:"Cairo",sans-serif; font-weight:900; font-size:30px; color:#171211; }
.chatcard .msgs { display:flex; flex-direction:column; gap:10px; }
.chatcard .m { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#3B322B; background:#EFE3D4;
  padding:12px 20px; border-radius:20px; max-width:320px;
  box-shadow:inset 0 0 0 2px rgba(24,30,20,0.10), 0 8px 20px rgba(120,78,48,0.08); }
.chatcard .m.r { align-self:flex-start; border-start-start-radius:6px; }
.chatcard .m.l { align-self:flex-end; border-start-end-radius:6px; }
.chatcard .seal { display:flex; align-items:center; gap:14px; align-self:flex-start; margin-top:auto;
  background:#FBF5FF; border-radius:22px; padding:10px 18px; box-shadow:inset 0 0 0 2px rgba(124,40,228,0.45); }
.chatcard .seal .sk { display:flex; align-items:center; justify-content:center; width:44px; height:44px;
  border-radius:22px; background:#7C28E4; }
.chatcard .seal .sk .ic { color:#fff; }
.chatcard .seal .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#7C28E4; }
.b9 .sealring { position:absolute; left:50%; margin-left:-340px; top:14px; width:680px; height:352px;
  border-radius:40px; display:block; box-shadow:0 0 0 4px rgba(124,40,228,0.35); opacity:0; }

/* 10 the servers, and the one chat that is not kept there */
.b10 { flex-direction:column; gap:26px; }
.b10 .chips { display:flex; align-items:center; gap:20px; }
.rack { width:560px; height:260px; padding:20px 24px; display:flex; flex-direction:column; gap:16px; }
.rack .hd { display:flex; align-items:center; gap:12px; }
.rack .hd .nm { font-family:"Cairo",sans-serif; font-weight:900; font-size:30px; color:#171211; }
.rack .slots { display:flex; flex-direction:column; gap:12px; }
.rack .slot { display:flex; align-items:center; gap:10px; height:52px; border-radius:16px; background:#F7F0E7;
  padding:0 14px; }
.rack .slot i { display:block; height:16px; border-radius:8px; background:rgba(110,98,90,0.35); flex:1; }
.rack .slot.secret { background:#FBF5FF; box-shadow:inset 0 0 0 2px rgba(124,40,228,0.45); }
.rack .slot.secret i { background:rgba(124,40,228,0.45); }
.b10 .secchip { display:flex; align-items:center; gap:10px; background:#7C28E4; color:#fff; border-radius:22px;
  padding:12px 20px; }
.b10 .secchip .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:24px; }
.b10 .secchip .ic { color:#fff; }

/* 11 the fork: one answer for privacy, one for a secret chat */
.b11 { gap:80px; }
.b11 .choice { position:relative; display:flex; flex-direction:column; align-items:center; gap:14px; }
.b11 .cl { font-family:"Kufi",sans-serif; font-weight:700; font-size:26px; color:#6E625A; }
.b11 .ring { position:absolute; left:-24px; top:-24px; width:208px; height:224px; border-radius:56px; display:block;
  box-shadow:0 0 0 4px rgba(124,40,228,0.55); opacity:0; }

/* 12 the people you talk to every day */
.b12 { flex-direction:column; gap:22px; }
.b12 .ppl { display:flex; align-items:center; }
.b12 .av { width:78px; height:78px; border-radius:39px; background:#F7F0E7; margin-inline-start:-16px;
  display:flex; align-items:center; justify-content:center; font-family:"Cairo",sans-serif; font-weight:900;
  font-size:30px; color:#3B322B; box-shadow:inset 0 0 0 2px rgba(24,30,20,0.06), 0 0 0 4px #FEFAF4; opacity:0; }
.b12 .av:first-child { margin-inline-start:0; }

/* 13 the three things Telegram is for */
.b13 { gap:56px; }
.b13 .rows { display:flex; flex-direction:column; gap:14px; }
.b13 .row { display:flex; align-items:center; gap:16px; width:360px; height:74px; border-radius:22px;
  background:#FEFBFA; padding:0 22px; box-shadow:0 18px 44px rgba(120,78,48,0.10), inset 0 0 0 1.5px rgba(120,78,48,0.05); }
.b13 .row .ri { display:flex; color:#7C28E4; }
.b13 .row .t { font-family:"Kufi",sans-serif; font-weight:700; font-size:28px; color:#3B322B; }

/* 14 the two of them, with what each one is for */
.b14 { flex-direction:column; gap:22px; }
.b14 .pair { display:flex; align-items:center; gap:60px; }
.b14 .chips { display:flex; align-items:center; gap:20px; }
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
CUES = {
    1: {"split": "مختلفة"},
    2: {"wave": "نبدأ"},
    3: {"wave": "واتساب"},
    4: {"walk": "بآلاف", "answer": "تيليجرام"},
    5: {},
    6: {"double": "4", "premium": "البريميوم"},
    7: {"lift": "كلاود"},
    8: {"tie": "مربوط"},
    9: {"seal": "مشفّر", "all": "المحادثات"},
    10: {"secret": "السيكرت"},
    11: {"pickwa": "أسهل", "picktg": "عنده"},
    12: {},
    13: {},
    14: {"level": "الخلاصة"},
}
# a beat whose object has absolutely positioned children fades rather than drops: a transform on the wrapper would make
# it the containing block for them and move the object's own parts to the wrong corner
RESERVE = {1: False, 2: True, 3: True, 4: True, 5: False, 6: False, 7: True, 8: False, 9: True, 10: True, 11: True,
           12: False, 13: False, 14: False}
# where each beat's push starts: the beat's own camera move, 100% to 102% across the rest of the beat
PUSH = [0.55, 5.35, 9.90, 12.95, 15.55, 19.30, 22.70, 27.85, 32.05, 36.10, 41.95, 48.20, 51.55, 54.50]

# what each motion of the film IS: the type the table knows, and the family this film names for it
MOTION_TYPE = {
    "wa": ("appears", "whoosh"), "tg": ("appears", "whoosh"), "chat": ("appears", "swish"),
    "div": ("moves", "tick"), "box": ("appears", "tail"), "small": ("appears", "knock"),
    "prem": ("state_swap", "impact"), "phone": ("appears", "tail"), "lift": ("moves", "whoosh"),
    "cloud": ("appears", "swish"), "devs": ("appears", "swish"), "main": ("appears", "tail"),
    "bridge": ("moves", "whoosh"), "link": ("appears", "knock"), "seal": ("state_swap", "impact"),
    "sec": ("state_swap", "impact"), "call": ("text_change", "tick"), "ppl": ("appears", "swish"),
    "ring": ("state_swap", "subdrop"),
    "day": ("text_change", "tick"), "rows": ("appears", "tail"), "pair": ("appears", "whoosh"),
    "c1": ("text_change", "tick"), "c2": ("text_change", "tick"), "split": ("moves", "tick"),
    "wave": ("moves", "whoosh"), "walk": ("moves", "whoosh"), "answer": ("state_swap", "impact"),
    "double": ("moves", "knock"), "premium": ("state_swap", "impact"), "all": ("state_swap", "subdrop"),
    "secret": ("state_swap", "impact"), "pickwa": ("state_swap", "knock"), "picktg": ("state_swap", "knock"),
    "level": ("moves", "knock"), "tie": ("moves", "whoosh"), "push": ("camera_push", "tail"),
}
FAMILY_OVERRIDE = {}

MOTION_LABEL = {
    "wa": "the WhatsApp tile", "tg": "the Telegram tile", "chat": "the chat bubbles both apps are",
    "div": "the line that says they differ", "box": "the beat's own panel", "small": "the small group",
    "prem": "the Premium chip", "phone": "the devices", "lift": "the file lifting off the phone",
    "cloud": "the cloud row", "devs": "the any-device chip", "main": "the phone it is tied to",
    "bridge": "the link between the two devices", "link": "the linked device", "seal": "the seal landing",
    "sec": "the secret chat chip", "call": "the calls chip", "ppl": "the people",
    "ring": "the ring round the conversation",
    "day": "the everyday chip", "rows": "the three rows", "pair": "both tiles", "c1": "the WhatsApp label",
    "c2": "the Telegram label", "split": "the tiles opening apart", "wave": "the members filling the field",
    "walk": "the members walking in", "answer": "the answer badge", "double": "the file doubling",
    "premium": "the Premium chip landing", "all": "the ring round the conversation",
    "secret": "the secret chat chip", "pickwa": "the ring on WhatsApp", "picktg": "the ring on Telegram",
    "level": "the two tiles coming level", "tie": "the link drawing",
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
        cut = None
        for k in range(start, len(words) - 1):
            if words[k]["e"] <= s and words[k + 1]["s"] >= e:
                cut = k + 1
                break
        if cut is None or cut <= start:
            continue
        lines.append((start, cut))
        start = cut
    lines.append((start, len(words)))
    out = []
    for a, b in lines:
        n = b - a
        parts = 1 if n <= 6 else 2 if n <= 11 else 3
        k, per = a, -(-n // parts)
        while k < b:
            j = min(b, k + per)
            out.append({"first": k, "start": words[k]["s"], "w": [w["w"] for w in words[k:j]]})
            k = j
    return out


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
        leaves = {}
        for m in re.finditer(r'class="(el|lf) ([a-z0-9]+)" data-t="([0-9.]+)"', html):
            (roles if m.group(1) == "el" else leaves)[m.group(2)] = float(m.group(3))
        cues = {}
        for key, w in CUES.get(i + 1, {}).items():
            cues[key] = round(word_time(span, w), 3)
        beats.append({"t0": span["t0"], "t1": span["t1"], "push": PUSH[i], "fw": span["first_word"], "hl": HEADLINES[i],
                      "html": html, "kind": kind, "reserve": RESERVE[i + 1], "c": cues, "roles": roles,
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
    js = js.replace('if(t < st) c = "rgb(201,190,180)";', 'if(t < st) c = "rgb(96,92,88)";')
    js = js.replace("    sp.style.color = c;",
                    '    sp.style.color = c;\n    sp.style.boxShadow = (gi === cur) ? "inset 0 -0.17em 0 rgba(124,40,228,.55)" : "none";')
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
                    "const MAXPILL = 940, PAD = 41, GAP = 12, FONT = '700 45px Kufi';")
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
    js = re.sub(r"const CHUNKS_ALL = (\[.*?\])\.flat\(\);",
                "const CHUNKS_ALL = " + json.dumps(chunks_for(tm), ensure_ascii=False) + ";", js, flags=re.S)

    body = engine[engine.index("<body>"):engine.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>chat apps</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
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
