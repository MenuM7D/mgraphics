#!/usr/bin/env python3
"""The one encode path for a rendered frame sequence.

    python3 tools/encode_film.py --frames <dir> --audio <wav> --out <mp4> [--fps 60] [--crf 18] [--preset slow]

Why this exists: on 2026-12-10 a film went out as H.264 High 4:4:4 Predictive / yuv444p because an ffmpeg call
was typed by hand without -pix_fmt. Phones and WhatsApp cannot decode 4:4:4, so the owner saw an empty
placeholder. Encoder defaults follow the input: PNG frames are RGB, so x264 happily picks yuv444p.

Every file this script writes - including the segments that get concatenated - is encoded with
-pix_fmt yuv420p -profile:v high -level 4.2, and every file is probed before it is allowed to be muxed or
delivered. A 4:4:4 file cannot leave this script: the probe fails the build.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import probe_render  # noqa: E402

CODEC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.2']


def probe(path):
    """Return (pix_fmt, profile) or raise: the numbers come off the file, never off the command line."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_streams', str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'{path}: ffprobe cannot read it')
    v = next((s for s in json.loads(r.stdout)['streams'] if s['codec_type'] == 'video'), None)
    if not v:
        raise SystemExit(f'{path}: no video stream')
    return v.get('pix_fmt'), v.get('profile')


def probe_frames(path):
    """How many frames a file actually holds. A segment killed mid-write still probes as yuv420p/High, so the
    cache has to check the count as well or a truncated segment is accepted as finished."""
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames',
                        '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', str(path)],
                       capture_output=True, text=True)
    try:
        return int((r.stdout or '0').strip().splitlines()[0])
    except (ValueError, IndexError):
        return -1


def assert_deliverable(path):
    pix, profile = probe(path)
    bad = []
    if pix != 'yuv420p':
        bad.append(f'pix_fmt {pix} is not yuv420p')
    if str(profile).lower() != 'high':
        bad.append(f'profile {profile} is not High')
    if bad:
        raise SystemExit(f'ENCODE ASSERTION FAILED for {path}: ' + '; '.join(bad) +
                         ' - phones and WhatsApp cannot decode this file')
    return pix, profile


def encode(frames, audio, out, fps, crf, preset, segment, cache=None):
    files = sorted(Path(frames).glob('f*.png'))
    # A sequence with a hole in it encodes a short film silently: on 20 Dec 2026 a render chunk was killed by a timeout,
    # four frames went missing, and ffmpeg happily wrote 3.77 s of a 12.00 s film. The hole is checked before anything
    # is encoded, because a duration probe afterwards is a rescue, not a guard.
    if files:
        idx = sorted(int(f.stem[1:]) for f in files)
        missing = sorted(set(range(idx[0], idx[-1] + 1)) - set(idx))
        if missing:
            raise SystemExit('%s: the frame sequence has %d hole(s) - first missing index %05d. Re-render the gap '
                             'before encoding; a short film is not a small film.' % (frames, len(missing), missing[0]))
    if not files:
        raise SystemExit(f'{frames}: no frames')
    total = len(files)
    first = int(files[0].stem.lstrip('f'))
    # Segments are cached on disk: a long film is encoded over more than one session, and a rerun picks up
    # from the last segment that passed the probe instead of starting at frame zero.
    tmp = Path(cache) if cache else Path(tempfile.mkdtemp(prefix='enc_'))
    tmp.mkdir(parents=True, exist_ok=True)
    segs, start = [], first
    while start < first + total:
        n = min(segment, first + total - start)
        seg = tmp / f'seg_{start:05d}.mp4'
        if seg.exists():
            try:
                pix, profile = assert_deliverable(seg)
                got = probe_frames(seg)
                if got != n:
                    print(f'  segment {start}-{start+n}: cached file holds {got} frames, not {n}, re-encoding')
                    seg.unlink()
                else:
                    print(f'  segment {start}-{start+n}: cached {pix} {profile}')
                    segs.append(seg); start += n; continue
            except SystemExit:
                print(f'  segment {start}-{start+n}: cached file is not deliverable, re-encoding')
                seg.unlink()
        subprocess.run(['ffmpeg', '-v', 'error', '-framerate', str(fps), '-start_number', str(start),
                        '-i', str(Path(frames) / 'f%05d.png'), '-frames:v', str(n),
                        *CODEC, '-preset', preset, '-crf', str(crf), '-threads', '1', '-an', '-y', str(seg)],
                       check=True)
        pix, profile = assert_deliverable(seg)   # an intermediate that gets muxed is held to the same rule
        print(f'  segment {start}-{start+n}: {pix} {profile}')
        segs.append(seg)
        start += n
    listing = tmp / 'segs.txt'
    # Absolute paths: the concat demuxer resolves a relative entry against the listing's own directory, so a
    # relative entry here doubled the prefix and the mux died with exit 254 on every multi-segment film.
    listing.write_text(''.join(f"file '{s.resolve()}'\n" for s in segs))
    # one segment needs no concat demuxer, and this ffmpeg build refuses one on some inputs: mux it directly.
    source = ['-i', str(segs[0])] if len(segs) == 1 else ['-f', 'concat', '-safe', '0', '-i', str(listing)]
    subprocess.run(['ffmpeg', '-v', 'error', *source, '-i', str(audio),
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart',
                    '-y', str(out)], check=True)
    pix, profile = assert_deliverable(out)
    print(f'{out}: {pix} {profile}, {total} frames')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--frames', required=True)
    ap.add_argument('--audio', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--fps', type=int, default=60)
    ap.add_argument('--crf', type=int, default=18)
    ap.add_argument('--preset', default='slow')
    ap.add_argument('--segment', type=int, default=360)
    ap.add_argument('--expect-duration', type=float)
    ap.add_argument('--cache', help='directory to keep validated segments in, so a long encode resumes')
    a = ap.parse_args()
    encode(a.frames, a.audio, a.out, a.fps, a.crf, a.preset, a.segment, a.cache)
    fails = probe_render.probe(a.out, expect_duration=a.expect_duration)
    if fails:
        raise SystemExit('PROBE FAILED:\n  ' + '\n  '.join(fails))
    print('probe: clean')


if __name__ == '__main__':
    main()
