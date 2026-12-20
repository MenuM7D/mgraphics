"""Check planned cue offsets and actual mixer events. A current MP4 may also be checked against the WAV."""
from collections import Counter
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import _motions
import _project

TOL_MS = 5
LEVEL_DB = 1.5
NOT_MEASURED = 77


def fail(problems):
    print("FAIL cue-offset: %d problem(s)" % len(problems))
    for problem in problems[:12]:
        print("  - " + problem)
    return 1


def _rate(file):
    """The file's own sample rate.

    A measurement taken at a rate the file does not have is a measurement of the resampler: a click decoded 44.1k ->
    48k came out 3 dB above the sample peak its table names, and the gate read that as one hot cue. Ask the file.
    """
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate",
                        "-of", "csv=p=0", str(file)], capture_output=True, text=True)
    try:
        return int((r.stdout or "0").strip().splitlines()[0])
    except (ValueError, IndexError):
        return 48000


def _corr(a, b):
    """Correlation of two audio files, decoded at their own rates and compared over the shorter of the two."""
    import numpy as np
    xa = _samples(a)
    xb = _samples(b)
    n = min(len(xa), len(xb))
    if n < 1000:
        return 0.0
    return float(np.corrcoef(xa[:n], xb[:n])[0, 1])


def _samples(file):
    import numpy as np
    rate = _rate(file)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file), "-map", "0:a:0", "-ac", "1", "-ar", str(rate),
                        "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise ValueError("no decodable audio in %s" % file)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(float)


def stem_stats(file):
    """duration, RMS dBFS and peak dBFS of one stem."""
    import numpy as np
    rate = _rate(file)
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file), "-map", "0:a:0", "-ac", "1",
                             "-f", "f32le", "-"], capture_output=True)
    if result.returncode or not result.stdout:
        raise ValueError("no decodable audio")
    x = np.frombuffer(result.stdout, dtype=np.float32).astype(float)
    peak = 20 * math.log10(max(float(np.abs(x).max()), 1e-9))
    rms = 20 * math.log10(max(float(np.sqrt((x ** 2).mean())), 1e-9))
    return len(x) / float(rate), rms, peak


def audio_stats(file):
    import numpy as np
    result = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file), "-map", "0:a:0", "-ac", "1", "-ar", "48000",
                             "-f", "f32le", "-"], capture_output=True)
    if result.returncode or not result.stdout:
        raise ValueError(f"{file.name} has no decodable audio: {result.stderr.decode(errors='replace').strip()[-300:]}")
    samples = np.frombuffer(result.stdout, dtype=np.float32).astype(float)
    return len(samples) / 48000, 20 * math.log10(max(float(np.sqrt(np.mean(samples ** 2))), 1e-9))


def main():
    project = Path(_project.path())
    build = project / "build"
    plan = _motions.plan()
    if plan is None:
        print("SKIP - not measured: no build/motions.json")
        return NOT_MEASURED
    bad = []
    table = _motions.table()
    expected = Counter()
    for cue in plan["sfx"]:
        motion_id = cue["motion"]
        if type(motion_id) is not int or not 0 <= motion_id < len(plan["motions"]):
            bad.append(f"cue at {cue['at']:.3f}s has invalid motion index {motion_id}")
            continue
        motion = plan["motions"][motion_id]
        offset = round((cue["at"] - motion["t"]) * 1000)
        win = table["families"].get(cue.get("family"), {}).get("offset_ms")
        if not win:
            bad.append(f"family {cue.get('family')!r} has no measured offset window in the table")
        elif not (win[0] - TOL_MS <= offset <= win[1] + TOL_MS):
            bad.append(f"cue at {cue['at']:.2f}s ({motion['type']}): {offset:+d} ms from its motion, "
                       f"the table allows {win[0]:+d}..{win[1]:+d} ms")
        expected[round(cue["at"], 3), cue["k"], motion_id] += 1
    if bad or not expected:
        return fail(bad or ["no planned cues to check"])
    # the level of a cue is read on the file that holds that cue and nothing else: a cue 50 ms from its neighbour
    # shares a measurement window with it, and the voice is not part of the question at all
    sdir = build / "stems"
    if not sdir.is_dir():
        return fail(["no build/stems - the film has no per-cue effects stems, so a cue's level cannot be measured "
                     "apart from its neighbours and the voice"])
    worst = 0.0
    for i, cue in enumerate(plan["sfx"]):
        stem = sdir / ("cue_%02d.wav" % i)
        if not stem.is_file():
            bad.append(f"cue at {cue['at']:.2f}s: no rendered stem ({stem.name})")
            continue
        try:
            _d, _l, peak = stem_stats(stem)
        except (OSError, ValueError) as exc:
            bad.append(f"cue at {cue['at']:.2f}s: unreadable stem ({exc})")
            continue
        target = float(cue["gain_db"])
        worst = max(worst, abs(peak - target))
        if abs(peak - target) > LEVEL_DB:
            bad.append(f"cue at {cue['at']:.2f}s ({cue['family']}): {peak:.1f} dBFS on its own stem, the table asks "
                       f"for {target:.1f}")
    if bad:
        return fail(bad)
    print("levels read on build/stems: %d cue(s), worst miss %.2f dB (allowed %.1f)" % (len(plan["sfx"]), worst, LEVEL_DB))
    events, wav = build / "mix-events.json", build / "mix.wav"
    missing = [p.name for p in (events, wav) if not p.is_file()]
    if missing:
        print("SKIP - not measured: missing mixer outputs " + ", ".join(missing))
        return NOT_MEASURED
    try:
        actual = Counter((round(c["at"], 3), c["kind"], c["motion"]) for c in json.loads(events.read_text()))
        if actual != expected:
            return fail([f"plan versus actual mix: missing {dict(expected - actual)}; unexpected {dict(actual - expected)}"])
        wav_duration, wav_level = audio_stats(wav)
        # A film does not carry the mix, it carries the delivery master: mastered audio is the same sound at the
        # delivery loudness, so comparing the film to mix.wav read a correct film as an 8 dB error. The film is
        # compared to the master it was muxed from, and the master is separately held to the mix by correlation -
        # a master that is not the mix fails here, which is the check that was missing when a film shipped with audio
        # nobody could recognise.
        master = build / "audio.m4a"
        ref = master if master.is_file() else wav
        ref_duration, ref_level = audio_stats(ref)
        if master.is_file():
            r = _corr(wav, master)
            if r < 0.90:
                return fail([f"build/audio.m4a is not the mix: r {r:.3f} against build/mix.wav (floor 0.90)"])
            print(f"master is the mix: r {r:.3f} against mix.wav")
        mp4s = sorted(project.glob("*.mp4"), key=os.path.getmtime) + sorted((project / "out").glob("*.mp4"), key=os.path.getmtime)
        if mp4s:
            video = max(mp4s, key=os.path.getmtime)
            if video.stat().st_mtime_ns < ref.stat().st_mtime_ns:
                print(f"SKIP delivery comparison: {video.name} predates {ref.name}")
            else:
                duration, level = audio_stats(video)
                if abs(duration - ref_duration) > .10 or abs(level - ref_level) > 1:
                    return fail([f"{video.name} audio differs from {ref.name}: {duration:.3f}/{ref_duration:.3f}s, "
                                 f"{level:.1f}/{ref_level:.1f} dBFS RMS"])
                print(f"Delivery duration and RMS match: {video.name} vs {ref.name}")
        else:
            print("SKIP delivery comparison: no MP4; the mixer events and WAV were checked")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return fail([f"invalid mixer output: {exc}"])
    print(f"PASS cue-offset: {sum(actual.values())} actual mixer events match the times, kinds and layers in the plan "
          f"({wav_duration:.3f}s WAV, {wav_level:.1f} dBFS RMS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
