#!/usr/bin/env python3
"""Build film12.html — the 20 s pilot.

Same script, same headline, same words as film11. What changes is that the container is no longer
the layout: each beat brings an object whose form is decided by the line it is saying, and no two
beats share a composition.
"""
import json, re

src = open("film11.html", encoding="utf-8").read()
BEATS = json.loads(re.search(r"const BEATS = (\[.*?\]);\nconst WORDS", src, re.S).group(1))
WORDS = json.loads(re.search(r"const WORDS = (\[.*?\]);\nconst CHUNKS_ALL", src, re.S).group(1))
CHUNKS = json.loads(re.search(r"const CHUNKS_ALL = (\[\[.*?\]\])\.flat\(\);", src, re.S).group(1))


def svg(name, cls="ic"):
    """Inline a vendored icon. Only the root <svg> tag loses class/width/height:
    inner shapes keep their own width/height (a copy icon's rect needs both)."""
    s = open("assets/icons/%s.svg" % name, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    m = re.search(r"<svg\b[^>]*>", s)
    tag = re.sub(r'\s(class|width|height)="[^"]*"', "", m.group(0)).replace("<svg", '<svg class="%s"' % cls, 1)
    s = s[:m.start()] + tag + s[m.end():]
    return re.sub(r"\s+", " ", s).strip()


def cue(i, tok):
    t0, t1 = BEATS[i]["t0"], BEATS[i]["t1"]
    for w in WORDS:
        if t0 - 0.01 <= w["s"] < t1 and re.sub(r"[\u060c.,\u061f!\u2026:\u061b]", "", w["w"]) == tok:
            return w["s"]
    return None


# ---- B1: the object is the length of the note; it stretches while "دقيقتين" is being said
BEATS[0]["kind"] = "voicebar"
BEATS[0]["html"] = ('<div class="b1"><div class="vb">'
                    '<div class="play"><span class="ring"></span><span class="pi"></span></div>'
                    '<div class="wave"></div>'
                    '<div class="dur">2:30</div>'
                    '</div></div>')
BEATS[0]["cue"] = {"dur": cue(0, "دقيقتين"), "wave": cue(0, "كلام"), "play": cue(0, "تسمعه")}

# ---- B2: one object with a direction — the note goes in at the top, text comes out below
BEATS[1]["kind"] = "convert"
BEATS[1]["html"] = ('<div class="b2"><div class="cv"><div class="bg"></div>'
                    '<div class="in">' + svg("file-audio") + '<span>فويس نوت</span></div>'
                    '<div class="arw">' + svg("arrow-down") + '</div>'
                    '<div class="out"><div class="ln"></div><div class="ln"></div><div class="ln"></div></div>'
                    '</div></div>')
BEATS[1]["cue"] = {"in": cue(1, "سبيس"), "arw": cue(1, "بيحوّل"), "out": cue(1, "نص")}

# ---- B3: the line is "أو" — two ways to do it, so two objects, and the chosen one starts counting
BEATS[2]["kind"] = "choice"
BEATS[2]["html"] = ('<div class="b3"><div class="pair">'
                    '<div class="tile a"><span class="ic">' + svg("circle").replace('fill="none"','fill="currentColor"') + '</span>'
                    '<span class="lbl">تدوس Record</span>'
                    '<span class="mini"><i></i><i></i><i></i><i></i></span>'
                    '<span class="tmr">0:00</span></div>'
                    '<div class="tile b"><span class="ic">' + svg("upload") + '</span>'
                    '<span class="lbl">ترفع الفويس نوت</span></div>'
                    '</div></div>')
BEATS[2]["cue"] = {"rec": cue(2, "Record"), "talk": cue(2, "وتتكلم"), "up": cue(2, "ترفع"), "wait": cue(2, "ثواني")}

# ---- B4: the text lands on the background with nothing holding it, then it becomes a sent message
lines = re.findall(r'<div class="ln">(.*?)</div>', BEATS[3]["html"], re.S)
assert len(lines) == 4, lines
BEATS[3]["kind"] = "chat"
BEATS[3]["html"] = ('<div class="b4"><div class="bub"></div><div class="tx">'
                    + "".join('<div class="ln">%s</div>' % l for l in lines)
                    + '</div><div class="cp">' + svg("copy") + '<span>نسخ النص</span></div></div>')
BEATS[3]["cue"] = {"lines": cue(3, "بيظهر"), "copy": cue(3, "تنسخه"), "send": cue(3, "الشات")}


# ---- B5: the line offers two versions, so the same block of text cleans itself in place
BEATS[4]["kind"] = "clean"
BEATS[4]["html"] = ('<div class="b5"><div class="sheet">'
                    '<div class="raw"><span class="fil">يعني </span>ابعتلي التقرير<br>بكرة الصبح <span class="fil">يعني</span></div>'
                    '<div class="cp2">' + svg("copy") + '<span>نسخ النص</span></div>'
                    '</div></div>')
BEATS[4]["cue"] = {"clean": cue(4, "نضيفة")}

# ---- B6: the line is about a time per word, so every word carries its own time
BEATS[5]["kind"] = "stamps2"
BEATS[5]["html"] = ('<div class="b6"><div class="words">'
                    '<div class="w"><span class="t" data-full="0.32">0.00</span><span class="s">الفويس</span></div>'
                    '<div class="w"><span class="t" data-full="0.74">0.00</span><span class="s">نوت</span></div>'
                    '<div class="w"><span class="t" data-full="1.16">0.00</span><span class="s">ده</span></div>'
                    '</div><div class="langs">'
                    '<span class="lg2 on">العربي</span><span class="lg2">English</span>'
                    '<span class="lg2">Español</span><span class="lg2">+11</span>'
                    '</div></div>')
BEATS[5]["cue"] = {"w0": round(cue(5, "لكل") - 0.75, 3), "langs": cue(5, "لغة")}

# ---- B7: three "without"s, so three things get crossed out one after another
BEATS[6]["kind"] = "strikes"
BEATS[6]["html"] = ('<div class="b7"><div class="list">'
                    '<div class="it">من غير حساب<span class="strike2"></span></div>'
                    '<div class="it">من غير تحميل<span class="strike2"></span></div>'
                    '<div class="it">ومن غير مليم<span class="strike2"></span></div>'
                    '</div></div>')
BEATS[6]["cue"] = {"t1": cue(6, "حساب"), "t2": cue(6, "تحميل"), "t3": cue(6, "مليم")}

OFF = [0, 34, -14, 8, 0, 0, 0]
for i, b in enumerate(BEATS):
    b["hloff"] = OFF[i]

tpl = open("film12_template.html", encoding="utf-8").read()
out = (tpl.replace("__BEATS__", json.dumps(BEATS, ensure_ascii=False))
          .replace("__WORDS__", json.dumps(WORDS, ensure_ascii=False))
          .replace("__CHUNKS__", json.dumps(CHUNKS, ensure_ascii=False)))
open("film12.html", "w", encoding="utf-8").write(out)

print("beats", len(BEATS), "words", len(WORDS), "chunks", len(CHUNKS))
for i, b in enumerate(BEATS[:4]):
    print(f"  b{i+1} {b['t0']:6.3f}-{b['t1']:6.3f} {b['kind']:9s} cue={b['cue']} hloff={b['hloff']}")
