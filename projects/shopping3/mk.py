#!/usr/bin/env python3
"""Build film.html for the shopping film: four beats, three marketplaces, 20 seconds.

The world is a shopping guide rather than a product page: one panel per idea, the mark of the platform being talked
about at the top of it, and the content underneath arriving on the word that names it. The marks are real and come
from the brands' own vectors; nothing else is a real image, because nothing else is a thing the viewer recognises.

    python3 timing.py voice.wav     # writes timing.json and env.json
    python3 mk.py                   # writes film.html from that timing
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.join(ROOT, "projects", "reel_ref_clone", "film12.html")
ICONS = os.path.join(HERE, "assets", "icons")

KINDS = ["three", "amazon", "olx", "alibaba"]

HEADLINES = [
    ["لو عايز تشتري", 'منتجات <span class="accent">بجد</span>'],
    ["أمازون", 'فيها <span class="accent">كل حاجة</span>'],
    ["OLX", 'مستعمل <span class="accent">وجديد</span>'],
    ["Alibaba", '<span class="accent">دارك ويب</span> المتاجر'],
]


def icon(name, cls="ic"):
    s = open(os.path.join(ICONS, "%s.svg" % name), encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<(title|desc|metadata)\b.*?</\1>", "", s, flags=re.S | re.I)   # editor layers are not names the film shows
    m = re.search(r"<svg\b[^>]*>", s)
    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0)).replace("<svg", '<svg class="%s"' % cls, 1)
    return re.sub(r"\s+", " ", s[:m.start()] + tag + s[m.end():]).strip()


def el(word, inner, cls=""):
    """an element that arrives on a word: mk.py replaces data-w with the word's measured time"""
    return '<div class="el %s" data-w="%s">%s</div>' % (cls, word, inner)


CHIPS = ["كتب", "موبايلات", "أجهزة", "ملابس", "ألعاب", "مطبخ", "رياضة", "أدوات"]

MARKUP = [
    # 1  the three of them, named at once: the film's whole promise in one panel
    ('<div class="b1"><div class="panel">'
     + el("عندك", '<span class="prow"><span class="mk" style="--w:152px">' + icon("amazon") + '</span>'
                  '<span class="role">كل حاجة</span></span>', "prow")
     + el("تلات", '<span class="prow"><span class="mk" style="--w:112px">' + icon("olx") + '</span>'
                  '<span class="role">مستعمل وجديد</span></span>', "prow")
     + el("منصات", '<span class="prow"><span class="mk" style="--w:206px">' + icon("alibaba") + '</span>'
                   '<span class="role">بالجملة</span></span>', "prow")
     + el("بيهم", '<span class="cnt"><b>3</b><i>منصات</i></span>', "cntw") +
     '</div></div>'),

    # 2  the shelves that do not end: the grid is cut by the panel edge on purpose
    ('<div class="b2"><div class="panel">'
     + el("أمازون", '<span class="brand">' + icon("amazon") + '</span>', "brand")
     + el("هتلاقي", '<span class="grid">'
                   + "".join('<span class="chip">%s</span>' % c for c in CHIPS)
                   + '<span class="chip q">غيرها</span>'
                   '</span>', "shelf") + '<span class="fade"></span>' +
     '</div></div>'),

    # 3  one phone, two states, one accent line between them
    ('<div class="b3"><div class="panel">'
     + el("OLX", '<span class="brand">' + icon("olx") + '</span>', "brand")
     + '<span class="pair">'
     + el("مستعمل", '<span class="side used"><span class="tag">مستعمل</span><span class="ttl">آيفون 13</span>'
                   '<span class="pr">8500<i>ج.م</i></span><span class="sub">حالة زي الجديدة</span></span>', "used")
     + '<span class="div"></span>'
     + el("وجديد", '<span class="side new"><span class="tag">جديد</span><span class="ttl">آيفون 13</span>'
                  '<span class="pr">21000<i>ج.م</i></span><span class="sub">ضمان سنة</span>'
                  '</span>', "new")
     + '</span>'
     + el("فيها", '<span class="foot">نفس الموبايل سعرين</span>', "foot") +
     '</div></div>'),

    # 4  the wholesale ladder: the price falls as the quantity climbs
    ('<div class="b4"><div class="panel">'
     + el("Alibaba", '<span class="brand"><span class="tile">' + icon("alibaba") + '</span></span>', "brand")
     + el("المتاجر", '<span class="tiers">'
                    '<span class="tier"><span class="q">قطعة واحدة</span>'
                    '<span class="p">120<i>ج.م</i></span></span>'
                    '<span class="tier"><span class="q">100 قطعة</span>'
                    '<span class="p">74<i>ج.م</i></span></span>'
                    '<span class="tier last"><span class="q">1000 قطعة</span>'
                    '<span class="p">58<i>ج.م</i></span></span>'
                    '</span>', "tiers")
     + el("ومتتوقعهاش", '<span class="foot">بالجملة والسعر بينزل بالكمية</span>', "foot") +
     '</div></div>'),
]

SUBJECTS_ALL = [
    {"name": "Amazon", "kind": "LOGO", "file": "assets/icons/amazon.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/a/a9/Amazon_logo.svg",
     "licence": "trademark, shown as the mark itself", "date": "2026-12-12"},
    {"name": "OLX", "kind": "LOGO", "file": "assets/icons/olx.svg",
     "source": "https://www.olxgroup.com/",
     "licence": "trademark, shown as the mark itself", "date": "2026-12-12"},
    {"name": "Alibaba", "kind": "LOGO", "file": "assets/icons/alibaba.svg",
     "source": "https://upload.wikimedia.org/wikipedia/commons/4/41/Alibaba_en_logo.svg",
     "licence": "trademark, shown as the mark itself", "date": "2026-12-12"},
]

CSS = """
/* the film's accent: the top strip, the accent words and the divider all read from here */
html, body { --accent: #2F5BEA; }
.b1, .b2, .b3, .b4 { position:absolute; inset:0; display:flex; align-items:center; justify-content:center;
  padding-top:30px; }   /* clearance for the push: the object grows 2% and must not reach the headline */
.hl .accent { color:#2F5BEA; }
.el { opacity:0; }
.panel { position:relative; width:880px; border-radius:52px; background:#FFFFFF; overflow:hidden;
  box-shadow:0 34px 80px rgba(120,78,48,.16), 0 2px 6px rgba(120,78,48,.06); border:1px solid rgba(24,30,20,.06); }
/* four beats, four stage objects: a stack of free bars, a wide tray, a pair that has come apart, a tall ledger.
   The object is the beat's own thing - it is not one card with the content swapped inside it. */

/* 1  the three of them */
.b1 .panel { width:auto; background:transparent; box-shadow:none; border:0; padding:0; overflow:visible;
  display:flex; flex-direction:column; align-items:center; gap:16px; }
.b1 .prow { position:relative; display:flex; align-items:center; gap:26px; height:152px; width:820px; padding:0 32px;
  border-radius:44px; background:#FFFFFF; box-shadow:0 20px 44px rgba(120,78,48,.13), 0 2px 6px rgba(120,78,48,.05); }
.b1 .mk { width:206px; height:104px; flex:0 0 auto; display:flex; align-items:center; justify-content:flex-start; }
.b1 .mk svg { display:block; width:var(--w); height:auto; }
.b1 .nm { font-family:"Cairo",sans-serif; font-weight:900; font-size:42px; color:#171211; direction:ltr; }
.b1 .role { font-family:"Kufi",sans-serif; font-weight:700; font-size:34px; color:#3B322B; }
.b1 .cntw { display:flex; justify-content:center; margin-top:20px; }
.b1 .cnt { display:flex; align-items:baseline; gap:12px; padding:8px 28px; border-radius:28px; background:#EAF0FF; }
.b1 .cnt b { font-family:"Cairo",sans-serif; font-weight:900; font-size:46px; line-height:1.15; color:#1F3FB0; }
.b1 .cnt i { font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:26px; color:#1F3FB0; }

/* 2  the shelves that do not end */
.b2 .panel { width:948px; border-radius:28px; padding:34px 34px 0; }
.b2 .brand { display:flex; justify-content:center; padding:2px 0 26px; }
.b2 .brand svg { width:292px; height:auto; display:block; }
.b2 .grid { display:grid; grid-template-columns:repeat(3,1fr); gap:14px; height:auto; }
.b2 .chip { height:96px; border-radius:26px; background:#FFFFFF; border:1.5px solid rgba(24,30,20,.22);
  display:flex; align-items:center; justify-content:center; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:28px; color:#2A2320; }
.b2 .chip.q { color:#FFFFFF; background:#2F5BEA; border-color:#2F5BEA; }
.b2 .fade { display:none; }

/* 3  one phone, two states */
.b3 .panel { width:auto; background:transparent; box-shadow:none; border:0; padding:0; overflow:visible; }
.b3 .brand { background:#FFFFFF; border-radius:40px; padding:16px 40px 12px; box-shadow:0 16px 36px rgba(120,78,48,.10); }
.b3 .brand { display:flex; justify-content:center; padding-bottom:20px; }
.b3 .brand svg { width:186px; height:auto; display:block; }
.b3 .pair { position:relative; display:flex; align-items:stretch; }
.b3 .side { flex:1 1 0; padding:28px 26px; border-radius:44px; background:#FFFFFF;
  box-shadow:0 22px 48px rgba(120,78,48,.13), 0 2px 6px rgba(120,78,48,.05);
  display:flex; flex-direction:column; gap:6px; }
.b3 .side.new { background:#F3F7FF; }
.b3 .tag { font-family:"Kufi",sans-serif; font-weight:700; font-size:25px; color:#6E625A; }
.b3 .side.new .tag { color:#2F5BEA; }
.b3 .ttl { font-family:"Cairo",sans-serif; font-weight:900; font-size:31px; color:#171211; direction:rtl; }
.b3 .pr { font-family:"Cairo",sans-serif; font-weight:900; font-size:54px; line-height:1.1; color:#171211;
  font-variant-numeric:tabular-nums; display:flex; align-items:baseline; gap:8px; }
.b3 .pr i, .b4 .p i { font-family:"Kufi",sans-serif; font-style:normal; font-weight:700; font-size:27px; opacity:1; }
.b3 .sub { font-family:"Kufi",sans-serif; font-weight:700; font-size:23px; color:#6B5F55; }
.b3 .div { width:6px; border-radius:3px; background:var(--accent); margin:0 14px; }
.b3 .foot { display:block; text-align:center; margin-top:22px; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:27px; color:#4A4038; }

/* 4  the wholesale ladder */
.b4 .panel { width:700px; border-radius:64px; background:#16161A; padding:34px 30px 38px; margin-top:56px;
  border-color:rgba(255,255,255,.06); }
.b4 .brand { display:flex; justify-content:center; padding-bottom:22px; }
.b4 .brand .tile { width:306px; height:112px; border-radius:32px; background:#FFFFFF;
  display:flex; align-items:center; justify-content:center; }
.b4 .brand svg { width:228px; height:auto; display:block; }
.b4 .tiers { display:flex; flex-direction:column; gap:10px; }
.b4 .tier { display:flex; align-items:center; gap:16px; height:104px; border-radius:28px; background:#202027;
  padding:0 28px; }
.b4 .tier .q { font-family:"Kufi",sans-serif; font-weight:700; font-size:28px; color:#C6C1BA; }
.b4 .tier .u { font-family:"Kufi",sans-serif; font-weight:700; font-size:22px; color:#7E7A75; }
.b4 .tier .p { margin-inline-start:auto; font-family:"Cairo",sans-serif; font-weight:900; font-size:48px;
  color:#FFFFFF; font-variant-numeric:tabular-nums; display:flex; align-items:baseline; gap:6px; }
.b4 .tier.last { background:#2B1E18; box-shadow:inset 0 0 0 2px rgba(255,90,0,.45); }
.b4 .tier.last .p { color:#FF5A00; }
.b4 .foot { display:block; text-align:center; margin-top:20px; font-family:"Kufi",sans-serif; font-weight:700;
  font-size:27px; color:#F0EAE3; }
"""

CSS += """
#handle { padding-right:72px; }
#handle:before { right:0; }
/* the push: every object moves under its own beat, slowly, from 100% to 103%. It is a camera move on the object, not a
   decoration drawn beside it - nothing floats in the ground and nothing appears that is not the object itself. */
"""

WORLD = r"""
/* the film moves where the voice moves it: every object carries a rule that travels across it for its own beat */
(function(){
  const f = window.setTime;
  window.setTime = function(t){
    f(t);
    document.querySelectorAll(".inner").forEach(function(layer){
      const i = layer.id === "inA" ? "A" : "B";
      const beat = (typeof BEATS !== "undefined" && built && built[i] >= 0) ? BEATS[built[i]] : null;
      if(!beat) return;
      const p = Math.max(0, Math.min(1, (t - beat.t0) / Math.max(0.2, beat.t1 - beat.t0)));
      const obj = layer.querySelector(".panel");
      if(obj) obj.style.transform = "scale(" + (1 + 0.02 * p).toFixed(4) + ")";
    });
  };
})();
"""

APPLY = r"""
function applyAnim(gRoot, iRoot, t, i){
  const b = BEATS[i];
  /* every element arrives on the word that brings it, and nothing moves before that word or after it lands */
  const RESERVE = true;
  const card = iRoot.querySelector(".panel");
  if(card){
    const firstEl = iRoot.querySelector(".el");
    const cardAt = RESERVE ? b.t0 + 0.08
      : (firstEl ? Math.max(b.t0 + 0.02, parseFloat(firstEl.dataset.t || "0") - 0.10) : b.t0 + 0.08);
    const a = easeOut(seg(t, cardAt, 0.40));
    card.style.opacity = a.toFixed(3);
    card.style.transform = `translateY(${((1-a)*22).toFixed(1)}px)`;
  }
  Array.from(iRoot.querySelectorAll(".el")).forEach(function(e){
    const at = parseFloat(e.dataset.t || "0");
    const a = easeOut(seg(t, at, 0.30));
    const kid = e.firstElementChild;
    if(RESERVE && kid){
      /* nothing on screen is a grey placeholder: the real words and marks are there from the first frame,
         pale until the voice reaches them, then they come up to full strength on their own word */
      kid.style.opacity = (0.80 + 0.20*a).toFixed(3);
      kid.style.transform = "none";
      e.style.opacity = "1";
      e.style.transform = "none";
      e.style.background = "transparent";
    } else {
      e.style.opacity = a.toFixed(3);
      e.style.transform = `translateY(${((1-a)*18).toFixed(1)}px)`;
      e.style.background = "transparent";
    }
  });
}
"""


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

def with_choices(subjects):
    """The owner's picks from tools/offer.py become declarations; what he did not pick stays designed, with its reason.

    A pick arrives as status "requested" and the sourcing gate refuses to ship the film until it is sourced, so a
    request he made cannot quietly disappear between the conversation and the build.
    """
    p = os.path.join(HERE, "content", "choices.json")
    if not os.path.exists(p):
        return subjects
    ch = json.load(open(p, encoding="utf-8"))
    picked = ch.get("picked") or []
    names = {str(c.get("thing", "")).lower() for c in picked}
    out = [s for s in subjects if str(s.get("name", "")).lower() not in names]
    for c in picked:
        out.append({"name": c["thing"], "kind": c["kind"], "status": c.get("status", "requested"),
                    "file": c.get("file", ""), "source": c.get("source", ""),
                    "licence": c.get("licence", ""), "date": c.get("date", "")})
    return out


def write_config(beats):
    """Declare the film to the sourcing gate: one scene per beat, its script, its composition, its image decisions."""
    src = open(os.path.join(HERE, "timing.py"), encoding="utf-8").read()
    script = re.search(r'SCRIPT = """(.*?)"""', src, re.S).group(1).strip().splitlines()
    scenes = []
    for k, b in enumerate(beats):
        n = k + 1
        line = script[k] if k < len(script) else ""          # a beat past the script's last line declares none
        scenes.append({"beat": n, "kind": b["kind"], "comp": "scenes/beat_%d.html" % n,
                       "text": " ".join(HEADLINES[k]) + " " + line.strip(),
                       "subjects": with_choices(SUBJECTS_ALL)})
    json.dump({"film": "film.html", "image_policy": "smart", "scenes": scenes},
              open(os.path.join(HERE, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")


def write_declarations(beats, tm):
    """The three declarations the fast gates read, written from the film that was actually built.

    build/timeline.json is the build's own timing (timing_gate), content/acts.json is one act per beat, and
    content/strings.json is every Arabic string that reaches the screen (strings_gate). scenes/ holds the beat
    compositions, which is where the gates look for the copy and for the assets in use.
    """
    for d in ("build", "content", "scenes"):
        os.makedirs(os.path.join(HERE, d), exist_ok=True)
    starts = [round(b["t0"], 3) for b in beats]
    durs = [round(b["t1"] - b["t0"], 3) for b in beats]
    json.dump({"fps": 60, "starts": starts, "durs": durs, "lead": [0.0] * len(beats),
               "total": round(tm["dur"], 3)},
              open(os.path.join(HERE, "build", "timeline.json"), "w", encoding="utf-8"), indent=1)
    src = open(os.path.join(HERE, "timing.py"), encoding="utf-8").read()
    lines = re.search(r'SCRIPT = """(.*?)"""', src, re.S).group(1).strip().splitlines()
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
    # every string here has been read on screen by the owner, but none of them is signed off for publishing yet
    json.dump({"status": "published in the experiment; not approved for publishing",
               "approved": [], "experiment": sorted(seen)},
              open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def main():
    tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
    assert len(tm["beats"]) == len(KINDS), (len(tm["beats"]), len(KINDS))

    def word_time(beat, w):
        for x in tm["words"][beat["first_word"]:beat["last_word"] + 1]:
            if re.sub(r"[\u060c.,\u061f!\u2026:؛]", "", x["w"]) == w:
                return x["s"]
        raise SystemExit("no word %r in beat %d" % (w, beat["i"] + 1))

    beats = []
    for i, (kind, b) in enumerate(zip(KINDS, tm["beats"])):
        html = MARKUP[i]
        for w in set(re.findall(r'data-w="([^"]+)"', html)):
            html = html.replace('data-w="%s"' % w, 'data-t="%.3f"' % word_time(b, w))
        beats.append({"t0": b["t0"], "t1": b["t1"], "fw": b["first_word"], "hl": HEADLINES[i], "html": html,
                      "kind": kind, "cue": {}})

    engine = open(ENGINE, encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", engine, re.S).group(1)
    # The engine film this one is built from carries NVIDIA's green as a leftover in its head. This film's accent is
    # the violet the style lock names, and a colour nobody chose must not survive into the delivered file.
    style = style.replace("#76B900", "#7C28E4")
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
    js = js.replace("const PUR = [124,40,228]", "const PUR = [47,91,234]")
    # caption contrast: future words darker, the current word underlined in green, the pill edged so it separates
    js = js.replace('if(t < st) c = "rgb(201,190,180)";', 'if(t < st) c = "rgb(96,92,88)";')
    js = js.replace("    sp.style.color = c;",
                    '    sp.style.color = c;\n    sp.style.boxShadow = (gi === cur) ? "inset 0 -0.17em 0 rgba(47,91,234,.55)" : "none";')
    js = js.replace("background:#FFFFFF; width:0px; overflow:hidden;",
                    "background:#FFFFFF; width:0px; overflow:hidden;\n  border:1px solid rgba(24,30,20,.12);")
    js = js.replace("PUR = [124,40,228]", "PUR = [47,91,234]")
    js = js + WORLD
    js = re.sub(r"const BEATS = \[.*?\];\nconst WORDS",
                "const BEATS = " + json.dumps(beats, ensure_ascii=False) + ";\nconst WORDS", js, flags=re.S)
    js = re.sub(r"const WORDS = \[.*?\];\nconst CHUNKS_ALL",
                "const WORDS = " + json.dumps([{"w": w["w"], "s": w["s"]} for w in tm["words"]],
                                              ensure_ascii=False) + ";\nconst CHUNKS_ALL", js, flags=re.S)
    js = re.sub(r"const CHUNKS_ALL = (\[.*?\])\.flat\(\);",
                "const CHUNKS_ALL = " + json.dumps(chunks_for(tm), ensure_ascii=False) + ";", js, flags=re.S)

    body = engine[engine.index("<body>"):engine.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)
    body = body.replace("<body>", "<body>", 1)
    out = ("<!doctype html><html lang=\"ar\" dir=\"rtl\"><head><meta charset=\"utf-8\"><title>shopping three</title>\n"
           "<style>\n" + stage + "\n" + CSS + "</style>\n</head>\n" + body + "<script>\n" + js + "</script>\n</body></html>\n")
    open(os.path.join(HERE, "film.html"), "w", encoding="utf-8").write(out)
    write_config(beats)
    write_declarations(beats, tm)
    print("film.html: %d beats, %d words, %.2f s, %d caption chunks"
          % (len(beats), len(tm["words"]), tm["dur"], len(chunks_for(tm))))


if __name__ == "__main__":
    main()
