#!/usr/bin/env python3
"""Build the golden pilot: the smallest real film the picture gates and the loudness rule can be proved on.

The repo keeps no produced file, so this renders the pilot from film.html each time it is needed. Nine seconds,
1080x1920, 60 fps, one block that travels the whole time, three caption lines that swap on the first measured word,
and a real audio track: pink noise, exactly as long as the picture, normalised to -14 LUFS integrated the same way a
delivered film is. The pilot is never exempt from a gate; it earns the same verdict a delivery would.

    python3 fixtures/golden_pilot/make.py            # -> fixtures/golden_pilot/master.mp4
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DUR = 9.0
LUFS = -14.0


def measure_loudness(path):
    """the file's integrated loudness in LUFS, read with the same meter the mix is normalised with"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path,
                        "-af", "loudnorm=I=%.1f:TP=-1.5:LRA=11:print_format=json" % LUFS,
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        sys.exit("REFUSED: the loudness meter printed nothing for %s" % path)
    return json.loads(m.group(0))


def build_audio(out):
    """pink noise for exactly the film's length, two-pass loudnorm to -14 LUFS integrated, -1.5 dBTP ceiling"""
    first = measure_loudness_of_noise = None
    src = ["-f", "lavfi", "-i", "anoisesrc=color=pink:duration=%.3f:sample_rate=48000" % DUR]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src,
                        "-af", "loudnorm=I=%.1f:TP=-1.5:LRA=11:print_format=json" % LUFS,
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        sys.exit("REFUSED: could not measure the pilot's tone")
    first = json.loads(m.group(0))
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src,
                    "-af", ("loudnorm=I=%.1f:TP=-1.5:LRA=11:measured_I=%s:measured_TP=%s:measured_LRA=%s:"
                            "measured_thresh=%s:offset=%s:linear=true,aresample=48000" %
                            (LUFS, first["input_i"], first["input_tp"], first["input_lra"],
                             first["input_thresh"], first["target_offset"])),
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
                    "-shortest", out]

        subprocess.run(mux(audio), check=True)
        # the AAC encode moves the loudness a few tenths of a LU, so the delivered file is measured and corrected
        # until it lands on the target: the pilot is held to the same number a delivery is, not to a number it
        # would have had before encoding
        for k in range(3):
            got = float(measure_loudness(out)["input_i"])
            if abs(got - LUFS) <= 0.1:
                break
            fixed = os.path.join(tmp, "fixed%d.wav" % k)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio, "-af", "volume=%.2fdB" % (LUFS - got),
                            "-ac", "2", "-c:a", "pcm_s16le", fixed], check=True)
            audio = fixed
            subprocess.run(mux(audio), check=True)
    got = measure_loudness(out)["input_i"]
    print("built %s (%.1f MB, %.1f s, %.1f LUFS integrated)" %
          (os.path.relpath(out, REPO), os.path.getsize(out) / 1e6, DUR, float(got)))


if __name__ == "__main__":
    main()
