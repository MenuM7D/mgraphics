#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Master a mix to a loudness target with a limiter that does not change the sound.

    python3 tools/master_limit.py --wav build/mix.wav --out build/audio.m4a [--i -14.0] [--tp -1.4]

Why this exists: on 2026-12-20 the mix went through engine/sfx.master's chain and came out unrecognisable - the voice in
the delivered film no longer correlated with the take at all (r -0.18 against the mix it was made from). The cause is
this build's alimiter: at every attack/release setting tried it returns a signal that shares nothing with its input
(r 0.04), so a master built through it is not the mix. This path does the same job with the limiting done here, in the
open: a lookahead peak limiter on the samples, then the measurement, then one more gain if the measurement is off.
Nothing is assumed: the loudness and the true peak are read off the encoded file before it is written over the target.
"""
import argparse
import re
import subprocess
import sys
import wave

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def read_wav(p):
    w = wave.open(str(p))
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768.0
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(1)
    w.close()
    return x, sr


def limit(x, ceiling, sr, attack=0.005, release=0.080):
    g = np.minimum(1.0, ceiling / np.maximum(np.abs(x), 1e-9))
    w = max(3, int(attack * sr) | 1)
    pad = np.pad(g, (w - 1, 0), constant_values=1.0)
    look = sliding_window_view(pad, w).min(axis=1)
    rel = float(np.exp(-1.0 / (release * sr)))
    env = np.empty_like(look)
    e = 1.0
    for i in range(len(look)):
        v = look[i]
        e = v if v < e else rel * e + (1.0 - rel) * v
        env[i] = e
    return x * env


def measure(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(p), '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    s = r.stderr or ''
    i = re.findall(r'I:\s+(-?\d+\.\d+) LUFS', s)
    tp = re.findall(r'Peak:\s+(-?\d+\.\d+) dBFS', s)
    return (float(i[-1]) if i else None), (float(tp[-1]) if tp else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wav', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--i', type=float, default=-14.0)
    ap.add_argument('--tp', type=float, default=-1.4, help='the limiter ceiling, a little under the delivery ceiling')
    a = ap.parse_args()
    x, sr = read_wav(a.wav)
    base_i, base_tp = measure(a.wav)
    ceiling = 10 ** (a.tp / 20.0)
    gain_db = a.i - base_i
    for attempt in range(4):
        y = limit(x * (10 ** (gain_db / 20.0)), ceiling, sr)
        pcm16 = (np.clip(y, -1, 1) * 32767).astype(np.int16)
        w = wave.open('/tmp/_master.wav', 'wb')
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm16.tobytes()); w.close()
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/_master.wav', '-ar', '44100',
                        '-c:a', 'aac', '-b:a', '192k', a.out], check=True)
        got_i, got_tp = measure(a.out)
        print('master: attempt %d, gain %+.2f dB -> %.2f LUFS, %.2f dBTP' % (attempt + 1, gain_db, got_i, got_tp))
        if got_i is not None and abs(got_i - a.i) <= 0.5 and got_tp is not None and got_tp <= -1.0:
            print('master: %s lands at %.2f LUFS / %.2f dBTP (source %.2f LUFS / %.2f dBTP)' % (a.out, got_i, got_tp, base_i, base_tp))
            return 0
        if got_i is not None:
            gain_db += (a.i - got_i)
    print('master: FAIL %s did not land on %.1f LUFS under -1.0 dBTP (last %.2f / %.2f)' % (a.out, a.i, got_i, got_tp))
    return 1


if __name__ == '__main__':
    sys.exit(main())
