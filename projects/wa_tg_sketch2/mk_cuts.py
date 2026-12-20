"""The cut table, from the take's own word times: one shot per clause, each cut on its clause's first word."""
import json

A = json.load(open('projects/wa_tg_sketch2/alignment.json', encoding='utf-8'))
words = [w for ln in A['lines'] for w in ln['words']]
dur = A['voice_dur']

BEATS = [
    (1, 'محمد بيكلم صاحبه محمد', 'محمد'),
    (2, 'بعت اهلا', 'بعت'),
    (3, 'صاحبه بعت اهلا يا محمد عامل اي', 'صاحبه'),
    (4, 'بعدين محمد قفل الواتساب وفتح تيك توك', 'بعدين'),
    (5, 'وفضل يتصفح ساعتين', 'وفضل'),
    (6, 'بعدين بعد الساعتين رجع واتساب', 'بعدين'),
    (7, 'ورد ع صاحبه قاله الحمدلله', 'ورد'),
    (8, 'وقفل واتساب ف ساعتها', 'وقفل'),
    (9, 'وفتح سناب شات واتصور سيلفي', 'وفتح'),
]

# the nine clause heads, in order: the k-th occurrence of each head word in the aligned list
heads = []
used = [False] * len(words)
start = 0
for n, text, head in BEATS:
    for i in range(start, len(words)):
        w = words[i]
        if not used[i] and w['w'] == head:
            used[i] = True
            heads.append((n, text, i, w['s']))
            start = i + 1
            break
    else:
        raise SystemExit('beat %d: head %r not found in the aligned words' % (n, head))

TAIL = 1.0
end = round(words[-1]['e'] + TAIL, 2)
rows = []
for k, (n, text, i, t0) in enumerate(heads):
    t1 = heads[k + 1][3] if k + 1 < len(heads) else end
    rows.append({'beat': n, 't0': round(t0, 2), 't1': round(t1, 2), 'dur': round(t1 - t0, 2),
                 'text': text, 'words': [w['w'] for w in words[i:(heads[k + 1][2] if k + 1 < len(heads) else len(words))]]})

print('film %.2f s (last word ends %.2f, tail %.2f)' % (end, words[-1]['e'], TAIL))
print('beat  t0     t1     dur   words')
for r in rows:
    print('%4d  %5.2f  %5.2f  %5.2f  %d  %s' % (r['beat'], r['t0'], r['t1'], r['dur'], len(r['words']), r['text']))
json.dump({'film_end': end, 'voice_dur': dur, 'beats': rows, 'words': words},
          open('projects/wa_tg_sketch2/cut_table.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote projects/wa_tg_sketch2/cut_table.json')
