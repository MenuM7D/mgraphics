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
NOT_MEASURED = 77


def fail(problems):
    print("FAIL cue-offset: %d problem(s)" % len(problems))
    for problem in problems[:12]:
        print("  - " + problem)
    return 1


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
        win = table["motions"].get(motion["type"], {}).get("offset_ms")
        if not win:
            bad.append(f"{motion['type']} has no offset window in the table")
        elif not (win[0] - TOL_MS <= offset <= win[1] + TOL_MS):
            bad.append(f"cue at {cue['at']:.2f}s ({motion['type']}): {offset:+d} ms from its motion, "
                       f"the table allows {win[0]:+d}..{win[1]:+d} ms")
        expected[round(cue["at"], 3), cue["k"], motion_id] += 1
    if bad or not expected:
        return fail(bad or ["no planned cues to check"])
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
        mp4s = sorted(project.glob("*.mp4"), key=os.path.getmtime) + sorted((project / "out").glob("*.mp4"), key=os.path.getmtime)
        if mp4s:
            video = max(mp4s, key=os.path.getmtime)
            if video.stat().st_mtime_ns < wav.stat().st_mtime_ns:
                print(f"SKIP delivery comparison: {video.name} predates the mix")
            else:
                duration, level = audio_stats(video)
                if abs(duration - wav_duration) > .10 or abs(level - wav_level) > 1:
                    return fail([f"{video.name} audio differs from mix.wav: {duration:.3f}/{wav_duration:.3f}s, "
                                 f"{level:.1f}/{wav_level:.1f} dBFS RMS"])
                print(f"Delivery duration and RMS match: {video.name} vs mix.wav")
        else:
            print("SKIP delivery comparison: no MP4; the mixer events and WAV were checked")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return fail([f"invalid mixer output: {exc}"])
    print(f"PASS cue-offset: {sum(actual.values())} actual mixer events match the times, kinds and layers in the plan "
          f"({wav_duration:.3f}s WAV, {wav_level:.1f} dBFS RMS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
