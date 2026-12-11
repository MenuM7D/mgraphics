#!/usr/bin/env python3
"""Audio completeness check: every spoken scene must end with its LAST WORD complete (no clipped word, no cut-off ending).

Usage: python3 tools/audio_complete_check.py projects/<p> [--model base|small] [--strict] [--final out/<p>.mp4]
Reads projects/<p>/config.json: for every scene with `audio` and `script`, it transcribes the scene wav with faster-whisper
(no prompt, so it hears what is really said, not what the script says) and compares with the script text:
  END    the last script word must match the end of the transcript. A clipped final syllable ("عايزه" said as "عايز..")
         shows up here. FAIL below 0.55 similarity, WARN below 0.80 (listen to that word before publishing).
  COVER  share of script words found in the transcript (fuzzy). WARN below 0.70: words missing or garbled.
  CLIFF  energy that drops from speech to near silence within 15 ms (a hard cut). Inside a clip = WARN, at the very end = FAIL.
  EDGES  the clip must start and end in silence (first and last 20 ms quiet). A clip that starts or ends in speech was cut mid-word: FAIL.
  ORIG   original-vs-clip comparison (clip mode only): when the scenes were split from ONE full generation, place it at
         projects/<p>/full.mp3 (or pass --orig PATH). Each clip is aligned to the original; if the original still has speech
         (above -45 dB for >60 ms) right where the clip ends or starts, the clip was cut inside a word: FAIL. This catches cuts
         that EDGES cannot see: a word tail can fall below the silence threshold while still audible, so a clip whose edge
         looks silent may have lost audio the original proves was there (ai_four scene 2, عايزه, Dec 1: cut ~0.1 s inside the
         decay, tail zero-padded; the original generation has the word complete).
  ACT    a beat that ends mid-sentence is not a defect. When the film's acts (content/acts.json) say the next act
         continues the same sentence, an END/EDGES/CLIFF at that beat's end is reported as INFO and does not fail the
         check: the cut is where the sentence goes on, not a word lost. A beat whose act text ends on sentence
         punctuation keeps the full FAIL treatment.
Exit code 1 if any FAIL (and with --strict if any WARN). Run it after the audio is split/cleaned and before building, and again on the
FINAL audio of a finished video (--final out/<p>.mp4 transcribes each scene's window of the final file using build/timeline.json).
Born from ai_four (Dec 1): a word at the end of a scene was cut off when the scene clips were made from the full narration - the
original TTS generation has the word complete - and nobody caught it because the rendered file was only checked visually, and a
clip-side silence check cannot see audio that was removed before the clip existed. ASR is not perfect: a WARN means a human must
LISTEN to that word, it is not proof of a defect.
"""
import sys, re, json, subprocess, difflib, os, tempfile
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent

SENTENCE_END = ('؟', '?', '.', '!', ':', '\u061F')

SR = 16000
def load(path, t0=None, t1=None):
    cmd = ['ffmpeg', '-v', 'error']
    if t0 is not None: cmd += ['-ss', f'{t0:.3f}']
    if t1 is not None: cmd += ['-to', f'{t1:.3f}']
    cmd += ['-i', str(path), '-ac', '1', '-ar', str(SR), '-f', 's16le', '-']
    return np.frombuffer(subprocess.check_output(cmd), np.int16).astype(float) / 32768

TASH = re.compile('[\u064B-\u065F\u0670\u0640]')
def norm(s):
    s = TASH.sub('', s)
    s = re.sub('[أإآٱ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'[\W_]', '', s.lower())
_LEX = None
def lex():
    global _LEX
    if _LEX is None:
        try:
            d = json.loads((ROOT / 'tools' / 'tts_lexicon.json').read_text(encoding='utf-8'))
            _LEX = {str(k).lower(): v for k, v in d.items() if not str(k).startswith('_')}
        except Exception:
            _LEX = {}
    return _LEX

def phon_word(w):
    """Latin tech words are spoken in Arabic: compare the phonetic spelling the lip-sync script uses
    (tools/tts_lexicon.json), otherwise "Shorts" vs the ASR's "شورتز" scores 0.00 and reads as a clipped word."""
    key = re.sub(r'[^\w]', '', w).lower()
    return lex().get(key, w)

def words_of(text): return [w for w in (norm(phon_word(x)) for x in re.split(r'\s+', text)) if w]

_model = None
def asr(wav, model):
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        _model = WhisperModel(model, device='cpu', compute_type='int8')
    seg, _ = _model.transcribe(wav, language='ar', word_timestamps=True, beam_size=5)
    return [(w.start, w.end, w.word.strip()) for s in seg for w in s.words]

def env_ms(x, step=0.005):
    h = int(SR * step); n = len(x) // h
    return np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1)) * 1000, step

def end_score(last, tail_words):
    L = norm(phon_word(last)); T = ''.join(norm(w) for w in tail_words)
    if not L or not T: return 0.0
    return max(difflib.SequenceMatcher(None, L, T[-k:]).ratio() for k in range(max(2, len(L) - 1), len(L) + 3))

def cover_score(script_words, asr_words):
    if not script_words: return 1.0
    pool = [norm(w) for w in asr_words]
    return sum(any(difflib.SequenceMatcher(None, w, p).ratio() >= 0.72 for p in pool) for w in script_words) / len(script_words)

def signal_checks(x, label, final_clip=True):
    out = []; e, st = env_ms(x)
    if len(e) < 10: return [('FAIL', 'EDGES', f'{label}: clip too short')]
    if e[:4].max() > 25: out.append(('FAIL', 'EDGES', f'{label}: starts in speech (first 20 ms energy {e[:4].max():.0f}): cut mid-sound'))
    if final_clip and e[-4:].max() > 12: out.append(('FAIL', 'EDGES', f'{label}: ends in speech (last 20 ms energy {e[-4:].max():.0f}): last word cut off'))
    for i in range(len(e) - 4):
        if e[i] > 40 and e[i + 1:i + 4].max() < 6:
            kind = 'FAIL' if (len(e) - i) * st < 0.2 else 'WARN'
            out.append((kind, 'CLIFF', f'{label}: hard cut at {i * st:.2f}s (energy {e[i]:.0f} to {e[i+1:i+4].max():.0f} in 15 ms)'))
    return out

T45 = 5.6   # -45 dBFS in env_ms units (full scale = 1000)

def content_span(x):
    e, st = env_ms(x)
    nz = np.nonzero(e > 0.8)[0]        # above ~-62 dB: skips zero-padding and codec hush
    if len(nz) == 0: return None
    voiced = np.nonzero(e > T45)[0]    # the END value is the last VOICED frame: a padded or mostly-silent
    end = (voiced[-1] + 1) * st if len(voiced) else (nz[-1] + 1) * st  # tail (codec hush) must not move the cut point into the next scene
    return nz[0] * st, end

def lock(x, orig, t0, t1):
    seg = x[int(t0 * SR):int(t1 * SR)]
    if len(seg) < SR // 2: return None, 0.0
    n = 1 << (len(orig) + len(seg) - 1).bit_length()
    cc = np.fft.irfft(np.fft.rfft(orig, n) * np.fft.rfft(seg[::-1], n), n)[:len(orig)]
    k = int(np.argmax(cc))
    q = min(1.0, cc[k] / (np.linalg.norm(seg) * np.linalg.norm(orig[k:k + len(seg)]) + 1e-9))
    return (k - len(seg) + 1) / SR - t0, q   # offset such that clip local t -> orig t + offset

def speech_ms(eo, st, t0, t1):
    i0, i1 = max(0, int(t0 / st)), min(len(eo), int(t1 / st))
    if i1 <= i0: return 0, 0.0
    w = eo[i0:i1]
    return int((w > T45).sum() * st * 1000), 20 * np.log10(w.max() / 1000 + 1e-10)

def orig_checks(pdir, cfg, orig_path):
    orig = load(orig_path) if orig_path else None
    eo, st = (env_ms(orig) if orig is not None else (None, 0.005)); out = []
    for i, s in enumerate(cfg['scenes']):
        if not s.get('audio'): continue
        label = f'scene {i} ({Path(s["audio"]).name})'
        per = pdir / 'audio_src' / Path(s['audio']).name     # per-scene generation beats the full-file align when present
        _fx = {'intro_voice.wav': ROOT / 'assets' / 'intro' / 'intro_line.mp3',
               'outro_voice.wav': ROOT / 'assets' / 'outro' / 'outro_line.mp3'}.get(Path(s['audio']).name)
        fixed = _fx or Path('/nonexistent')
        if per.exists(): o, oe, qmin = load(per), None, 0.35
        elif fixed.exists(): o, oe, qmin = load(fixed), None, 0.35   # shared intro/outro checked against their canonical originals
        elif orig is not None: o, oe, qmin = orig, eo, 0.50  # full narration: same voice, other scenes -> demand a strong lock
        else: continue
        if oe is None: oe, _ = env_ms(o)
        x = load(pdir / s['audio']); span = content_span(x)
        if span is None: out.append(('FAIL', 'ORIG', f'{label}: clip is silent')); continue
        c0, c1 = span
        w = min(0.8, (c1 - c0) / 2)                          # short edge windows: a long window can span an internal silence trim and lock shifted
        off_t, q_t = lock(x, o, max(c0, c1 - w), c1)
        off_h, q_h = lock(x, o, c0, c0 + w)
        if off_t is None or off_h is None or min(q_t, q_h) < qmin:
            out.append(('WARN', 'ORIG', f'{label}: cannot align clip to the original (lock {q_h:.2f}/{q_t:.2f}): LISTEN to its first and last word by hand')); continue
        cut_end = off_t + c1; cut_start = off_h + c0
        ms_end, db_end = speech_ms(oe, st, cut_end, min(cut_end + 0.4, len(o) / SR))
        ms_start, db_start = speech_ms(oe, st, max(0.0, cut_start - 0.4), cut_start)
        if ms_end > 60: out.append(('FAIL', 'ORIG', f'{label}: clip ends inside speech: the original continues {ms_end} ms (peak {db_end:.0f} dB) after the clip content stops (orig ~{cut_end:.2f}s): last word cut, re-split from the original'))
        elif ms_end > 20: out.append(('WARN', 'ORIG', f'{label}: original has {ms_end} ms of low speech right after the clip end (orig ~{cut_end:.2f}s): LISTEN to the last word'))
        if ms_start > 60: out.append(('FAIL', 'ORIG', f'{label}: clip starts inside speech: the original has {ms_start} ms (peak {db_start:.0f} dB) before the clip content begins (orig ~{cut_start:.2f}s): first word cut, re-split from the original'))
        elif ms_start > 20: out.append(('WARN', 'ORIG', f'{label}: original has {ms_start} ms of low speech right before the clip start (orig ~{cut_start:.2f}s): LISTEN to the first word'))
    return out

def check_scene(label, wav, script_text, model, t0=None, t1=None):
    x = load(wav, t0, t1)
    res = signal_checks(x, label, final_clip=t0 is None)
    tmp = tempfile.mktemp(suffix='.wav')
    cmd = ['ffmpeg', '-y', '-v', 'error'] + (['-ss', f'{t0:.3f}'] if t0 is not None else []) + (['-to', f'{t1:.3f}'] if t1 is not None else []) + ['-i', str(wav), '-ac', '1', '-ar', str(SR), tmp]
    subprocess.run(cmd, check=True)
    ws = asr(tmp, model); os.remove(tmp)
    # ASR can hallucinate words into a silent or mostly-silent tail; nobody said them, so they must not
    # flip the END check. Keep only words that start at or before the last voiced frame (+0.1 s slack).
    _e, _st = env_ms(x); _voiced = np.nonzero(_e > T45)[0]
    t_last = (_voiced[-1] + 1) * _st if len(_voiced) else 0.0
    ws = [w for w in ws if w[0] <= t_last + 0.10]
    sw = words_of(script_text); heard = [w for _, _, w in ws]
    if not heard: return res + [('FAIL', 'COVER', f'{label}: nothing transcribed')], 'nothing heard'
    es = end_score(sw[-1], heard[-2:]) if sw else 1.0
    cs = cover_score(sw, heard)
    h2 = ' '.join(heard[-2:])
    if es < 0.55: res.append(('FAIL', 'END', f'{label}: last word "{sw[-1]}" not heard at the end (heard "{h2}", similarity {es:.2f}): LISTEN, likely clipped'))
    elif es < 0.80: res.append(('WARN', 'END', f'{label}: last word "{sw[-1]}" unclear (heard "{h2}", similarity {es:.2f}): LISTEN to the final syllable'))
    if cs < 0.70: res.append(('WARN', 'COVER', f'{label}: only {cs:.0%} of the script words were heard'))
    return res, f'end {es:.2f} cover {cs:.0%} heard-tail "{h2}"'

def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    pdir = Path(a[0]); model = a[a.index('--model') + 1] if '--model' in a else os.environ.get('WHISPER_MODEL', 'base')
    cfg = json.loads((pdir / 'config.json').read_text(encoding='utf-8'))
    final = Path(a[a.index('--final') + 1]) if '--final' in a else None
    tl = json.loads((pdir / 'build' / 'timeline.json').read_text()) if final else None
    narr = pdir / 'build' / 'narration.wav'
    if final and (cfg.get('music') or cfg.get('sfx')) and narr.exists():
        print(f'final has music/sfx: voice checks run on {narr} (final timing), not the mp4')
        final = narr
    orig = None
    if '--orig' in a: orig = Path(a[a.index('--orig') + 1])
    elif not final:
        for cand in (pdir / 'full.mp3', pdir / 'full.wav', pdir / 'full.m4a', pdir / 'audio' / 'full.mp3', pdir / 'audio' / 'full.wav'):
            if cand.exists(): orig = cand; break
    bad = warn = 0
    acts = None
    for cand in (pdir / 'content' / 'acts.json', ROOT / 'content' / 'acts.json'):
        if cand.exists():
            acts = json.loads(cand.read_text(encoding='utf-8'))
            acts = acts['acts'] if isinstance(acts, dict) and 'acts' in acts else acts
            break
    for i, s in enumerate(cfg['scenes']):
        if not s.get('audio') or not s.get('script'): continue
        sp = pdir / s['script']
        text = sp.read_text(encoding='utf-8') if sp.exists() else s['script']
        label = f'scene {i} ({Path(s["audio"]).name})'
        if final:
            t0 = tl['starts'][i] + tl['lead'][i] - 0.05; t1 = tl['starts'][i] + tl['durs'][i] - 0.05
            res, info = check_scene(label + ' in final', final, text, model, t0, t1)
        else:
            res, info = check_scene(label, pdir / s['audio'], text, model)
        print(f'{"OK  " if not res else "    "}{label}: {info}')
        for kind, code, msg in res:
            if kind == 'FAIL' and acts and i < len(acts) and code in ('END', 'EDGES', 'CLIFF'):
                text = (acts[i].get('text') or '').strip()
                if text and not text.endswith(SENTENCE_END):
                    kind = 'INFO'
                    msg += '  [act ends mid-sentence: the next act carries on, so this is the sentence boundary, not a lost word]'
            print(f'  {kind} {code}: {msg}'); bad += kind == 'FAIL'; warn += kind == 'WARN'
    if not final:
        has_src = any((pdir / 'audio_src' / Path(s.get('audio', '')).name).exists() for s in cfg['scenes'] if s.get('audio'))
        if (orig and orig.exists()) or has_src:
            print('orig comparison against ' + (str(orig) if orig else 'audio_src/ per-scene sources') + ':')
            for kind, code, msg in orig_checks(pdir, cfg, orig):
                print(f'  {kind} {code}: {msg}'); bad += kind == 'FAIL'; warn += kind == 'WARN'
        else:
            print('orig comparison skipped: no projects/<p>/full.mp3 (or use --orig PATH): when scenes are split from one full generation, keep it there so this check can compare')
    print(f'audio_complete_check: {bad} FAIL, {warn} WARN')
    sys.exit(1 if bad or (warn and '--strict' in a) else 0)

if __name__ == '__main__':
    main()
