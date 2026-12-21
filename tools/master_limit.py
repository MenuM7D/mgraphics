#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Master a mix to the delivery loudness. One implementation, in the engine.

    python3 tools/master_limit.py --wav build/mix.wav --out build/audio.m4a [--i -14.0] [--tp -1.0]

This used to carry its own limiter, because engine/sfx.master was building masters through ffmpeg's alimiter and that
filter, in this build, returns a signal that shares nothing with its input (r 0.04). The limiter now lives in
engine/limiter.py and sfx.master uses it and refuses any master that does not correlate with its mix, so this file is
just the command line: no second copy of the chain to drift away from the first.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import sfx  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--wav', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--i', type=float, default=-14.0)
    ap.add_argument('--tp', type=float, default=-1.0)
    a = ap.parse_args()
    try:
        m = sfx.master(a.wav, a.out, I=a.i, TP=a.tp)
    except SystemExit as e:
        print('master: %s' % e)
        return 1
    print('master: %s lands at %.2f LUFS / %.2f dBTP (target %.1f LUFS, ceiling %.1f dBTP)'
          % (a.out, m['i'], m['tp'], a.i, a.tp))
    return 0


if __name__ == '__main__':
    sys.exit(main())
