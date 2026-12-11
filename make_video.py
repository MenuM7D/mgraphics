#!/usr/bin/env python3
"""One command from beats to video.   python3 make_video.py projects/<name> [options]

HyperFrames renders the film: the beats are HTML compositions in projects/<name>/scenes/, one per beat,
each with a GSAP timeline. This command mixes the audio, checks the beats, builds the HyperFrames project,
renders it, and checks the file that comes out.

Steps
  audio    per-beat narration -> build/timeline.json + build/audio.m4a          (engine/audio.py)
  words    Whisper word timings for word-synced captions and SFX               (tools/words_all.py)
  build    beats + palette + fonts + audio -> build/hf/ (a HyperFrames project) (engine/hfbuild.py)
  render   snapshot -> empty-region check -> hyperframes render -> out/<name>.mp4
  post     ffprobe the delivered file, record its hash, copy it to out/

Options
  --steps audio,words,build   run only some steps (default: all five)
  --snapshots 1.2,3.4         just snapshot the film at those seconds and measure them, no render
  --draft                     render at draft quality for iteration (default: delivery)
  --skip-gates                previews only; refused when RUNBOOK.card.json says final=true
  --gate-override "reason"    run the gates, record a written reason for ignoring a failure
"""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

from engine import common, audio as audio_mod
from engine.common import ROOT, log


def hf_bin():
    """The HyperFrames CLI. Pinned in docs/TOOLCHAIN.md; installed per machine, never vendored."""
    for c in (shutil.which("hyperframes"), str(Path.home() / ".local" / "node_modules" / ".bin" / "hyperframes")):
        if c and Path(c).exists():
            return c
    sys.exit("hyperframes is not installed on this machine: npm install --prefix ~/.local hyperframes@0.10.20 "
             "(see docs/TOOLCHAIN.md)")


def step_audio(cfg, pdir, build): return audio_mod.build(cfg, pdir, build)


def voiced(cfg, pdir):
    """Beats that have spoken text (a silent beat has an empty script)."""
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
    if not v: log('words: no voiced beats, skipped'); return
    need = [i for i in v if not (build / 'words' / f'a{i+1}.json').exists() or (build / 'words' / f'a{i+1}.json').stat().st_mtime < (build / 'audio' / f'a{i+1}.wav').stat().st_mtime]
    if need:
        r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'words_all.py'), str(pdir / 'config.json')])
        bad = [i + 1 for i in v if not (build / 'words' / f'a{i+1}.json').exists() or (build / 'words' / f'a{i+1}.json').read_text().strip() in ('', '[]')]
        if r.returncode or bad: sys.exit(f'words: no word timings for beats {bad}. Word-synced captions and SFX would be unsynced. Install faster-whisper (pip install faster-whisper) and re-run; do not skip.')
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
            log('words: re-transcribing beats', [t[0] for t in thin], '- the stored timings do not explain the audio')
            for t in thin: (build / 'words' / f'a{t[0]}.json').unlink(missing_ok=True)
            subprocess.run([sys.executable, str(ROOT / 'tools' / 'words_all.py'), str(pdir / 'config.json')])
        else:
            sys.exit('words: ' + '; '.join(f'beat {t[0]} {t[1]}' for t in thin) +
                     '. Word-synced captions and SFX would land in the wrong place. Re-run this step; do not hand-edit the timings.')


def voiceover_gate(cfg, pdir, build):
    """The synthesiser is the one thing that can quietly eat a word. Transcribe what we are about to build and diff
    it against the script we wrote, beat by beat, using the timings the words step already produced."""
    import subprocess as sp
    bad = []
    for i in voiced(cfg, pdir):
        wj = build / 'words' / f'a{i+1}.json'
        sc = pdir / cfg['scenes'][i]['script']
        if not (wj.exists() and sc.exists()):
            continue
        r = sp.run([sys.executable, str(ROOT / 'tools' / 'script_diff.py'), str(build / 'audio' / f'a{i+1}.wav'), str(sc),
                    '--words', str(wj), '--json'], capture_output=True, text=True)
        try:
            res = json.loads(r.stdout)
        except Exception:
            bad.append(f'beat {i+1}: the voiceover diff produced no result'); continue
        cover = res.get('coverage') or 0
        log(f"voiceover beat {i+1}: {100 * cover:.1f}% of the script's letters heard"
            + (f", longest dropped run {res['longest_dropped_run']}" if res.get('longest_dropped_run') else ""))
        if cover < 0.80 or (res.get('longest_dropped_run') or 0) >= 2:
            bad.append(f"beat {i+1}: script words missing from the narration "
                       f"({', '.join(w['word'] for w in res.get('weak', [])[:6])})")
    if bad:
        sys.exit('VOICEOVER GATE: ' + '; '.join(bad) + '. Re-record or fix the script; do not build a cut around a '
                 'word the synthesiser swallowed.')
    if voiced(cfg, pdir):
        log('voiceover gate: every script word is in the narration')


def gates(cfg, pdir, build, skip):
    """Gates that are in this repo run and block the render. A gate whose tool is not here yet is named loudly and
    skipped, never silently passed."""
    checks = [('preflight pre_render', ['tools/preflight_verdict.py', 'tools/preflight.py'], 'preflight_verdict.py', 'pre_render'),
              ('audio tail', ['tools/audio_tail_check.py'], 'audio_tail_check.py', None),
              ('audio completeness', ['tools/audio_complete_check.py'], 'audio_complete_check.py', None)]
    problems, absent = [], []
    silent = not voiced(cfg, pdir)
    for label, needed, entry, stage in checks:
        if silent and label == 'audio completeness':
            log('audio completeness: no spoken beats in this project, nothing to transcribe')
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
        log('GATES NOT IN THIS REPO, not checked:', ', '.join(absent))
    if problems and not skip: sys.exit('GATE: ' + '; '.join(problems) + '. Fix the beats, or --skip-gates for a preview.')
    if problems: log('WARNING gates failed but skipped (preview only):', '; '.join(problems))


def beat_law(cfg, tl, st):
    """The cut is the grammar: every beat 1.5-2.5 s with a deliberate transition, unless the film declares a hold.
    A beat outside the range is a number to look at, not a taste argument."""
    beat = st.get('beat') or {}
    lo, hi = (beat.get('range_s') or [1.5, 2.5])[:2]
    holds = {int(i) for i in (beat.get('holds') or [])}
    rows = []
    for i, d in enumerate(tl['durs']):
        flag = ''
        if i not in holds and not (lo - 0.05 <= d <= hi + 0.05):
            flag = f'  OUT OF RANGE ({lo}-{hi} s)'
        rows.append(f'  beat {i + 1:02d}  {d:5.2f} s{flag}')
    log('beats:\n' + '\n'.join(rows))
    off = [i + 1 for i, d in enumerate(tl['durs']) if i not in holds and not (lo - 0.05 <= d <= hi + 0.05)]
    if off:
        log(f'beat law: beats {off} sit outside {lo}-{hi} s. Cut the narration or declare the hold in style.json beat.holds.')
    return off


def snapshot_times(tl):
    """One frame per beat, a third of the way in: late enough for the entrance to land, early enough to see the hold."""
    return [round(tl['starts'][i] + 0.34 * tl['durs'][i], 2) for i in range(len(tl['durs']))]


def step_snapshots(hf, build, times, limits, label='snapshots', excuses=None, tl=None):
    """Snapshot every beat and measure it. Mandatory: a beat that fails fails the build, unless that beat
    itself carries a written empty_region_ok reason in config.json."""
    excuses = excuses or {}
    if tl is None:
        tl = json.loads((build / 'timeline.json').read_text(encoding='utf-8'))
    snap = build / 'snapshots'
    if snap.exists(): shutil.rmtree(snap)
    r = subprocess.run([hf_bin(), 'snapshot', str(hf), '--at', ','.join(str(t) for t in times), '-o', str(snap)],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit('snapshot failed:\n' + (r.stdout or '') + (r.stderr or ''))
    cmd = [sys.executable, str(ROOT / 'tools' / 'empty_region_check.py'), str(snap), '--json',
           '--max-share', str(limits.get('max_share', 0.45)), '--max-strip', str(limits.get('max_strip', 96))]
    log(f'empty-region check ({label}):')
    c = subprocess.run(cmd, capture_output=True, text=True)
    try:
        res = json.loads(c.stdout)
    except Exception:
        print(c.stdout, c.stderr)
        sys.exit('empty-region check produced no measurement; refusing to render unmeasured')
    print(f"{'frame':26s} {'beat':>5s} {'empty cols':>11s} {'left':>7s} {'right':>7s}")
    failed = []
    import re as _re
    def beat_of(fn, tl):
        m2 = _re.search(r'-at-([\d.]+)s', fn)
        if not m2:
            return 0
        t = float(m2.group(1))
        for i in range(len(tl['durs'])):
            if tl['starts'][i] <= t < tl['starts'][i] + tl['durs'][i] + 1e-6:
                return i + 1
        return len(tl['durs'])
    for i, f in enumerate(res['frames']):
        beat = beat_of(f['file'], tl)
        why = '; '.join(f['why'])
        mark = ''
        if why:
            if excuses.get(beat):
                mark = f'  declared: {excuses[beat][:60]}'
            else:
                failed.append(beat); mark = '  FAIL'
        print(f"{f['file']:26s} {beat:5d} {100 * f['empty_share']:10.1f}% {f['left_strip']:6d}px {f['right_strip']:6d}px"
              + (('  ' + why) if why else '') + mark)
    if failed:
        log(f'EMPTY REGION: beats {failed} have more dead columns or a wider dead edge strip than style.json allows '
            f'(max {100 * limits.get("max_share", 0.45):.0f}% empty columns, {limits.get("max_strip", 96)} px strips). '
            'Fill the frame, or declare it on that beat with empty_region_ok and a written reason.')
        return False, snap
    return True, snap


def step_build(cfg, pdir, build):
    from engine import hfbuild
    return hfbuild.build(cfg, pdir, build)


def clear_stale_render_lock():
    """HyperFrames serialises renders behind a lock file. A killed render leaves it behind and the next render
    waits on it silently, so say it out loud and clear it when nothing is actually rendering."""
    lock = Path.home() / '.cache' / 'hyperframes' / 'locks' / 'render.lock'
    if not lock.exists():
        return
    live = subprocess.run(['pgrep', '-f', 'hyperframes.mjs render'], capture_output=True, text=True).stdout.strip()
    if live:
        log(f'render lock held by a live render (pids {live.replace(chr(10), " ")}) - this render will wait for it')
        return
    log(f'stale render lock found at {lock} with no render running: clearing it (a killed render left it)')
    lock.unlink(missing_ok=True)


def step_render(cfg, pdir, build, name, st, draft):
    """Snapshot and measure first, then render the whole film in one pass."""
    hf = build / 'hf'
    tl = json.loads((build / 'timeline.json').read_text(encoding='utf-8'))
    ex = st.get('export') or {}
    fr = st.get('frame') or {}
    fps = int(fr.get('fps', cfg.get('fps', 60)))
    limits = ((st.get('checks') or {}).get('empty_region') or {})
    excuses = {i + 1: str(sc.get('empty_region_ok')).strip() for i, sc in enumerate(cfg['scenes'])
               if str(sc.get('empty_region_ok') or '').strip()}
    for b, why in excuses.items():
        if len(why) < 12:
            sys.exit(f'beat {b}: empty_region_ok needs a real written reason (12+ chars), not {why!r}')
    ok, snap = step_snapshots(hf, build, snapshot_times(tl), limits, excuses=excuses, tl=tl)
    if not ok:
        sys.exit(f'EMPTY REGION: the beats named above are outside the channel limits; frames are in {snap.relative_to(ROOT)}. '
                 'Fix the beat; do not render past it.')
    out = pdir / 'out'; out.mkdir(exist_ok=True); mp4 = out / f'{name}.mp4'
    quality = 'draft' if draft else 'delivery'
    clear_stale_render_lock()
    cmd = [hf_bin(), 'render', str(hf), '-f', str(fps), '-q', quality,
           '--video-bitrate', str(ex.get('bitrate', '12M')), '--max-bitrate', str(ex.get('maxrate', '12M')),
           '--keyframe-interval', str(ex.get('gop_seconds', 2)), '-o', str(mp4), '--strict']
    log('render:', ' '.join(cmd[1:]))
    r = subprocess.run(cmd, capture_output=True, text=True)
    tail = ((r.stdout or '') + (r.stderr or '')).strip().splitlines()
    for line in tail[-12:]:
        print(line)
    if r.returncode:
        sys.exit('render failed (hyperframes exit %d)' % r.returncode)
    return mp4


def log_metric(pdir, name, met):
    """Publish the number next to the film, in the style log, so the trend is visible video to video."""
    line = (f"- `{name}`: cut / in-beat motion **{met['ratio']}x**, "
            f"**{100 * (met['cut_share'] or 0):.1f}%** of all movement at the cuts "
            f"({met['cuts']} cuts, {met['frames']} frames)")
    p = ROOT / 'docs' / 'STYLE_LOG.md'
    s = p.read_text(encoding='utf-8')
    if '## Cut versus motion' not in s:
        s = s.rstrip() + "\n\n## Cut versus motion\n\nMeasured on the exported file by `tools/cut_motion_check.py`. Published, not enforced.\n\n"
    keep = [l for l in s.splitlines() if not l.startswith(f"- `{name}`:")]
    s = "\n".join(keep).rstrip() + "\n" + line + "\n"
    p.write_text(s, encoding='utf-8')


def step_post(cfg, pdir, build, name, st):
    """Probe the file the renderer wrote. Every number here comes off the delivered mp4, not off the settings."""
    mp4 = pdir / 'out' / f'{name}.mp4'
    if not mp4.exists():
        sys.exit(f'post: {mp4} does not exist, the render did not produce a file')
    fr = st.get('frame') or {}
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(mp4)],
                                   capture_output=True, text=True).stdout)
    v = next((s for s in pr['streams'] if s['codec_type'] == 'video'), {})
    a = next((s for s in pr['streams'] if s['codec_type'] == 'audio'), {})
    got = {'codec': v.get('codec_name'), 'profile': v.get('profile'), 'pix_fmt': v.get('pix_fmt'),
           'size': f"{v.get('width')}x{v.get('height')}", 'fps': v.get('r_frame_rate'),
           'colour': f"{v.get('color_space')}/{v.get('color_primaries')}/{v.get('color_transfer')}/{v.get('color_range')}",
           'audio': f"{a.get('codec_name')} {a.get('sample_rate')} Hz {a.get('channels')} ch",
           'duration': round(float(pr['format'].get('duration', 0)), 2),
           'bytes': int(pr['format'].get('size', 0))}
    log('delivered:', json.dumps(got))
    want_size = f"{fr.get('w', 1080)}x{fr.get('h', 1920)}"
    problems = []
    if got['size'] != want_size: problems.append(f"size {got['size']} is not {want_size}")
    if got['pix_fmt'] != 'yuv420p': problems.append(f"pix_fmt {got['pix_fmt']} is not yuv420p")
    if str(got['profile'] or '').lower() != 'high': problems.append(f"H.264 profile {got['profile']} is not High")
    if got['codec'] != 'h264': problems.append(f"codec {got['codec']} is not h264")
    if a.get('codec_name') != 'aac': problems.append('no AAC audio stream in the file')
    total = json.loads((build / 'timeline.json').read_text(encoding='utf-8'))['total']
    if abs(got['duration'] - total) > 0.12: problems.append(f"duration {got['duration']} s is not the film's {total} s")
    tl = json.loads((build / 'timeline.json').read_text(encoding='utf-8'))
    cm = subprocess.run([sys.executable, str(ROOT / 'tools' / 'cut_motion_check.py'), str(mp4),
                         '--fps', str(tl['fps']), '--beats', ','.join(str(x) for x in tl['starts'][1:]), '--json'],
                        capture_output=True, text=True)
    if cm.returncode == 0 and cm.stdout.strip():
        met = json.loads(cm.stdout)
        log(f"cut vs motion: {met['ratio']}x in-beat motion, {100 * (met['cut_share'] or 0):.1f}% of all movement at the cuts "
            f"({met['cuts']} cuts, {met['frames']} frames)")
        log_metric(pdir, name, met)
    else:
        log('cut vs motion: not measured (' + (cm.stderr or '').strip().splitlines()[-1] + ')')
    # An interaction declares what it hits and what changes. The delivered file has to show that change: the contact
    # time comes from the interaction plan and the beat's start, and the beat names the region where the consequence
    # reads. An interaction whose consequence never happens is choreography with a JSON file next to it.
    sys.path.insert(0, str(ROOT / 'tools')); import probe_render
    from engine.interact import plan as interact_plan
    for i, sc in enumerate(cfg['scenes']):
        comp = sc.get('comp')
        if not comp or not (pdir / comp).exists():
            continue
        ip = interact_plan((pdir / comp).read_text(encoding='utf-8'))
        if not ip:
            continue
        reg = sc.get('consequence_region')
        if not reg:
            problems.append(f'beat {i + 1}: an interaction needs consequence_region [x,y,w,h] so its consequence can be '
                            f'measured on the delivered file')
            continue
        t0 = round(tl['starts'][i] + ip['fall'], 3)
        t1 = round(t0 + ip['consequence'] + 0.12, 3)
        region = ','.join(str(int(v)) for v in reg)
        fails = probe_render.motion(mp4, f'{t0}:{t1}', region=region)
        if fails:
            problems += [f'beat {i + 1}: the interaction shows no consequence ({f.split(": ", 1)[-1]})' for f in fails]
        else:
            log(f"interaction: beat {i + 1} consequence moves in {reg} between {t0} and {t1} s")
    sys.path.insert(0, str(ROOT / 'tools')); import derived_hash
    log('derived record', derived_hash.write_record(pdir, mp4))
    exports = ROOT / 'out'; exports.mkdir(exist_ok=True); shutil.copyfile(mp4, exports / mp4.name)
    log('export:', exports / mp4.name, f'{got["bytes"] / 1e6:.1f} MB')
    if problems:
        log('POST CHECK: ' + '; '.join(problems))
    else:
        log('POST CHECK: ok')
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('config')
    ap.add_argument('--steps', default='audio,words,build,render,post')
    ap.add_argument('--snapshots', help='comma-separated seconds: snapshot + measure only, no render')
    ap.add_argument('--draft', action='store_true', help='draft quality render for iteration')
    ap.add_argument('--skip-gates', action='store_true', help='render despite failed gates for previews only; refused when the card says final=true')
    ap.add_argument('--gate-override', metavar='REASON', help='run the gates, ignore a failure, and record this written reason in build/gate_override.json')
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
    st = json.loads((pdir / 'style.json').read_text(encoding='utf-8')) if (pdir / 'style.json').exists() else {}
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
    errs, warns = style_check.check(cfg, name, st)
    if cfg.get('enforce_style') and errs: sys.exit('STYLE LOG: ' + '; '.join(errs) + ' -> change it (docs/STYLE_LOG.md)')
    for w in errs + warns: log('style warning:', w)
    if 'audio' in steps: step_audio(cfg, pdir, build)
    if 'words' in steps:
        step_words(cfg, pdir, build)
        voiceover_gate(cfg, pdir, build)
    if 'build' in steps: step_build(cfg, pdir, build)
    if a.snapshots:
        hf = build / 'hf'
        times = [float(t) for t in a.snapshots.split(',')]
        exc = {i + 1: str(sc.get('empty_region_ok')).strip() for i, sc in enumerate(cfg['scenes'])
               if str(sc.get('empty_region_ok') or '').strip()}
        ok, snap = step_snapshots(hf, build, times, ((st.get('checks') or {}).get('empty_region') or {}),
                                  'asked for', excuses=exc)
        log('frames in', snap.relative_to(ROOT))
        return
    if 'render' in steps:
        tl = json.loads((build / 'timeline.json').read_text(encoding='utf-8'))
        beat_law(cfg, tl, st)
        gates(cfg, pdir, build, a.skip_gates or bool(a.gate_override))
        step_render(cfg, pdir, build, name, st, a.draft)
    if 'post' in steps and (pdir / 'out' / f'{name}.mp4').exists():
        problems = step_post(cfg, pdir, build, name, st)
        if problems and card.get('final'):
            sys.exit('POST CHECK failed on a final: ' + '; '.join(problems))


if __name__ == '__main__':
    main()
