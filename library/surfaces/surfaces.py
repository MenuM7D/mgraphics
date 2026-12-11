#!/usr/bin/env python3
"""Reusable screen surfaces, taken out of the approved trial build.

Five surfaces, each one a thing the frame shows as an object with an inside: a video screen, an app card, a browser
window, an account sheet, and a library row. Every one of them renders **full** - the thumbnail, the name, the size,
the button and the length are arguments, so a surface cannot arrive empty unless the caller passes nothing, which is
the one case this module refuses.

    from surfaces import player, app_card, browser_window, account_sheet, library_rows, CSS
    html = player(title="مقطع من يوتيوب", length="١٢:٤٠", progress=0.38,
                  ad="إعلان قبل الفيديو", skip="تخطّي بعد ٥")

    python3 library/surfaces/surfaces.py --demo /tmp/surfaces_demo.html   # all five on one page

The arrival contract
--------------------
A surface is inserted into the frame complete, and anything that moves inside it carries `data-t` - seconds after
the surface's own arrival. The film's clock turns those into `.on`. Nothing animates a *parent* of a positioned
element: a transform on the wrapper moves the positioned child out of its place (that is exactly how the skip chip
and the "no ads" chip left the thumbnail in the first build). The element animates itself.

Where the forms came from: the six beats of the trial build, approved 2026-12-11. The geometry is the approved
geometry; the copy is not - every string here is an argument.
"""
import argparse
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")

TOKENS = """
.sf { --ink:#171211; --mute:#9A8E85; --paper:#FFFFFF; --wash:#F6F1EC; --line:#EFEAE2;
      --teal:#00A884; --purple:#7C28E4; --deep:#5B16B4; direction:rtl;
      font-family:"Kufi",sans-serif; font-weight:700; color:var(--ink); }
"""

CSS = TOKENS + """
.sf * { box-sizing:border-box; margin:0; padding:0; }
.sf [data-t] { opacity:0; }
.sf [data-t].on { opacity:1; }

/* 1. video screen: header, thumbnail with its title and length, the ad state over it, the progress line */
.sf-player { width:820px; border-radius:40px; background:var(--paper); overflow:hidden; }
.sf-player .hd { height:88px; display:flex; align-items:center; justify-content:space-between; padding:0 34px;
  font-size:26px; color:#6E625A; }
.sf-player .dot { width:16px; height:16px; border-radius:8px; background:var(--teal); }
.sf-player .stage { position:relative; height:430px; overflow:hidden; }
.sf-player .thumb { position:absolute; inset:0;
  background:linear-gradient(140deg,var(--purple) 0%,#3E7BC8 55%,#2FBF9E 100%); }
.sf-player .pl { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; }
.sf-player .pl span { width:104px; height:104px; border-radius:52px; background:rgba(255,255,255,.92);
  display:flex; align-items:center; justify-content:center; }
.sf-player .pl .ic, .sf-player .pl .ic svg { width:46px; height:46px; color:var(--ink); display:block; }
.sf-player .tbar { position:absolute; inset-inline:0; bottom:0; display:flex; align-items:center;
  justify-content:space-between; padding:14px 30px 22px; color:#fff; font-size:24px;
  background:linear-gradient(to top,rgba(10,8,30,.62),rgba(10,8,30,0)); }
.sf-player .ad { position:absolute; inset-inline:0; top:0; height:78px; display:flex; align-items:center;
  justify-content:space-between; padding:0 24px; background:#F2B01E; color:#2A1E00; font-size:24px; }
.sf-player .ad .tag { background:#fff; color:#2A1E00; border-radius:16px; padding:8px 18px; font-size:22px; }
.sf-player .skip { position:absolute; bottom:118px; inset-inline-start:28px; display:flex; align-items:center;
  gap:10px; padding:10px 20px; border-radius:22px; background:rgba(255,255,255,.92); font-size:22px;
  color:#2B2B2B; }
.sf-player .skip .ic, .sf-player .skip .ic svg { width:22px; height:22px; display:block; }
.sf-player .prog { height:8px; background:var(--line); }
.sf-player .prog i { display:block; height:8px; background:var(--teal); }

/* 2. app card: icon, name, size, action */
.sf-app { width:820px; border-radius:40px; background:var(--paper); padding:34px 38px; display:flex;
  align-items:center; gap:26px; }
.sf-app .icon { width:96px; height:96px; border-radius:26px; background:linear-gradient(135deg,var(--purple),var(--deep));
  display:flex; align-items:center; justify-content:center; }
.sf-app .icon .ic, .sf-app .icon .ic svg { width:52px; height:52px; color:#fff; display:block; }
.sf-app .meta { display:flex; flex-direction:column; gap:8px; }
.sf-app .name { font-size:34px; }
.sf-app .sub { font-size:24px; color:var(--mute); }
.sf-app .btn { margin-inline-start:auto; padding:16px 40px; border-radius:28px; background:var(--teal);
  color:#fff; font-size:28px; }

/* 3. browser window: the address, then the file and its size, then the download */
.sf-win { width:820px; border-radius:40px; background:var(--paper); overflow:hidden; }
.sf-win .addr { height:88px; display:flex; align-items:center; gap:16px; padding:0 28px;
  border-bottom:1px solid var(--line); }
.sf-win .lock { width:16px; height:16px; border-radius:8px; background:var(--teal); }
.sf-win .url { flex:1; display:flex; align-items:center; justify-content:space-between; background:var(--wash);
  border-radius:26px; padding:12px 26px; font-size:26px; color:#6E625A; }
.sf-win .url .path { font-family:"Mono",monospace; font-size:23px; color:var(--mute); direction:ltr; }
.sf-win .body { padding:40px 38px 0; display:flex; align-items:center; gap:24px; }
.sf-win .fmeta { display:flex; flex-direction:column; gap:10px; }
.sf-win .fname { font-size:34px; }
.sf-win .fsub { font-size:24px; color:var(--mute); }
.sf-win .dl { margin-inline-start:auto; display:flex; align-items:center; gap:12px; padding:18px 40px;
  border-radius:28px; background:var(--teal); color:#fff; font-size:30px; }
.sf-win .dl .ic, .sf-win .dl .ic svg { width:30px; height:30px; display:block; }
.sf-win .fill { margin:36px 38px 40px; height:14px; border-radius:7px; background:var(--line); overflow:hidden; }
.sf-win .fill i { display:block; height:14px; width:0; background:var(--purple); }
.sf-win .fill.on i { width:var(--to,64%); transition:width 1.1s linear; }

/* 4. account sheet: the account row and the button under it */
.sf-sheet { width:760px; border-radius:44px; background:var(--paper); padding:44px 40px; display:flex;
  flex-direction:column; align-items:center; gap:24px; }
.sf-sheet .title { font-size:34px; }
.sf-sheet .acc { display:flex; align-items:center; gap:16px; padding:16px 30px; border-radius:32px;
  background:var(--wash); }
.sf-sheet .av { width:64px; height:64px; border-radius:32px;
  background:linear-gradient(135deg,var(--purple),var(--teal)); color:#fff; display:flex; align-items:center;
  justify-content:center; font-size:30px; }
.sf-sheet .accm { display:flex; flex-direction:column; gap:6px; }
.sf-sheet .nm { font-size:28px; }
.sf-sheet .sub { font-size:22px; color:var(--mute); }
.sf-sheet .btn { padding:16px 56px; border-radius:30px; background:var(--teal); color:#fff; font-size:30px; }
.sf-sheet .done { display:flex; align-items:center; gap:12px; padding:12px 30px; border-radius:26px;
  background:#E9F7F2; color:#00795F; font-size:26px; }
.sf-sheet .done .ic, .sf-sheet .done .ic svg { width:28px; height:28px; color:var(--teal); display:block; }

/* 5. library: a thumbnail, a name and a length on every row */
.sf-list { width:820px; border-radius:44px; background:var(--paper); padding:24px; display:flex;
  flex-direction:column; gap:16px; }
.sf-list .row { position:relative; height:104px; border-radius:28px; background:var(--wash); display:flex;
  align-items:center; gap:18px; padding:0 24px; overflow:hidden; }
.sf-list .row.on { background:#E9F7F2; }
.sf-list .th { width:64px; height:64px; border-radius:20px; display:flex; align-items:center;
  justify-content:center; background:linear-gradient(135deg,var(--purple),var(--teal)); }
.sf-list .th .ic, .sf-list .th .ic svg { width:30px; height:30px; color:#fff; display:block; }
.sf-list .rm { display:flex; flex-direction:column; gap:6px; }
.sf-list .rn { font-size:28px; line-height:34px; }
.sf-list .rs { font-size:21px; line-height:26px; color:var(--mute); }
/* the progress bar owns the bottom 8 px of the row, so the text block is given a line height it fits in:
   without it the meta line's box ran 5.5 px into the bar on every row that carries a progress value */
.sf-list .row { padding-bottom:10px; }
.sf-list .pb { position:absolute; inset-inline-start:0; bottom:0; height:8px; background:var(--teal);
  width:calc(var(--p,0) * 100%); }
"""


def icon(name, cls="ic"):
    """A vendored Lucide file, inlined. Icons are never drawn: a missing name means adding a library."""
    p = os.path.join(ASSETS, "icons", name + ".svg")
    if not os.path.exists(p):
        raise SystemExit("surfaces: no vendored icon %r in %s" % (name, os.path.join(ASSETS, "icons")))
    svg = open(p, encoding="utf-8").read().strip()
    svg = re.sub(r'<svg([^>]*)>', lambda m: '<svg class="%s"%s>' % (
        cls, re.sub(r'\s(width|height|class)="[^"]*"', "", m.group(1))), svg, count=1)
    return svg


def el(t, html, cls=""):
    """An element that arrives t seconds after its surface: the element animates itself, never its parent."""
    return '<div class="%s" data-t="%.2f">%s</div>' % (cls, t, html)


def player(title, length, progress=0.38, label="فيديو", ad=None, skip=None, grad=None):
    """1. the video screen. `ad` is the strip's text, `skip` the chip's; both sit over a thumbnail that is
    already carrying its title, its length and its play mark."""
    g = grad or "linear-gradient(140deg,#7C28E4 0%,#3E7BC8 55%,#2FBF9E 100%)"
    over = ""
    if ad:
        over += el(0.0, '<div class="tag">إعلان</div><div class="txt">%s</div>' % ad, "ad")
    if skip:
        over += el(0.35, icon("clock") + "<span>%s</span>" % skip, "skip")
    return ('<div class="sf sf-player"><div class="hd"><span>%s</span><span class="dot"></span></div>'
            '<div class="stage"><div class="thumb" style="background:%s"></div>'
            '<div class="pl"><span>%s</span></div>%s'
            '<div class="tbar"><span>%s</span><span>%s</span></div></div>'
            '<div class="prog"><i style="width:%.0f%%"></i></div></div>'
            % (label, g, icon("play"), over, title, length, progress * 100))


def app_card(name, size, button="تثبيت", glyph="arrow-down"):
    """2. the app card: icon, name, size, action."""
    return ('<div class="sf sf-app"><div class="icon">%s</div>'
            '<div class="meta"><div class="name">%s</div><div class="sub">تطبيق · %s</div></div>'
            '<div class="btn">%s</div></div>' % (icon(glyph), name, size, button))


def browser_window(path, name, size, button="نزّل", label="الموقع الرسمي", fill=None):
    """3. the browser window: an address with a path in it, the file and its size, the download."""
    f = "" if fill is None else ('<div class="fill" style="--to:%.0f%%">%s</div>' % (fill * 100, el(0.0, "<i></i>")))
    return ('<div class="sf sf-win"><div class="addr"><span class="lock"></span>'
            '<span class="url"><span>%s</span><span class="path">%s</span></span></div>'
            '<div class="body"><div class="fmeta"><div class="fname">%s</div>'
            '<div class="fsub">ملف التثبيت · %s</div></div>'
            '<div class="dl">%s<span>%s</span></div></div>%s</div>'
            % (label, path, name, size, icon("arrow-down"), button, f))


def account_sheet(title, initial, account, sub, button="متابعة", done="تم"):
    """4. the account sheet: a real account row - avatar, name, which account it is - and the button."""
    return ('<div class="sf sf-sheet"><div class="title">%s</div>'
            '<div class="acc"><span class="av">%s</span><div class="accm"><div class="nm">%s</div>'
            '<div class="sub">%s</div></div></div>'
            '<div class="btn">%s</div>%s</div>'
            % (title, initial, account, sub, button, el(0.0, icon("check") + "<span>%s</span>" % done, "done")))


def library_rows(rows, glyph="file-audio"):
    """5. the library: every row carries a thumbnail, a name, a length and a size.
    rows: [{"name":.., "meta":.., "progress":0..1, "on":bool, "glyph":..}]"""
    if not rows:
        raise SystemExit("surfaces.library_rows: a list surface with no rows is the empty surface the style forbids")
    out = []
    for r in rows:
        on = " on" if r.get("on") else ""
        pb = "" if r.get("progress") is None else ('<i class="pb" style="--p:%.2f"></i>' % r["progress"])
        out.append('<div class="row%s"><span class="th">%s</span><div class="rm"><div class="rn">%s</div>'
                   '<div class="rs">%s</div></div>%s</div>'
                   % (on, icon(r.get("glyph", glyph)), r["name"], r["meta"], pb))
    return '<div class="sf sf-list">%s</div>' % "".join(out)


FACES = """
@font-face { font-family:"Kufi"; src:url("../assets/fonts/NotoKufiArabic-Bold.ttf") format("truetype");
  font-weight:700; font-display:block; }
@font-face { font-family:"Mono"; src:url("../assets/fonts/DejaVuSansMono-Bold.ttf") format("truetype");
  font-weight:700; font-display:block; }
"""


def demo(path):
    body = "".join([
        player("مقطع من يوتيوب", "١٢:٤٠", 0.38, ad="إعلان قبل الفيديو", skip="تخطّي بعد ٥"),
        app_card("تطبيق تجريبي", "٣٢ ميجا"),
        browser_window("/download", "ملف تجريبي", "٣٢ ميجا", fill=0.62),
        account_sheet("سجّل بحسابك", "م", "حسابك على جوجل", "حساب واحد على الجهاز"),
        library_rows([{"name": "فيديو", "meta": "٣:٢٠ · ٢٤ ميجا", "progress": 0.62},
                      {"name": "أغنية", "meta": "٤:٠٥ · ٨ ميجا", "progress": 0.84},
                      {"name": "تشغيل", "meta": "قائمة الانتظار", "on": True, "glyph": "play"}]),
    ])
    page = ('<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>surfaces</title>'
            "<style>%s%s body{background:#FBF3EA;padding:40px;display:flex;flex-direction:column;gap:40px;"
            "align-items:center} .sf [data-t]{opacity:1} .sf-win .fill [data-t] i{width:var(--to)}"
            "</style></head><body>%s</body></html>"
            % (FACES, CSS, body))
    open(path, "w", encoding="utf-8").write(page)
    print("wrote", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", default="/tmp/surfaces_demo.html")
    a = ap.parse_args()
    demo(a.demo)
