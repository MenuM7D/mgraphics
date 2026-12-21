"""Crop each term the film has to say right, and re-listen to it on its own."""
import json
import os
import re
import subprocess
import sys

TAKE = '/downloads/speech-20261220-081648-dee3d8ee.wav'
BUILD = 'projects/wa_tg_sketch2/build'
OUT = os.path.join(BUILD, 'pron')
os.makedirs(OUT, exist_ok=True)

TERMS = ['واتساب', 'تيك توك', 'سناب شات', 'الحمدلله', 'محمد']


def norm(s):
    s = re.sub(r'[\u064B-\u0652\u0670\u0640]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return s


words = json.load(open(os.path.join(BUILD, 'asr_medium.json'), encoding='utf-8'))['words'] \
    if os.path.exists(os.path.join(BUILD, 'asr_medium.json')) else json.load(open('/tmp/asr_small.json', encoding='utf-8'))['words']
print('transcript words:', len(words))

hits = []
for term in TERMS:
    t = norm(term).replace(' ', '')
    for i, w in enumerate(words):
        wl = norm(w['w']).replace(' ', '')
        # a term may be heard as one word or split across two
        if t and (t in wl or wl in t and len(wl) >= 3):
            hits.append((term, i, w['s'], w['e'], w['w']))
        elif i + 1 < len(words) and t.startswith(wl) and len(wl) >= 2:
            two = wl + norm(words[i + 1]['w']).replace(' ', '')
            if two and (t in two or two in t):
                hits.append((term, i, w['s'], words[i + 1]['e'], w['w'] + ' ' + words[i + 1]['w']))
for h in hits:
    print('%-10s at %.3f-%.3f  heard as %r' % (h[0], h[2], h[3], h[4]))

crops = []
for k, (term, i, s, e, heard) in enumerate(hits):
    a = max(0.0, s - 0.45)
    b = min(23.88, e + 0.45)
    p = os.path.join(OUT, 'crop_%02d.wav' % k)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', TAKE, '-ss', '%.3f' % a, '-to', '%.3f' % b,
                    '-ar', '24000', '-ac', '1', p], check=True)
    crops.append({'k': k, 'term': term, 'start': a, 'end': b, 'heard_in_full': heard, 'file': p})

json.dump(crops, open(os.path.join(BUILD, 'pron_crops.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote %d crops to %s' % (len(crops), OUT))
