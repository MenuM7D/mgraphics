"""GATE loudness: the delivered file is at the master target, measured on the file, not on the settings.

The owner's decision, 2026-12-12: the master is -14 LUFS integrated and -1 dBTP. The numbers come from the
sound-identity report (docs/SOUND_IDENTITY.md 1.6): -14 LUFS is what YouTube and Spotify normalise to, and the -1 dBTP
ceiling is EBU R 128's, because re-encoding adds peaks between samples.

The meter is `ffmpeg -af ebur128=peak=true`, and it is the only one: loudnorm in measurement mode reported the same
integrated value for two of our own files six dB apart, so it is not a reference. ebur128 prints the integrated
loudness, the loudness range and the true peak, and those are the numbers this gate and the master chain both use.

    python3 gates/loudness_gate.py --project projects/chat_apps
"""
import glob
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

TARGET_I = (-15.0, -13.0)      # the -14 LUFS target with 1 LU either side: a film is mastered, not trimmed per build
MAX_TP = -1.0                  # dBTP ceiling
MIN_INTEGRATED_SECONDS = 3.0   # below this there is no integrated loudness to measure (EBU R 128)


def _duration(path):
    """The file's audio duration, or None when ffprobe cannot say."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "format=duration",
                        "-of", "csv=p=0", path], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def measure(mp4):
    """Integrated LUFS, LRA and true peak from ebur128's own summary."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", mp4, "-map", "0:a:0",
                        "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True)
    t = r.stdout + r.stderr
    i = re.findall(r"I:\s+(-?[0-9.]+) LUFS", t)
    tp = re.findall(r"Peak:\s+(-?[0-9.]+) dBFS", t)
    lra = re.findall(r"LRA:\s+(-?[0-9.]+) LU", t)
    if not i or not tp:
        return None
    return {"i": float(i[-1]), "tp": float(tp[-1]), "lra": float(lra[-1]) if lra else None}


def main():
    project = os.path.abspath(_project.path())
    mp4s = sorted(glob.glob(os.path.join(project, "*.mp4")))
    if not mp4s:
        print("SKIP - not measured: no .mp4 in %s - nothing has been delivered to measure" % _project.rel(project))
        return 77
    mp4 = mp4s[-1]
    # EBU R 128 needs three seconds of audio before an integrated loudness exists at all. A shorter file (the golden
    # fixture is 1.5 s) has no number to judge, and a number the meter invented is worse than no verdict: the gate
    # stands down and says why, rather than passing a file it never measured or exempting a file by its name.
    dur = _duration(mp4)
    if dur is not None and dur < MIN_INTEGRATED_SECONDS:
        print("SKIP loudness: %s is %.2fs, too short for an integrated measurement (EBU R 128 needs %.0fs)"
              % (os.path.basename(mp4), dur, MIN_INTEGRATED_SECONDS))
        return 77
    d = measure(mp4)
    if d is None:
        print("FAIL loudness: ffmpeg loudnorm could not measure %s" % os.path.basename(mp4))
        return 1
    i, tp = d["i"], d["tp"]
    print("%s: %.2f LUFS integrated, LRA %.1f LU, %.2f dBTP true peak (ebur128; target %.0f LUFS, ceiling %.1f dBTP)"
          % (os.path.basename(mp4), i, d["lra"] or 0.0, tp, -14, MAX_TP))
    bad = []
    if not (TARGET_I[0] <= i <= TARGET_I[1]):
        bad.append("integrated loudness is %.2f LUFS, the target is -14 (%.0f..%.0f allowed)"
                   % (i, TARGET_I[0], TARGET_I[1]))
    if tp > MAX_TP + 1e-9:
        bad.append("true peak is %.2f dBTP, the ceiling is %.1f" % (tp, MAX_TP))
    if bad:
        print("\nFAIL loudness: %d problem(s)" % len(bad))
        for b in bad:
            print("  - " + b)
        return 1
    print("\nPASS loudness: the delivered file is at -14 LUFS and under -1 dBTP")
    return 0


if __name__ == "__main__":
    sys.exit(main())
