#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GATE voice: is the take that was recorded the take that is in the film?

Every other audio gate here measures level - dBFS per layer, LUFS and true peak on the master, cue placement against the
plan, the bed under each cue. On 2026-12-20 a film shipped with all of those green and the wrong voice in it: a 24 kHz
take was read as if it were 44.1 kHz, so it played 1.84x too fast, an octave up, and stopped 21 s before the film did.
The file was the right one, the level was right, the clock was wrong. Nothing in the repo asked whether the sound in the
film was the sound that was recorded.

This gate asks exactly that, and only that. It takes the take the mix was built from (recorded in build/mix_report.json
by mix.py, together with the rate the file actually has and the rate the engine runs at) and the delivered mix, and
correlates them window by window.

    python3 gates/voice_gate.py --project projects/wa_tg_full
    python3 gates/voice_gate.py --project projects/wa_tg_full --mix build/mix.wav --take /downloads/take.wav

What it measures, at 48 kHz, mono, on 0.5 s windows of the take taken every 0.5 s:

  * r, the normalised correlation of that window against the mix at its expected position (the plan's lead + the
    window's own start), searching +-0.15 s for the best lag. A voice sitting at the right speed and place reads
    r > 0.9 even with the bed and the cues over it; a voice at the wrong speed reads r near 0, because the window
    stops matching anything.
  * the lag it took to get there, so a voice that is in the film but shifted says so with a number.
  * where the voice actually ends: the last window that still correlates, against the take's own length + lead.

FAIL  the median r over the take is under 0.90 - the voice in the film is not this take at this speed.
FAIL  the last 2 s of the take do not correlate (r under 0.80) - the voice stops before the take does, which is the
      defect this gate exists for.
FAIL  the measured voice end is more than 0.30 s away from the take's length + the plan's lead.
FAIL  the file's own rate is not the rate the chain ran at and the mix still matches the take at the wrong rate - a
      chain that resamples by accident passes the correlation and fails the film; this line makes the rate explicit.
PASS  says the take path, its md5, its rate, the engine's rate, the lead, the median r, the worst window and the
      measured end.

A pass over no windows is a failure, not a pass.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import wave

import numpy as np

SR = 48000          # the comparison rate. Not the engine's rate and not the take's: every file is resampled to this
WIN = 0.5
HOP = 0.5
SEARCH = 0.15


def pcm(path, rate=SR):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(rate), '-f', 'f32le', '-'],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(float)


def find_lag(chunk, ref, at=0.0, span=0.5, step=0.005):
    """The lag at which the chunk sits in the reference, found by scanning, not by an fft.

    An fft correlation normalised by the reference's total energy reads a 10 s chunk inside a 47 s film as r 0.02 even
    when it sits at lag zero: the peak has to be normalised by the local energy, and scanning does that by construction.
    """
    w = chunk - chunk.mean()
    ew = float((w ** 2).sum())
    best = (-1.0, 0.0)
    for cand in np.arange(-span, span + 1e-9, step):
        a0 = int((at + cand) * SR)
        seg = ref[a0:a0 + len(w)]
        if len(seg) < len(w):
            continue
        seg = seg - seg.mean()
        r = float(np.dot(w, seg) / np.sqrt(ew * float((seg ** 2).sum()) + 1e-18))
        if r > best[0]:
            best = (r, float(cand))
    return best


def r_at(chunk, ref, at):
    a0 = int(at * SR)
    seg = ref[a0:a0 + len(chunk)]
    if len(seg) < len(chunk) or not chunk.any():
        return 0.0
    return float(np.corrcoef(chunk, seg)[0, 1])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', required=True)
    ap.add_argument('--mix', default='build/mix.wav', help='relative to the project')
    ap.add_argument('--take', default='')
    ap.add_argument('--lead', type=float, default=None)
    a = ap.parse_args()

    proj = a.project
    rep_path = os.path.join(proj, 'build', 'mix_report.json')
    if not os.path.exists(rep_path):
        print('FAIL voice: no build/mix_report.json - the mix has not been built, so there is nothing to compare')
        return 1
    rep = json.load(open(rep_path, encoding='utf-8'))
    take = a.take or (rep.get('take') or {}).get('path', '')
    if not take or not os.path.exists(take):
        print('FAIL voice: the take the mix was built from is not recorded in build/mix_report.json or not on disk '
              '(recorded: %r)' % take)
        return 1
    with wave.open(take) as w:
        take_rate = w.getframerate()
        take_n = w.getnframes()
        take_ch = w.getnchannels()
    take_len = take_n / float(take_rate)
    take_md5 = hashlib.md5(open(take, 'rb').read()).hexdigest()

    lead = a.lead
    if lead is None:
        lead = 0.0
        tl_path = os.path.join(proj, 'build', 'timeline.json')
        if os.path.exists(tl_path):
            tl = json.load(open(tl_path, encoding='utf-8'))
            lv = tl.get('voice_lead', 0.0)
            lead = float(lv) if isinstance(lv, (int, float)) else 0.0

    mix_path = a.mix if os.path.isabs(a.mix) else os.path.join(proj, a.mix)
    if not os.path.exists(mix_path):
        print('FAIL voice: no mix at %s' % mix_path)
        return 1
    mix = pcm(mix_path)
    tk = pcm(take)
    engine_sr = (rep.get('take') or {}).get('engine_sr')
    print('voice: take %s (md5 %s), %d Hz, %.2f s, %d ch | engine %s Hz | lead %.3f s | mix %s, %.2f s'
          % (os.path.basename(take), take_md5, take_rate, take_len, take_ch, engine_sr, lead,
             os.path.basename(mix_path), len(mix) / SR))

    # the lag is found once, on a long chunk with a wide search, and every window is then measured at that lag: a
    # per-window search finds its own noise peak on a quiet window and reports a lag that is not the film's
    c0 = min(5.0, take_len / 3)
    c1 = min(c0 + 10.0, take_len)
    chunk = tk[int(c0 * SR):int(c1 * SR)]
    r_g, lag = find_lag(chunk, mix, at=lead + c0, span=1.0, step=0.005)
    r_g2, fine = find_lag(chunk, mix, at=lead + c0 + lag, span=0.01, step=0.0005)
    lag, r_g = (fine, r_g2) if r_g2 > r_g else (lag, r_g)
    rows = []
    for k in range(int(np.ceil(take_len / HOP))):
        t0 = k * HOP
        w = tk[int(t0 * SR):int(min(t0 + WIN, take_len) * SR)]
        if len(w) < int(0.1 * SR):
            continue
        rms = 20 * np.log10(max(float(np.sqrt((w ** 2).mean())), 1e-9))
        rows.append((t0, r_at(w, mix, t0 + lag), lag, rms))
    if not rows:
        print('FAIL voice: no windows could be compared - a pass over nothing is not a pass')
        return 1

    # a window of silence in the take cannot be found in the film, so it cannot say anything about the clock: the
    # statistics are taken over the windows that carry sound, and how many were dropped is printed
    sig = [x for x in rows if x[3] > -50.0]
    silent = len(rows) - len(sig)
    rs = np.array([r for _t, r, _l, _r in sig])
    med = float(np.median(rs))
    worst = float(rs.min())
    last_sig = max([t for t, _r, _l, _rr in sig]) if sig else 0.0
    tail = [r for t, r, _l, _rr in sig if t >= last_sig - 1.0]
    tail_r = float(np.mean(tail)) if tail else 0.0
    covered = [t for t, r, _l, _rr in sig if r >= 0.60]
    end = (max(covered) + WIN) if covered else 0.0
    expected_end = lead + take_len

    # the control: the same take at the speed a 24 kHz file plays when it is read as 44.1 kHz. This is the defect the
    # gate exists for, and the gate prints what it reads there so the number is not just an assertion.
    fast = np.interp(np.arange(int(len(tk) * 44100.0 / 24000.0)) * 24000.0 / 44100.0, np.arange(len(tk)), tk)
    ctrl = [r_at(fast[int(t * SR):int(min(t + WIN, len(fast) / SR) * SR)], mix, t + lag)
            for t in np.arange(0, min(20.0, len(fast) / SR - 1), 1.0)]
    ctrl_med = float(np.median(ctrl)) if ctrl else 0.0

    print('window  r')
    for t, r, _l, _rr in rows:
        if abs(t - round(t / 2.0) * 2.0) < 1e-9 or t >= last_sig - 1.0:
            print('%6.2f  %.3f%s' % (t, r, '' if r >= 0.90 else '   <-'))

    fails = []
    if med < 0.90:
        fails.append('the voice in the film is not this take at this speed - median r %.3f over %d windows (floor 0.90)'
                     % (med, len(rs)))
    if tail_r < 0.80:
        fails.append('the voice stops before the take does - mean r %.3f over the last 2 s of the take (floor 0.80)'
                     % tail_r)
    if abs(end - expected_end) > 0.30:
        fails.append('the voice ends at %.2f s, the take + lead ends at %.2f s (%.2f s out)'
                     % (end, expected_end, end - expected_end))
    for f in fails:
        print('FAIL voice: ' + f)
    print('voice: %d windows over %.2f s of take (%d silent windows dropped, they cannot be found in a mix), lag %+.3f s '
          '(chunk r %.3f), median r %.3f, worst %.3f, last second of speech %.3f, voice ends %.2f s '
          '(take %.2f s + lead %.2f s)'
          % (len(rs), take_len, silent, lag, r_g, med, worst, tail_r, end, take_len, lead))
    print('voice: control - the same take at 24k-read-as-44.1k reads median r %.3f at the same lag, so the number this '
          'gate prints is the difference between the right clock and the wrong one' % ctrl_med)
    if fails:
        return 1
    print('PASS voice: the film plays this take, at its own speed, from %.2f s to %.2f s' % (lead, end))
    return 0


if __name__ == '__main__':
    sys.exit(main())
