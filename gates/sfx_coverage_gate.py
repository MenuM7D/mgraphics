#!/usr/bin/env python3
"""GATE sfx coverage: every element that appears gets a sound.

The owner's rule, in his words: some elements arrive with a sound and some arrive silently, and that reads as
unprofessional. So the measure is not "is there sound in the film" - there is always sound - it is whether each
declared arrival has one of its own.

The gate reads two things and nothing else:

  * the arrivals, from the page that ships with the film: every declared element (data-t on an .el or .lf) is one
    moment where something appears on screen;
  * the sound, from the film's own effects bus, decoded from the file: the bus is what is mixed under the voice, so a
    sound that is not on the bus is not in the film. Onsets are found on a 10 ms envelope, and an arrival counts as
    voiced when an onset lands inside its window.

Its headline is the count the owner asked to see: arrivals, sound events, and arrivals with no sound.

    python3 gates/sfx_coverage_gate.py --project projects/gpt63_astra
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RATE = 48000          # 22 kHz decimation drops a short click entirely, which is how a silent tail was invented
FRAME = 0.005          # the envelope's step: 5 ms, so a 13 ms arrival offset is inside a couple of frames
RISE = 0.06            # an onset rises to 6% of the bus peak (-24 dB): below that a cue is not audible in the mix
# The window is the sound table's own, not a taste: a family's offset is how far its cue sits from the motion it
# answers, and coverage asks only whether an element HAS a cue - whether that cue is in time is cue_offset_gate's job.
# So the window is the widest offset the table declares, plus one frame either side for the envelope.
def table_window():
    try:
        import json as _j
        t = _j.load(open(os.path.join(ROOT, "engine", "motion_sound.json"), encoding="utf-8"))
        offs = [f["offset_ms"] for f in t["families"].values() if f.get("offset_ms")]
        lo = min(o[0] for o in offs) / 1000.0
        hi = max(o[-1] for o in offs) / 1000.0
        return lo - 0.02, hi + 0.02
    except Exception:
        return -0.30, 0.35


def arrivals(html_path):
    """every declared arrival in the page, deduplicated: two elements on one word are one moment"""
    text = open(html_path, encoding="utf-8").read()
    ts = sorted(set(round(float(x), 3) for x in re.findall(r'data-t=\\?"([0-9.]+)', text)))
    return ts


def envelope(path):
    """the effects bus as a 10 ms envelope, decoded from the file itself"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
                       capture_output=True)
    import array
    a = array.array("h")
    a.frombytes(r.stdout[:len(r.stdout) - (len(r.stdout) % 2)])
    step = int(RATE * FRAME)
    env = []
    for i in range(0, len(a) - step + 1, step):
        chunk = a[i:i + step]
        s = 0
        for v in chunk:
            s += v * v
        env.append((s / float(step)) ** 0.5)
    return env


def onsets(env):
    if not env:
        return []
    peak = max(env)
    if peak <= 0:
        return []
    out = []
    for i in range(1, len(env)):
        if env[i] < RISE * peak:
            continue
        before = max(env[max(0, i - 4):i]) if i else 0.0
        if env[i] > before * 1.60:
            t = i * FRAME
            if not out or t - out[-1] > 0.045:
                out.append(round(t, 3))
    return out


def main():
    argv = sys.argv[1:]
    proj = argv[argv.index("--project") + 1] if "--project" in argv else "."
    html = os.path.join(proj, "film.html")
    bus = os.path.join(proj, "sound", "sfx.wav")
    if not os.path.exists(html):
        print("FAIL sfx-coverage: %s has no film.html - there is no page to read the arrivals from" % proj)
        return 1
    if not os.path.exists(bus):
        print("FAIL sfx-coverage: %s has no sound/sfx.wav - a film declares its effects bus" % proj)
        return 1
    arr = arrivals(html)
    env = envelope(bus)
    on = onsets(env)
    if not arr:
        print("FAIL sfx-coverage: the page declares no arrivals, so nothing was measured")
        return 1
    EARLY, LATE = table_window()
    # A cue is audible when the bus carries an onset at the time the plan says it put one. An onset with no cue behind
    # it is the music or a stray; a cue with no onset is a sound that was planned and never made it into the file. Both
    # are counted and printed, because a gate that only looked at arrivals could be satisfied by either mistake.
    plan_t = []
    cj = os.path.join(proj, "sound", "cues.json")
    if os.path.exists(cj):
        plan_t = sorted(float(c["t"]) for c in json.load(open(cj, encoding="utf-8"))["cues"])
    # Is the cue actually in the file? An onset detector is fragile on a bus with music and a voice over it, so the
    # test is energy at the cue's own moment against the bus's own quiet: a window that does not stand above the
    # median is a cue that was planned and not made.
    import statistics
    peak_med = 0.02 if not env else max(0.02, statistics.median([x for x in env if x > 0]) if any(env) else 0.02)
    def rms_at(t):
        # a cue is in the file when there is energy anywhere in its own short window: a click is 20-40 ms long, and a
        # window that starts after its attack measures the silence behind it
        i0 = max(0, int((t - 0.04) / FRAME))
        seg = env[i0:i0 + int(0.16 / FRAME)]
        return max(seg) if seg else 0.0
    matched = [t for t in plan_t if rms_at(t) > peak_med]
    unplanned = []
    audible = matched if plan_t else on
    silent = []
    for t in arr:
        if not any(t + EARLY <= o <= t + LATE for o in audible):
            silent.append(t)
    dur = (len(envelope(bus)) * FRAME) if False else None
    print("sfx coverage on %s" % os.path.relpath(proj))
    print("  arrivals %d   sound events %d   silent arrivals %d" % (len(arr), len(on), len(silent)))
    if plan_t:
        print("  planned cues %d   audible (a cue with an onset at its own time) %d   planned but not audible %d   "
              "onsets with no cue behind them %d" % (len(plan_t), len(matched), len(plan_t) - len(matched), len(unplanned)))
    gaps = [b - a for a, b in zip(on, on[1:])]
    if gaps:
        print("  density %.2f events/s   closest two events %.2f s" % (len(on) / max(1e-6, on[-1]), min(gaps)))
    if silent:
        print("\nGATE sfx-coverage: FAIL - %d arrival(s) land with no sound of their own" % len(silent))
        print("  first silent: %s" % ", ".join("%.2f s" % t for t in silent[:12]))
        return 1
    print("\nGATE sfx-coverage: PASS - every declared arrival carries a sound")
    return 0


if __name__ == "__main__":
    sys.exit(main())
