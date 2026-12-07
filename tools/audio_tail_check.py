#!/usr/bin/env python3
"""Audio completeness QA (mandatory): python3 tools/audio_tail_check.py projects/<p>
Catches a narration that was truncated or faded out too early (a fade placed mid-clip silences everything after it) and word tracks that miss the last word.
Per voiced scene (build/audio/a<N>.wav, build/words/a<N>.json, the script text):
 1. TAIL: a cut is a step, not a loud ending. The clip fails when the last 10 ms of speech are still at >= 0.15 peak and the
    very next 10 ms are digital silence (<0.005) with more than 0.35 s of silence after it, i.e. the waveform stops mid-cycle.
    A natural release (even after a plosive or a ق stop) passes through intermediate levels for 20-40 ms and is not a cut.
 2. LAST WORD: the last transcribed word must end within 0.45 s of the last voiced moment, (a word-count shortfall is only a note: ASR merges words).
Exit 1 on any failure."""
import sys, json, wave, numpy as np
from pathlib import Path
p = Path(sys.argv[1]); build = p / 'build'; cfg = json.load(open(p / 'config.json')); bad = []
for i, s in enumerate(cfg['scenes']):
    txt = s['text'] if 'text' in s else ((p / s['script']).read_text(encoding='utf-8') if 'script' in s else '')
    if not txt.strip(): continue
    f = build / 'audio' / f'a{i+1}.wav'; wf = build / 'words' / f'a{i+1}.json'
    if not f.exists(): bad.append(f'scene {i+1}: no audio'); continue
    w = wave.open(str(f)); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    if w.getnchannels() > 1: x = x[::w.getnchannels()]
    h = sr // 100; n = len(x) // h; pk = np.abs(x[:n * h]).reshape(n, h).max(1)
    voiced = np.where(pk > 0.08)[0]
    if not len(voiced): bad.append(f'scene {i+1}: no voice found'); continue
    last = (voiced[-1] + 1) / 100; dur = len(x) / sr
    # cut check: speech then a hard drop to silence while the file continues
    drops = [t for t in range(10, n - 40) if pk[t - 10:t].max() > 0.15 and pk[t:t + 40].max() < 0.005 and (voiced[-1] > t + 20)]
    # (a later voiced region after a silence gap is fine); a truncation shows as: loud, then silence, then the file ends with the script unfinished -> use the words check below
    nw = len(txt.replace('،', ' ').replace(',', ' ').replace('؟', ' ').replace('.', ' ').split())
    ws = json.load(open(wf)) if wf.exists() else []
    tail_len = dur - last
    msg = f'scene {i+1}: voice ends {last:.2f}s of {dur:.2f}s, words {len(ws)}/{nw}'
    if ws:
        lw = ws[-1]['end']; msg += f', last word ends {lw:.2f}s'
        if lw < last - 0.45: bad.append(msg + '  <-- last word ends long before the voice ends (word track missing the final word or voice cut)')
        if lw > dur + 0.05: bad.append(msg + f'  <-- the word track ends at {lw:.2f}s but the audio is {dur:.2f}s long: the clip is shorter than its own words (truncated)')
    if len(ws) < nw - 1: print('  note: fewer transcribed words than the script (ASR merges words; check the last word by ear / lip frames)')
    # A cut, not a loud ending. A truncation is a STEP: the last 10 ms before the silence are still at full level and the
    # very next 10 ms are digital silence. A natural ending always releases: even a plosive or a ق stop decays over
    # 20-40 ms through intermediate levels. Measuring the peak 80 ms back (the old test) flagged the last syllable of a
    # natural ending as "still loud", which is how a correct scene 8 failed on a ق stop.
    v = voiced[-1]
    step_cut = (v + 1 < n) and pk[v] >= 0.15 and pk[v + 1] < 0.005
    if tail_len > 0.35 and step_cut:
        bad.append(msg + f'  <-- the last 10 ms are still at {pk[v]:.2f} and the next 10 ms are silent for {tail_len:.2f}s: the waveform is cut, not released (a release decays over 20 ms or more)')
    elif tail_len > 0.35:
        print(f'  note: {tail_len:.2f}s of natural decay/silence after the last speech (ok, trim if unwanted)')
    # fade-out placed inside the speech: loud region, then silence, then (shorter than the script) end; compare with script length: ~0.22 s per word minimum
    if last < nw * 0.20: bad.append(msg + f'  <-- voice ({last:.2f}s) is too short for {nw} script words: truncated?')
    print(msg)
print('AUDIO TAIL FAIL' if bad else 'AUDIO TAIL ok')
for b in bad: print('  ' + b)
sys.exit(1 if bad else 0)
