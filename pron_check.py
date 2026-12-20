"""Two recognisers on each crop: faster-whisper small, and the Arabic CTC model the alignment uses."""
import json
import os
import subprocess
import tempfile
import wave

import numpy as np

BUILD = 'projects/wa_tg_sketch2/build'
crops = json.load(open(os.path.join(BUILD, 'pron_crops.json'), encoding='utf-8'))

# 1. whisper small on each crop
from faster_whisper import WhisperModel
m = WhisperModel('small', device='cpu', compute_type='int8')

# 2. the CTC model, the same one engine/alignment.py forces the script through
from transformers import AutoModelForCTC, AutoProcessor
import torch
CTCM = 'jonatasgrosman/wav2vec2-large-xlsr-53-arabic'
proc = AutoProcessor.from_pretrained(CTCM)
ctc = AutoModelForCTC.from_pretrained(CTCM)


def read16k(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


rows = []
for c in crops:
    segs, info = m.transcribe(c['file'], language='ar', beam_size=5, vad_filter=False)
    heard_w = ' '.join(s.text.strip() for s in segs).strip()
    x = read16k(c['file'])
    with torch.no_grad():
        logits = ctc(torch.tensor(x)[None]).logits
    ids = torch.argmax(logits, dim=-1)
    heard_c = proc.batch_decode(ids)[0].strip()
    rows.append({'k': c['k'], 'term': c['term'], 'at': round(c['start'], 3), 'heard_full': c['heard_in_full'],
                 'whisper': heard_w, 'ctc': heard_c})
    print('%2d %-10s %6.2fs  whisper: %-24r ctc: %r' % (c['k'], c['term'], c['start'], heard_w, heard_c))

json.dump(rows, open(os.path.join(BUILD, 'pron_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote build/pron_report.json with %d crops, two recognisers each' % len(rows))
