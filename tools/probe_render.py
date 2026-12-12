#!/usr/bin/env python3
"""Render probe: a produced file has to match what the channel says it is.

    python3 tools/probe_render.py <file.mp4> [--expect-duration S] [--max-mb N] [--expect-motion T0:T1]
                                    [--expect-motion-region X,Y,W,H]
    python3 tools/probe_render.py --repo        probe every produced file that is committed (there are none by rule)

Checks: 1080x1920, the declared frame rate, an audio track, the audio track as long as the container (a speed change
shows up here), H.264/yuv420p, and the size cap. With --expect-motion T0:T1 the pixels themselves have to change
inside that window: a beat whose animation was declared and never built renders as a still frame, and every other
check above passes on a still frame. Exit 0 clean, 1 with the failures named.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920


def declared_fps():
    st = ROOT / 'projects' / 'starter' / 'style.json'
    try:
        return int(json.loads(st.read_text())['frame']['fps'])
    except Exception:
        return 60


def probe(path, expect_duration=None, max_mb=40.0):
    fails = []
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return [f'{path}: ffprobe cannot read it ({r.stderr.strip()[:120]})']
    info = json.loads(r.stdout)
    v = next((s for s in info['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
    if not v:
        return [f'{path}: no video stream']
    if (v.get('width'), v.get('height')) != (W, H):
        fails.append(f"{path}: {v.get('width')}x{v.get('height')} is not {W}x{H}")
    fps = v.get('r_frame_rate', '0/1')
    num, _, den = fps.partition('/')
    rate = float(num) / float(den or 1) if num else 0.0
    if abs(rate - declared_fps()) > 0.01:
        fails.append(f'{path}: {rate:g} fps is not the declared {declared_fps()} fps')
    if v.get('codec_name') != 'h264' or v.get('pix_fmt') != 'yuv420p':
        fails.append(f"{path}: {v.get('codec_name')}/{v.get('pix_fmt')} is not h264/yuv420p")
    # A 4:4:4 file plays on a desktop and shows as an empty placeholder on a phone: the channel is not the desktop.
    if str(v.get('profile') or '').lower() != 'high':
        fails.append(f"{path}: H.264 profile {v.get('profile')} is not High - phones and WhatsApp reject it")
    if not a:
        fails.append(f'{path}: no audio track')
    else:
        dur = float(info['format'].get('duration', 0))
        adur = float(a.get('duration') or 0)
        if adur and abs(dur - adur) > 0.10:
            fails.append(f'{path}: container {dur:.2f} s and audio {adur:.2f} s disagree - a speed change or a cut track')
        if expect_duration is not None and abs(dur - float(expect_duration)) > 0.10:
            fails.append(f'{path}: {dur:.2f} s is not the {float(expect_duration):.2f} s the timeline declares')
    mb = Path(path).stat().st_size / 1e6
    if mb > max_mb:
        fails.append(f'{path}: {mb:.1f} MB is over the {max_mb:g} MB cap')
    return fails


def frames_of(path, t0, dur, w=135, h=240, crop=None):
    """Decode a time window to small grey frames: enough to see motion, small enough to compare in pure Python."""
    vf = f'crop={crop},' if crop else ''
    vf += f'scale={w}:{h},format=gray'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t0}', '-t', f'{dur}', '-i', str(path),
                        '-vf', vf, '-f', 'rawvideo', '-'], capture_output=True)
    size = w * h
    return [r.stdout[i:i + size] for i in range(0, len(r.stdout) - size + 1, size)]


def motion(path, window, threshold=0.35, min_pairs=3, region=None):
    """Mean absolute frame-to-frame change inside a window, in grey levels per pixel. A declared chain that never got
    built, a timeline that never registered, a composition that renders its first frame forever: all of them are
    invisible to a metadata probe and all of them show up here as a flat line."""
    t0, _, t1 = str(window).partition(':')
    t0, t1 = float(t0), float(t1)
    if t1 <= t0:
        return [f'{path}: --expect-motion {window} is not a window (T0:T1)']
    crop = None
    if region:
        try:
            x, y, w, h = (int(v) for v in str(region).replace(':', ',').split(','))
        except ValueError:
            return [f'{path}: --expect-motion-region {region} is not X,Y,W,H']
        crop = f'{w}:{h}:{x}:{y}'
    fr = frames_of(path, t0, round(t1 - t0, 3), crop=crop)
    if len(fr) < 2:
        return [f'{path}: --expect-motion {window}: ffmpeg returned {len(fr)} frame(s), cannot measure motion']
    diffs = [sum(abs(a - b) for a, b in zip(f1, f2)) / len(f1) for f1, f2 in zip(fr, fr[1:])]
    peak = max(diffs)
    moving = sum(1 for d in diffs if d > threshold)
    where = f' in {region}' if region else ''
    print(f'  motion{where} {t0:g}-{t1:g} s: peak {peak:.2f}, {moving}/{len(diffs)} frame pairs moving '
          f'(threshold {threshold:g})')
    if moving < min_pairs:
        return [f'{path}: no motion{where} between {t0:g} and {t1:g} s (peak {peak:.2f}, {moving} of {len(diffs)} '
                f'frame pairs over {threshold:g}) - the beat renders as a still frame']
    return []


def main():
    args = [a for a in sys.argv[1:]]
    expect = None
    max_mb = 40.0
    if '--expect-duration' in args:
        i = args.index('--expect-duration')
        expect = float(args[i + 1])
        del args[i:i + 2]
    if '--max-mb' in args:
        i = args.index('--max-mb')
        max_mb = float(args[i + 1])
        del args[i:i + 2]
    window = None
    region = None
    if '--expect-motion' in args:
        i = args.index('--expect-motion')
        window = args[i + 1]
        del args[i:i + 2]
    if '--expect-motion-region' in args:
        i = args.index('--expect-motion-region')
        region = args[i + 1]
        del args[i:i + 2]
    if '--repo' in args:
        out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split()
        produced = [p for p in out if p.startswith(('out/', 'projects/')) and p.endswith(('.mp4', '.mov'))]
        golden = [p for p in out if p.startswith('fixtures/golden/') and p.endswith(('.mp4', '.mov'))]
        produced += golden
        if not produced:
            print('probe: no produced file is committed (by rule), nothing to probe')
            return 0
        args = [str(ROOT / p) for p in produced]
    if not args:
        sys.exit(__doc__)
    fails = []
    for p in args:
        fails += probe(p, expect, max_mb)
        if window:
            fails += motion(p, window, region=region)
    if fails:
        print(f'PROBE: {len(fails)} failure(s)')
        for f in fails:
            print('  ✗', f)
        return 1
    print(f'probe ok: {", ".join(args)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
