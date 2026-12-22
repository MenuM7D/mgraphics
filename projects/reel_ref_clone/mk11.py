ICON_PLAY = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 3 20 12 6 21 6 3" fill="currentColor" stroke="none"/></svg>'
ICON_PAUSE = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">\n  <rect x="14" y="3" width="5" height="18" rx="1" />\n  <rect x="5" y="3" width="5" height="18" rx="1" />\n</svg>'

#!/usr/bin/env python3
"""Build film10.html from the template + the measured VO segments."""
import json, os, re

SEG = json.load(open(os.environ.get("VO7_SEGMENTS") or "vo7_segments.json"))
BEATS_T = [0.000, 4.370, 10.160, 15.920, 19.750, 26.370, 31.940, 36.000]

DISPLAY = [
 "الفويس نوت ده دقيقتين كلام، ومش فاضي تسمعه دلوقتي، صح؟",
 "بقى في سبيس مجاني على Hugging\u00A0Face بيحوّل الكلام ده نص، من المتصفح على طول.",
 "تفتحه، تدوس Record وتتكلم، أو ترفع الفويس نوت اللي عندك، وتستنى ثواني.",
 "والنص بيظهر قصادك على طول، تنسخه وتحطه في الشات.",
 "وأحلى حاجة، بتختار نسخة خام فيها الحشو زي ما اتكلمت، أو نسخة نضيفة جاهزة للنسخ.",
 "وبيديك Time\u00A0stamp لكل كلمة، ويعرف ١٤ لغة، والعربي واحد منهم.",
 "من غير حساب، ومن غير تحميل، ومن غير مليم.",
]

HL = [
 ["فويس نوت", "دقيقتين <span class=\"accent\">كلام</span>"],
 ["<span class=\"accent\">سبيس</span> <span class=\"kf\">مجاني</span>", "على Hugging Face"],
 ["تدوس <span class=\"accent\">Record</span>", "أو ترفع الملف"],
 ["النص <span class=\"accent\">ظهر</span>", "انسخه على طول"],
 ["نسختين", "<span class=\"accent\">خام</span> ونضيف"],
 ["<span class=\"accent\">Time stamp</span>", "لكل كلمة و١٤ لغة"],
 ["من غير حساب", "ومن غير <span class=\"accent\">مليم</span>"],
]

HTML = [
 '''<div class="b1"><div class="win"><div class="bubble"><div class="play"><span class="ring"></span><span class="pi">'+ICON_PLAY+'</span></div><div class="wave"></div><div class="dur">2:30</div></div></div></div>''',
 '''<div class="b2"><div class="win"><div class="sp"><div class="bar"><i></i><i></i><i></i><span class="url">huggingface.co/spaces/CohereLabs</span></div><div class="row"><span class="nm">cohere-transcribe-2.0</span><span class="run">شغال</span></div><div class="sub">تحويل الكلام لنص في ١٤ لغة</div><div class="free"><b>مجاني</b><b>من المتصفح</b></div></div></div></div>''',
 '''<div class="b3"><div class="tray"><div class="well"></div><div class="rec"><span class="ic"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M12 19v3" />
  <path d="M19 10v2a7 7 0 0 1-14 0v-2" />
  <rect x="9" y="2" width="6" height="13" rx="3" />
</svg></span><span class="lbl">Record</span></div><div class="tmr">0:00</div><div class="done"><span class="ic"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20 6 9 17l-5-5" />
</svg></span></div><div class="meter"></div><div class="urow"><span class="ic"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M12 3v12" />
  <path d="m17 8-5-5-5 5" />
  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
</svg></span><span class="tx">أو ارفع فويس نوت</span></div><div class="fcard"><span class="ic"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M4 6.835V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.706.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2h-.343" />
  <path d="M14 2v5a1 1 0 0 0 1 1h5" />
  <path d="M2 19a2 2 0 0 1 4 0v1a2 2 0 0 1-4 0v-4a6 6 0 0 1 12 0v4a2 2 0 0 1-4 0v-1a2 2 0 0 1 4 0" />
</svg></span><span class="col"><b>فويس نوت</b><em>0:47 · 2.1 MB</em></span><span class="badge"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20 6 9 17l-5-5" />
</svg></span></div></div></div>''',
 '''<div class="b4"><div class="win"><div class="tb"><div class="tx"><div class="ln">ابعتلي التقرير بكرة الصبح</div><div class="ln"><span class="kf">وكلمني</span> بعد العصر</div><div class="ln">وعايز أعرف <span class="kf">الميزانية</span></div><div class="ln">وابعتلي خطة الأسبوع</div></div><div class="cp">نسخ النص</div></div></div></div>''',
 '''<div class="b5"><div class="win"><div class="rows"><div class="row2" id="r_raw"><span class="tag">خام</span><span class="tx"><span class="kf">يعني</span> ابعتلي التقرير<br>بكرة الصبح <span class="kf">يعني</span></span></div><div class="row2" id="r_clean"><span class="tag">نظيف</span><span class="tx">ابعتلي التقرير بكرة الصبح</span></div></div></div></div>''',
 '<div class="ts"><div class="r on"><span class="w">الفويس</span><span class="t">0.32</span></div>'
 '<div class="r"><span class="w">نوت</span><span class="t">0.74</span></div>'
 '<div class="r"><span class="w">ده</span><span class="t">1.16</span></div>'
 '<div class="lg"><b class="on">العربي</b><b>English</b><b>Español</b><b>Français</b><b class="more">+10</b></div></div>',
 '''<div class="b7"><div class="win"><div class="ck"><div class="c"><b><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20 6 9 17l-5-5" />
</svg></b><span>من غير حساب</span></div><div class="c"><b><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20 6 9 17l-5-5" />
</svg></b><span>من غير تحميل</span></div><div class="c"><b><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
  <path d="M20 6 9 17l-5-5" />
</svg></b><span>ومن غير مليم</span></div></div></div></div>''',
]
KIND = ["voice", "space", "record", "transcript", "rows", "stamps", "checks"]



CUE_TOK = {
 1: {"dur": "دقيقتين", "wave": "كلام", "play": "تسمعه"},
 2: {"url": "سبيس", "chip1": "مجاني", "chip2": "المتصفح", "run": "بيحول", "sub": "نص"},
 3: {"up": "ترفع"},
 4: {"lines": "بيظهر", "copy": "تنسخه"},
 5: {"clean": "نضيفة"},
 6: {"rows": "Time\u00A0stamp", "langs": "لغة", "scan": "كلمة"},
 7: {"t1": "حساب", "t2": "تحميل", "t3": "مليم"},
}

def speech_span(t0, t1):
    segs = [s for s in SEG["segments_ms"] if s[1] > t0 * 1000 + 50 and s[0] < t1 * 1000 - 50]
    if not segs:
        return t0, t1
    return max(t0, segs[0][0] / 1000), min(t1, segs[-1][1] / 1000)


beats, words, chunks = [], [], []
for i in range(7):
    t0, t1 = BEATS_T[i], BEATS_T[i + 1]
    toks = DISPLAY[i].split(" ")
    s0, s1 = speech_span(t0, t1)
    weights = [len(re.sub(r"[^\w\u0600-\u06FF]", "", w)) + 1.6 for w in toks]
    total = sum(weights)
    acc = s0
    times = []
    for wgt in weights:
        dur = (s1 - s0) * wgt / total
        times.append((acc, acc + dur))
        acc += dur
    first = len(words)
    for k, w in enumerate(toks):
        words.append({"w": w, "s": round(times[k][0], 3), "e": round(times[k][1], 3)})
    # chunks: split at commas, max 5 words
    groups, cur = [], []
    for k, w in enumerate(toks):
        cur.append((k, w))
        hard = w.rstrip().endswith(("،", ".", "؟", "!"))
        if hard or len(cur) >= 6:
            groups.append(cur); cur = []
    if cur:
        if groups and len(cur) <= 2:
            groups[-1].extend(cur)
        else:
            groups.append(cur)
    ch = []
    for g in groups:
        ch.append({"w": [w for _, w in g], "first": first + g[0][0]})
    chunks.append(ch)
    cue = {}
    for label, tok in CUE_TOK.get(i+1, {}).items():
        for k, w in enumerate(toks):
            if re.sub(r"[^\w\s]", "", w) == tok:
                cue[label] = round(times[k][0], 3)
                break
    beats.append({"t0": t0, "t1": t1, "hl": HL[i], "html": HTML[i], "kind": KIND[i], "cue": cue})

tpl = open("film11_template.html").read()
out = (tpl.replace("__BEATS__", json.dumps(beats, ensure_ascii=False))
          .replace("__WORDS__", json.dumps(words, ensure_ascii=False))
          .replace("__CHUNKS__", json.dumps(chunks, ensure_ascii=False)))
open("film11.html", "w").write(out)
print("beats", len(beats), "words", len(words), "chunks", [len(c) for c in chunks])
print("cues:", [b["cue"] for b in beats])
print("midpoints:", ", ".join(f"{(b['t0']+b['t1'])/2:.2f}" for b in beats))
