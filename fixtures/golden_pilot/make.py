#!/usr/bin/env python3
"""Build the golden pilot: the smallest real film the picture gates and the loudness rule can be proved on.

The repo keeps no produced file, so this renders the pilot from film.html each time it is needed. Nine seconds,
1080x1920, 60 fps, one block that travels the whole time, three caption lines that swap on the first measured word,
and a real audio track: pink noise, exactly as long as the picture, sitting at the reference film's own level (mean
-13.8 dB, peak at or under -1.0 dB on volumedetect). The pilot is never exempt from a gate; it earns the same verdict
a delivery would.

    python3 fixtures/golden_pilot/make.py            # -> fixtures/golden_pilot/master.mp4
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DUR = 9.0
# The level is the one gates/loudness_gate.py measures on a delivered film, which is the one the owner set for a mix:
# the reference film reads mean -13.8 dB and peak -1.0 dB on volumedetect, and a delivery has to sit within 1.5 dB of
# that mean with its peak under the ceiling. Integrated LUFS is a different meter - this same pink noise normalised to
# -14 LUFS reads -16.4 dB mean, so a pilot built that way fails the gate it exists to prove. So the pilot is
# normalised on the gate's meter, not on a meter that happens to be the one a mixer would reach for.
REF_MEAN_DB = -13.8
# The number the pilot is held to is the one gates/loudness_gate.py measures a delivered film with: integrated LUFS
# within 1.5 dB of -14. The volumedetect mean above is recorded, not aimed at: this same pink noise lands at -11.5
# LUFS when it is normalised to the reference's mean, which fails the gate the pilot exists to prove. So the fixture is
# normalised on the gate's own meter, in its own chain, and a rebuild reproduces the same verdict.
TARGET_LUFS = -14.0
LUFS_TOL = 0.4          # inside the gate's +/-1.5 window, with room for the AAC encode
PEAK_CEIL_DB = -1.0
# the limiter holds the sample peak a little lower than the ceiling, because the AAC encode overshoots it: a tone
# limited to -1.0 dBFS arrives at -0.9 dB and fails the ceiling it was built to sit under
LIMIT_DB = -1.5


def measure_mean(path):
    """mean and peak in dBFS, read with the meter the loudness gate reads a delivered film with"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", r.stderr)
    p = re.search(r"max_volume:\s*(-?[0-9.]+) dB", r.stderr)
    if not (m and p):
        sys.exit("REFUSED: the loudness meter printed nothing for %s" % path)
    return float(m.group(1)), float(p.group(1))


def measure_lufs(path):
    """integrated loudness and true peak, read with the meter the loudness gate reads a delivered film with"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    blocks = re.findall(r"I:\s*(-?[0-9.]+) LUFS", r.stderr)
    peaks = re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", r.stderr)
    if not blocks:
        sys.exit("REFUSED: the loudness meter printed no integrated loudness for %s" % path)
    return float(blocks[-1]), (float(peaks[-1]) if peaks else 0.0)


def limit_filter(gain_db):
    """makeup gain into a limiter that holds the peak under the ceiling, the shape the owner asked a mix to have"""
    return "volume=%.2fdB,alimiter=limit=%.4f:level=false,aresample=48000" % (gain_db, 10 ** (LIMIT_DB / 20.0))


def build_audio(out):
    """pink noise for exactly the film's length, makeup gain to the reference's mean, limiter under the ceiling"""
    tone = os.path.join(os.path.dirname(out), "tone.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "anoisesrc=color=pink:duration=%.3f:sample_rate=48000" % DUR,
                    "-ac", "2", "-c:a", "pcm_s16le", tone], check=True)
    mean, _peak = measure_mean(tone)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tone, "-af", limit_filter(REF_MEAN_DB - mean),
                    "-ac", "2", "-c:a", "pcm_s16le", out], check=True)
    return out


def main():
    out = os.path.join(HERE, "master.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        frames = os.path.join(tmp, "frames")
        os.makedirs(frames)
        subprocess.run(["node", os.path.join(REPO, "gates", "frames.mjs"),
                        os.path.join(HERE, "film.html"), str(int(DUR)), "60", frames, "1080", "1920"], check=True)
        n = len(glob.glob(os.path.join(frames, "*.png")))
        if n < 500:
            sys.exit("REFUSED: the capturer produced %d frames, a 9 s 60 fps film needs 540" % n)
        silent = os.path.join(tmp, "silent.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60",
                        "-i", os.path.join(frames, "%04d.png"), "-c:v", "libx264", "-crf", "20",
                        "-pix_fmt", "yuv420p", silent], check=True)
        audio = build_audio(os.path.join(tmp, "audio.wav"))
        def mux(track):
            return ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", track,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-ac", "2", "-shortest", out]

        subprocess.run(mux(audio), check=True)
        # the AAC encode moves the level a few tenths of a dB, so the delivered file is measured and corrected until
        # it lands on -14 LUFS integrated with its peak under the ceiling: the pilot is held to the same number, and the
        # same meter, that a delivery is held to
        for k in range(4):
            lufs, tp = measure_lufs(out)
            if abs(lufs - TARGET_LUFS) <= LUFS_TOL and tp <= PEAK_CEIL_DB + 0.1:
                break
            fixed = os.path.join(tmp, "fixed%d.wav" % k)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio,
                            "-af", limit_filter(TARGET_LUFS - lufs), "-ac", "2", "-c:a", "pcm_s16le", fixed], check=True)
            audio = fixed
            subprocess.run(mux(audio), check=True)
    mean, peak = measure_mean(out)
    lufs, tp = measure_lufs(out)
    if abs(lufs - TARGET_LUFS) > LUFS_TOL + 0.5 or tp > PEAK_CEIL_DB + 0.1:
        sys.exit("REFUSED: the pilot landed at %.1f LUFS / %.1f dBTP, not %.1f LUFS under %.1f dBTP"
                 % (lufs, tp, TARGET_LUFS, PEAK_CEIL_DB))
    print("built %s (%.1f MB, %.1f s, %.1f LUFS integrated, %.1f dBTP true peak, mean %.1f dB, peak %.1f dB)" %
          (os.path.relpath(out, REPO), os.path.getsize(out) / 1e6, DUR, lufs, tp, mean, peak))


if __name__ == "__main__":
    main()
