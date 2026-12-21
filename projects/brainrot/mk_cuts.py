"""The cut table for film 3, from the take's own word times: one shot per clause, each cut on its clause's first word.

A shot here is a caption chunk, not a script line. The ten script lines carry 30 shots between them; a line's object
persists across its own shots and the motion inside the line is what moves the shot on. Nothing is cut on a guess:
every cut is the first word of its clause in the take.
"""
import json
import re

# the aligner writes normalised tokens: diacritics and punctuation stripped (engine/alignment.py norm())
DIA = re.compile("[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]")
PUNCT = re.compile("[\u060c.,\u061f!\u2026:\u061b\u0640\"\'\u00ab\u00bb]")


def norm(w):
    return DIA.sub("", PUNCT.sub("", w)).strip()

P = 'projects/brainrot'
A = json.load(open(P + '/alignment.json', encoding='utf-8'))
words = [w for ln in A['lines'] for w in ln['words']]
dur = A['voice_dur']

# (shot, script line, caption text, the shot's first word). The caption text is a contiguous run of script.txt.
SHOTS = [
    (1, 1, 'فيه جملة بتتقال كل يوم', 'فيه'),
    (2, 1, 'التيك توك بوّظ مخك', 'التيك'),
    (3, 1, 'ومبقيتش تقدر تكمّل فيديو طويل', 'ومبقيتش'),
    (4, 2, 'والرقم اللي بيستدلوا بيه', 'والرقم'),
    (5, 2, 'مدى انتباهك بقى ٨ ثواني', 'مدى'),
    (6, 2, 'أقل من سمكة ذهبية', 'أقل'),
    (7, 3, 'الرقم ده مش من بحث', 'الرقم'),
    (8, 3, 'BBC رجّعت السلسلة', 'BBC'),
    (9, 3, 'لتقرير Microsoft Canada', 'لتقرير'),
    (10, 3, 'سنة ٢٠١٥', 'سنة'),
    (11, 3, 'والتقرير نفسه', 'والتقرير'),
    (12, 3, 'ناقل عن Statistic Brain', 'ناقل'),
    (13, 4, 'وفي Nature في مايو ٢٠٢٦', 'وفي'),
    (14, 4, 'القدرة نفسها', 'القدرة'),
    (15, 4, 'على الانتباه مش بتقل', 'على'),
    (16, 5, 'وأكبر مراجعة،', 'وأكبر'),
    (17, 5, 'Psychological Bulletin ٢٠٢٥', 'Psychological'),
    (18, 5, '٧١ دراسة', '٧١'),
    (19, 5, 'و٩٨ ألف واحد', 'و٩٨'),
    (20, 5, 'لقوا ارتباط بالاكتئاب والقلق', 'لقوا'),
    (21, 6, 'بس جزء الانتباه كان ١٤ دراسة بس', 'بس'),
    (22, 6, 'كلها في الصين، وأغلبها بيقيس الإدمان', 'كلها'),
    (23, 6, 'وارتباط مش سببية', 'وارتباط'),
    (24, 7, 'وفي ٢٠٢٦ دراسة', 'وفي'),
    (25, 7, 'على ٤٩٧ واحد', 'على'),
    (26, 7, 'بوقت استخدام من الجهاز', 'بوقت'),
    (27, 7, 'مفيش علاقة بالانتباه', 'مفيش'),
    (28, 7, 'اللي ظهر:', 'اللي'),
    (29, 7, 'اللي بيتفرج أكتر فاكر أقل', 'اللي'),
    (30, 8, 'يبقى إيه اللي بيحصل؟', 'يبقى'),
    (31, 8, 'تجربة JEP ٢٠٢٤', 'تجربة'),
    (32, 8, '٧ تجارب و١٢٠٠ واحد', '٧'),
    (33, 8, 'اللي بيتنقل بين الفيديوهات بيحس بملل أكتر', 'اللي'),
    (34, 8, 'مش أقل', 'مش'),
    (35, 9, 'مخك مش متعفّن', 'مخك'),
    (36, 9, 'اللي بيتكسّر إنك تخلّص', 'اللي'),
    (37, 9, 'بتسحب، اللي قدامك يبان ممل، وتسيب قبل الآخر', 'بتسحب'),
    (38, 10, 'جرّب مرة واحدة', 'جرّب'),
    (39, 10, 'سيب الفيديو يخلّص من غير ما تلمس الشاشة', 'سيب'),
]

# the k-th shot starts at the next occurrence of its head word after the previous shot's head
heads = []
start = 0
for n, line, text, head in SHOTS:
    head_n = norm(head)
    for i in range(start, len(words)):
        if norm(words[i]['w']) == head_n:
            heads.append((n, line, text, i, words[i]['s']))
            start = i + 1
            break
    else:
        raise SystemExit('shot %d: head %r not found in the aligned words after index %d' % (n, head_n, start))

TAIL = 1.0
end = round(words[-1]['e'] + TAIL, 2)
rows = []
for k, (n, line, text, i, t0) in enumerate(heads):
    t1 = heads[k + 1][4] if k + 1 < len(heads) else end
    j = heads[k + 1][3] if k + 1 < len(heads) else len(words)
    rows.append({'beat': n, 'line': line, 't0': round(t0, 2), 't1': round(t1, 2), 'dur': round(t1 - t0, 2),
                 'text': text, 'words': [w['w'] for w in words[i:j]]})

print('film %.2f s (last word ends %.2f, tail %.2f), %d shots' % (end, words[-1]['e'], TAIL, len(rows)))
print('shot line  t0     t1     dur   words')
for r in rows:
    print('%4d %4d  %5.2f  %5.2f  %5.2f  %2d  %s' % (r['beat'], r['line'], r['t0'], r['t1'], r['dur'],
                                                     len(r['words']), r['text']))
json.dump({'film_end': end, 'voice_dur': dur, 'beats': rows, 'words': words},
          open(P + '/cut_table.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote %s/cut_table.json' % P)
