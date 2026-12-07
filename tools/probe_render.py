#!/usr/bin/env python3
"""Render probe: a produced file has to match what the channel says it is.

    python3 tools/probe_render.py <file.mp4> [--expect-duration S] [--max-mb N]
    python3 tools/probe_render.py --repo        probe every produced file that is committed (there are none by rule)

Checks: 1080x1920, the declared frame rate, an audio track, the audio track as long as the container (a speed change
shows up here), H.264/yuv420p, and the size cap. Exit 0 clean, 1 with the failures named.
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
    if '--repo' in args:
        out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split()
        produced = [p for p in out if p.startswith(('out/', 'projects/')) and p.endswith(('.mp4', '.mov'))]
        if not produced:
            print('probe: no produced file is committed (by rule), nothing to probe')
            return 0
        args = [str(ROOT / p) for p in produced]
    if not args:
        sys.exit(__doc__)
    fails = []
    for p in args:
        fails += probe(p, expect, max_mb)
    if fails:
        print(f'PROBE: {len(fails)} failure(s)')
        for f in fails:
            print('  ✗', f)
        return 1
    print(f'probe ok: {", ".join(args)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
