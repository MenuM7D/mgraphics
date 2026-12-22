#!/usr/bin/env python3
"""Build film8.html from the template + the measured VO segments."""
import json, os, re

SEG = json.load(open(os.environ.get("VO7_SEGMENTS") or "vo7_segments.json"))
BEATS_T = [0.000, 4.370, 10.160, 15.920, 19.750, 26.370, 31.940, 35.640, 37.440]

DISPLAY = [
 "الفويس نوت ده دقيقتين كلام، ومش فاضي تسمعه دلوقتي، صح؟",
 "بقى في سبيس مجاني على Hugging\u00A0Face بيحوّل الكلام ده نص، من المتصفح على طول.",
 "تفتحه، تدوس Record وتتكلم، أو ترفع الفويس نوت اللي عندك، وتستنى ثواني.",
 "والنص بيظهر قصادك على طول، تنسخه وتحطه في الشات.",
 "وأحلى حاجة، بتختار نسخة خام فيها الحشو زي ما اتكلمت، أو نسخة نضيفة جاهزة للنسخ.",
 "وبيديك Time\u00A0stamp لكل كلمة، ويعرف ١٤ لغة، والعربي واحد منهم.",
 "من غير حساب، ومن غير تحميل، ومن غير مليم.",
 "تابعنا عشان تفضل عارف.",
]

HL = [
 ["فويس نوت", "دقيقتين <span class=\"accent\">كلام</span>"],
 ["<span class=\"accent\">سبيس</span> <span class=\"kf\">مجاني</span>", "على Hugging Face"],
 ["تدوس <span class=\"accent\">Record</span>", "أو ترفع الملف"],
 ["النص <span class=\"accent\">ظهر</span>", "انسخه على طول"],
 ["نسختين", "<span class=\"accent\">خام</span> ونضيف"],
 ["<span class=\"accent\">Time stamp</span>", "لكل كلمة و١٤ لغة"],
 ["من غير حساب", "ومن غير <span class=\"accent\">مليم</span>"],
 ["<span class=\"accent\">تابعنا</span>", "عشان تفضل عارف"],
]

HTML = [
 '<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center"><div class="bubble"><div class="play"></div><div class="wave"></div><div class="dur">2:30</div></div></div>',
 '<div class="sp"><div class="bar"><div class="url">huggingface.co/spaces/CohereLabs</div></div>'
 '<div class="row"><div class="nm">cohere-transcribe-2.0</div><div class="run">Running</div></div>'
 '<div class="sub">Speech recognition in 14 languages</div>'
 '<div class="free"><b>مجاني</b><b>من المتصفح</b></div></div>',
 '<div class="cmp"><div class="rec"><i></i><span>Record</span></div><div class="meter"></div>'
 '<div class="up"><span>أو ارفع الفويس نوت</span></div></div>',
 '<div class="tb"><div class="tx"><div class="ln">ابعتلي التقرير بكرة الصبح</div><div class="ln"><span class="kf">وكلمني</span> بعد العصر</div><div class="ln">وعايز أعرف <span class="kf">الميزانية</span></div><div class="ln">وابعتلي خطة الأسبوع</div></div><div class="cp">نسخ النص ✓</div></div>',
 '<div class="rows"><div class="row2" id="r_raw"><div class="tag">خام</div>'
 '<div class="tx"><span class="kf">يعني</span> ابعتلي التقرير<br>بكرة الصبح <span class="kf">يعني</span></div></div>'
 '<div class="row2" id="r_clean"><div class="tag">نظيف</div><div class="tx">ابعتلي التقرير بكرة الصبح</div></div></div>',
 '<div class="ts"><div class="r on"><span class="w">الفويس</span><span class="t">0.32</span></div>'
 '<div class="r"><span class="w">نوت</span><span class="t">0.74</span></div>'
 '<div class="r"><span class="w">ده</span><span class="t">1.16</span></div>'
 '<div class="lg"><b class="on">العربي</b><b>English</b></div></div>',
 '<div class="ck"><div class="c"><b>✓</b><span>من غير حساب</span></div>'
 '<div class="c"><b>✓</b><span>من غير تحميل</span></div>'
 '<div class="c"><b>✓</b><span>ومن غير مليم</span></div></div>',
 '<div class="ed"><div class="wm">mesh3arf</div><div class="hd">@mesh3arf.official</div></div>',
]
KIND = ["voice", "space", "record", "transcript", "rows", "stamps", "checks", "end"]



CUE_TOK = {
 2: {"url": "سبيس", "chip1": "مجاني", "chip2": "المتصفح"},
 3: {"up": "ترفع"},
 4: {"lines": "بيظهر", "copy": "تنسخه"},
 5: {"clean": "نضيفة"},
 6: {"rows": "Time\u00A0stamp", "langs": "لغة"},
 7: {"t1": "حساب", "t2": "تحميل", "t3": "مليم"},
}

def speech_span(t0, t1):
    segs = [s for s in SEG["segments_ms"] if s[1] > t0 * 1000 + 50 and s[0] < t1 * 1000 - 50]
    if not segs:
        return t0, t1
    return max(t0, segs[0][0] / 1000), min(t1, segs[-1][1] / 1000)


beats, words, chunks = [], [], []
for i in range(8):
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

tpl = open("film8_template.html").read()
out = (tpl.replace("__BEATS__", json.dumps(beats, ensure_ascii=False))
          .replace("__WORDS__", json.dumps(words, ensure_ascii=False))
          .replace("__CHUNKS__", json.dumps(chunks, ensure_ascii=False)))
open("film8.html", "w").write(out)
print("beats", len(beats), "words", len(words), "chunks", [len(c) for c in chunks])
print("cues:", [b["cue"] for b in beats])
print("midpoints:", ", ".join(f"{(b['t0']+b['t1'])/2:.2f}" for b in beats))
