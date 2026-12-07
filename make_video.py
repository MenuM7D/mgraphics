#!/usr/bin/env python3
"""One command from config to video.   python3 make_video.py projects/<name>/config.json [options]

Steps (all repo-relative, outputs go to projects/<name>/build/ and projects/<name>/out/):
  audio    per-scene audio -> build/timeline.json + build/audio.m4a            (engine/audio.py)
  words    Whisper word timings of every voiced scene -> build/words/aN.json    (tools/words_all.py; runs automatically)
  build    assemble build/video.html (engine + project.js + caption style)
  render   frames -> build/frames/fNNNNN.jpg (resumable, N workers)            (engine/render.py)
  encode   H.264 yuv420p + AAC mp4 -> out/<name>.mp4, then ffprobe check
Options: --steps audio,words,build   run only some steps (default: all)
         --frames A:B   render only that frame range (preview), skips encode
         --every N      render every Nth frame only (contact sheets), skips encode
         --workers N    parallel Chrome workers (default 2)
         --sheet        after rendering, write out/<name>_sheet.png (a frame every 0.5 s)
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
from engine import common, audio as audio_mod
from engine.common import ROOT, log

def step_audio(cfg, pdir, build): return audio_mod.build(cfg, pdir, build)

def voiced(cfg, pdir):
    """Scenes that have spoken text (a silent / no-voice scene has an empty script)."""
    out = []
    for i, s in enumerate(cfg['scenes']):
        t = s['text'] if 'text' in s else (pdir / s['script']).read_text(encoding='utf-8') if 'script' in s else ''
        if t.strip(): out.append(i)
    return out

def words_cover(wav, words):
    """How much of the speech in a clip the word timings explain: (covered share, biggest gap between words, speech span).
    A truncated Whisper result (4 words for 8.5 s of speech) leaves the word-synced captions and SFX without anchors, and the
    timing gates only see the symptom later; this measures the cause at the step that produces the data."""
    import wave
    import numpy as np
    try:
        w = wave.open(str(wav)); n, sr = w.getnframes(), w.getframerate(); raw = w.readframes(n); w.close()
    except Exception:
        return None
    a = np.frombuffer(raw, dtype=np.int16).astype('float32') / 32768.0
    if a.ndim > 1: a = a.mean(1)
    if not sr or not len(a) or not words: return None
    fr = max(1, int(sr * 0.02)); loud = []
    for k in range(0, len(a) - fr, fr):
        seg = a[k:k + fr]
        if float(np.sqrt((seg * seg).mean())) > 0.02: loud.append(k / sr)
    if not loud: return None
    span = loud[-1] - loud[0]
    if span < 0.5: return None
    covered = sum(max(0.0, min(b['end'], loud[-1]) - max(b['start'], loud[0])) for b in words)
    gaps = [b['start'] - a2['end'] for a2, b in zip(words, words[1:])]
    return covered / span, (max(gaps) if gaps else 0.0), span


def step_words(cfg, pdir, build):
    """Word timings drive the word-synced captions and the word-anchored SFX. Without them those fall back to a rough spread
    inside the phrase window, so this step is automatic."""
    v = voiced(cfg, pdir)
    if not v: log('words: no voiced scenes, skipped'); return
    need = [i for i in v if not (build / 'words' / f'a{i+1}.json').exists() or (build / 'words' / f'a{i+1}.json').stat().st_mtime < (build / 'audio' / f'a{i+1}.wav').stat().st_mtime]
    if need:
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'words_all.py'), str(pdir / 'config.json')])
        bad = [i + 1 for i in v if not (build / 'words' / f'a{i+1}.json').exists() or (build / 'words' / f'a{i+1}.json').read_text().strip() in ('', '[]')]
        if r.returncode or bad: sys.exit(f'words: no word timings for scenes {bad}. Word-synced captions and SFX would be unsynced. Install faster-whisper (pip install faster-whisper) and re-run; do not skip.')
    else:
        log('words: up to date')
    # A words file that exists but explains only a fraction of the speech is worse than a missing one: it passes every check
    # upstream and shows up as captions and SFX landing in the wrong place. Re-transcribe the offenders once, then stop if they stay short.
    for attempt in (1, 2):
        thin = []
        for i in v:
            f = build / 'words' / f'a{i+1}.json'; wav = build / 'audio' / f'a{i+1}.wav'
            try: ws = json.loads(f.read_text(encoding='utf-8'))
            except Exception: thin.append((i + 1, 'unreadable', 0.0, 0.0)); continue
            m = words_cover(wav, ws) if wav.exists() else None
            if m and (m[0] < 0.35 or m[1] > 2.0): thin.append((i + 1, 'covers %.2f of the speech, %.2f s gap' % (m[0], m[1]), m[0], m[1]))
        if not thin: break
        if attempt == 1:
            log('words: re-transcribing scenes', [t[0] for t in thin], '- the stored timings do not explain the audio')
            for t in thin: (build / 'words' / f'a{t[0]}.json').unlink(missing_ok=True)
            subprocess.run([sys.executable, str(ROOT / 'tools' / 'words_all.py'), str(pdir / 'config.json')])
        else:
            sys.exit('words: ' + '; '.join(f'scene {t[0]} {t[1]}' for t in thin) +
                     '. Word-synced captions and SFX would land in the wrong place. Re-run this step; do not hand-edit the timings.')

def gates(cfg, pdir, build, skip):
    """Gates that are in this repo run and block the render. A gate whose tool is not here yet is named loudly and
    skipped, never silently passed: this repo takes gates in one at a time, and TAKEN.md records each arrival."""
    checks = [('preflight pre_render', ['tools/preflight_verdict.py', 'tools/preflight.py'], 'preflight_verdict.py', 'pre_render'),
              ('audio tail', ['tools/audio_tail_check.py'], 'audio_tail_check.py', None),
              ('audio completeness', ['tools/audio_complete_check.py'], 'audio_complete_check.py', None)]
    problems, absent = [], []
    silent = not voiced(cfg, pdir)
    for label, needed, entry, stage in checks:
        if silent and label == 'audio completeness':
            log('audio completeness: no spoken scenes in this project, nothing to transcribe')
            continue
        if not all((ROOT / n).exists() for n in needed):
            absent.append(label)
            continue
        if label == 'preflight pre_render':
            r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'preflight_verdict.py'), str(pdir), '--stage', stage, '--budget', '600'], capture_output=True, text=True)
            print((r.stdout or '').strip()); print((r.stderr or '').strip())
            if r.returncode:
                problems.append('preflight pre_render has no PASS verdict for the current files (tools/preflight_verdict.py projects/<p>); run it again to finish the stage, then re-run this command')
        else:
            r = subprocess.run([sys.executable, str(ROOT / 'tools' / entry), str(pdir)], capture_output=True, text=True)
            print(r.stdout.strip())
            if r.returncode:
                if 'faster_whisper' in (r.stderr or ''):
                    log('audio completeness check skipped: faster-whisper not installed here, run it where it is before publishing')
                else:
                    problems.append(f'{label} check failed (tools/{entry})')
    if absent:
        log('GATES NOT IN THIS REPO YET (see TAKEN.md), not checked:', ', '.join(absent))
    if problems and not skip: sys.exit('GATE: ' + '; '.join(problems) + '. Fix the config, or --skip-gates for a preview.')
    if problems: log('WARNING gates failed but skipped (preview only):', '; '.join(problems))


def caption_assets(cfg, pdir, build):
    """Caption style library wiring: copy the project's style module (and its font) into build/ and return the word-level
    phrase timings it draws from. A project without theme.caption_style keeps the engine's plain html captions."""
    from engine import captions as cap_mod
    sid = (cfg.get('theme') or {}).get('caption_style')
    if not sid:
        (build / 'caption_style.js').write_text('window.CAPSTYLE=null;\n'); return None
    reg = json.loads((ROOT / 'captions' / 'registry.json').read_text(encoding='utf-8'))
    ent = next((x for x in reg['styles'] if x['id'] == sid), None)
    if not ent: sys.exit(f'caption style {sid!r} is not in captions/registry.json (add it there, see captions/README.md)')
    mod = ROOT / 'captions' / ent['folder'] / 'caption.js'
    if not mod.exists(): sys.exit(f'caption style {sid}: {mod.relative_to(ROOT)} does not exist, so the engine has no module to draw it')
    shutil.copyfile(mod, build / 'caption_style.js')
    font = ROOT / 'captions' / 'vendor' / 'cairo-arabic-wght-normal.woff2'
    if font.exists(): shutil.copyfile(font, build / 'caption_font.woff2')
    caps = cap_mod.build(cfg, pdir, build)
    log('captions:', sid, 'phrases per scene', [len(c) if c else 0 for c in (caps or [])])
    return caps


def step_build(cfg, pdir, build):
    tl = json.loads((build / 'timeline.json').read_text())
    tl.pop('words', None)   # legacy kinetic-captions key; engine no longer reads it
    tl['caps'] = caption_assets(cfg, pdir, build)   # caption style word timings (None = plain html captions)
    (build / 'timeline.json').write_text(json.dumps(tl))   # project.js reads it from disk below
    for f in ('engine.js', 'engine.css', 'effects.js', 'moves.js'): shutil.copyfile(ROOT / 'engine' / f, build / f)
    shutil.copyfile(ROOT / 'engine' / 'template.html', build / 'video.html')
    proj = dict(cfg)
    (build / 'project.js').write_text('const PROJECT=' + json.dumps(proj, ensure_ascii=False) + ';\nconst CFG=' + (build / 'timeline.json').read_text() + ';')
    log('build ok:', build / 'video.html')

def run_render(build, a, b, step, workers):
    out = build / 'frames'; out.mkdir(exist_ok=True)
    rng = list(range(a, b, step)); chunk = (len(rng) + workers - 1) // workers
    ps = []
    for w in range(workers):
        part = rng[w * chunk:(w + 1) * chunk]
        if not part: continue
        ps.append(subprocess.Popen([sys.executable, '-m', 'engine.render', str(build), str(part[0]), str(part[-1] + 1), str(step), str(out)], cwd=ROOT))
    for p in ps: p.wait()
    missing = [f for f in rng if not (out / f'f{f:05d}.jpg').exists()]
    log('rendered', len(rng) - len(missing), '/', len(rng), 'frames; missing', len(missing))
    return missing

def step_encode(cfg, pdir, build, name):
    """Final encode. Settings come from the project's style.json when it has one (the channel file), else docs/EXPORT.md."""
    style = json.loads((pdir / 'style.json').read_text(encoding='utf-8')) if (pdir / 'style.json').exists() else {}
    ex = style.get('export', {})
    cfg = dict(cfg)
    cfg.setdefault('vbitrate', ex.get('bitrate', '10M')); cfg['vmaxrate'] = ex.get('maxrate', cfg.get('vmaxrate', '12M'))
    cfg['preset'] = ex.get('preset', cfg.get('preset', 'medium'))
    tl = json.loads((build / 'timeline.json').read_text()); fps = tl['fps']
    out = pdir / 'out'; out.mkdir(exist_ok=True); mp4 = out / f'{name}.mp4'
    vf = 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p'
    rate = ['-b:v', str(cfg.get('vbitrate', '10M'))]
    if 'crf' in cfg: rate = ['-crf', str(cfg['crf'])]
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps), '-i', str(build / 'frames' / 'f%05d.jpg'), '-i', str(build / 'audio.m4a'),
           '-vf', vf, '-c:v', 'libx264', '-profile:v', 'high', '-preset', str(cfg.get('preset', 'medium'))] + rate + [
           '-maxrate', str(cfg.get('vmaxrate', '12M')), '-bufsize', '20M', '-g', str(int(fps) * 2),
           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
           '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', '-shortest', str(mp4)]
    subprocess.run(cmd, check=True)
    log(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,profile,pix_fmt,width,height,r_frame_rate,bit_rate,color_space,color_primaries,color_transfer,color_range', '-of', 'csv=p=0', str(mp4)], capture_output=True, text=True).stdout.strip())
    sys.path.insert(0, str(ROOT / 'tools')); import derived_hash; log('derived record', derived_hash.write_record(pdir, mp4))
    exports = ROOT / 'out'; exports.mkdir(exist_ok=True); shutil.copyfile(mp4, exports / mp4.name)
    log('export:', exports / mp4.name)
    mb = mp4.stat().st_size / 1e6; log(f'{mp4} {mb:.1f} MB (no size target for finals; agent-to-main transfer: split in 14 MB parts, see docs/EXPORT.md)')

def step_sheet(build, pdir, name, fps):
    out = pdir / 'out'; out.mkdir(exist_ok=True)
    fr = sorted((build / 'frames').glob('f*.jpg'))
    pick = [f for f in fr if int(f.stem[1:]) % max(1, fps // 2) == 0]
    cols = 8; rows = (len(pick) + cols - 1) // cols; tw, th = 135, 240
    sh = Image.new('RGB', (cols * tw, rows * th), (0, 0, 0))
    for i, f in enumerate(pick): sh.paste(Image.open(f).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    sh.save(out / f'{name}_sheet.png'); log('sheet:', out / f'{name}_sheet.png')

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('config'); ap.add_argument('--steps', default='audio,words,build,render,encode')
    ap.add_argument('--frames'); ap.add_argument('--every', type=int, default=1); ap.add_argument('--workers', type=int, default=2); ap.add_argument('--sheet', action='store_true'); ap.add_argument('--skip-gates', action='store_true', help='render despite failed gates for previews only; refused when the card says final=true')
    ap.add_argument('--gate-override', metavar='REASON', help='run the gates, ignore a failure, and record this written reason in build/gate_override.json; the reason is shown in the delivery report')
    a = ap.parse_args()
    # One command: give it a project directory and it generates the config from gen_config.py if it has to.
    arg = Path(a.config)
    if arg.is_dir() or (arg.suffix != '.json' and not arg.exists()):
        pdir = arg if arg.is_absolute() else (Path.cwd() / arg)
        if not (pdir / 'config.json').exists():
            if not (pdir / 'gen_config.py').exists():
                sys.exit(f'{pdir} has no config.json and no gen_config.py, so there is nothing to build')
            log('generating config:', pdir / 'gen_config.py')
            subprocess.run([sys.executable, str(pdir / 'gen_config.py')], check=True)
        a.config = str(pdir / 'config.json')
    cfg, pdir, build = common.load_project(a.config); name = cfg.get('name', pdir.name)
    card = json.loads((pdir / 'RUNBOOK.card.json').read_text()) if (pdir / 'RUNBOOK.card.json').exists() else {}
    if a.skip_gates and card.get('final'):
        sys.exit('--skip-gates is refused: RUNBOOK.card.json says final=true. Fix the gates, or use --gate-override "reason" (the reason is shown in the delivery report and the owner decides).')
    if a.gate_override:
        if len(a.gate_override.strip()) < 12: sys.exit('--gate-override needs a real written reason (min 12 chars)')
        build.mkdir(exist_ok=True)
        (build / 'gate_override.json').write_text(json.dumps({'reason': a.gate_override.strip(), 'time': __import__('datetime').datetime.now().isoformat(timespec='seconds')}, ensure_ascii=False, indent=1))
        log('GATE OVERRIDE armed:', a.gate_override.strip())
    steps = a.steps.split(',')
    sys.path.insert(0, str(ROOT / 'tools')); import style_check
    errs, warns = style_check.check(cfg, name)
    if cfg.get('enforce_style') and errs: sys.exit('STYLE LOG: ' + '; '.join(errs) + ' -> change it (docs/STYLE_LOG.md)')
    for w in errs + warns: log('style warning:', w)
    if 'audio' in steps: step_audio(cfg, pdir, build)
    if 'words' in steps: step_words(cfg, pdir, build)
    if 'build' in steps: step_build(cfg, pdir, build)
    if 'render' in steps:
        gates(cfg, pdir, build, a.skip_gates or bool(a.gate_override))
        tl = json.loads((build / 'timeline.json').read_text()); N = int(tl['total'] * tl['fps'])
        fa, fb = (map(int, a.frames.split(':')) if a.frames else (0, N))
        missing = run_render(build, fa, fb, a.every, a.workers)
        if missing and not a.frames and a.every == 1: sys.exit('frames missing, re-run the same command to resume')
        if a.sheet or a.frames or a.every > 1: step_sheet(build, pdir, name, tl['fps'])
        if 'encode' in steps and not a.frames and a.every == 1:
            step_encode(cfg, pdir, build, name)
            if card.get('final'):
                mp4 = pdir / 'out' / f'{name}.mp4'
                r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'preflight.py'), str(pdir), '--stage', 'pre_delivery', '--final', str(mp4), '--report', str(pdir / 'out' / 'REPORT.md')], capture_output=True, text=True)
                print((r.stdout or '').strip()); print((r.stderr or '').strip())
                if r.returncode: sys.exit('DELIVERY GATES FAILED: see out/REPORT.md. Fix them or re-run with --gate-override "reason" (the owner decides); do not send until every gate ticks.')
                log('pre_delivery gates PASS; report at', pdir / 'out' / 'REPORT.md')
if __name__ == '__main__': main()

