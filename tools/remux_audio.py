#!/usr/bin/env python3
"""Put a new master on a film whose picture has not changed: copy the video stream, mux the new audio.

    python3 tools/remux_audio.py --video projects/shopping3/shopping3_final_60fps.mp4 \
        --audio projects/shopping3/build/audio.m4a --out /tmp/x.mp4

No picture is encoded here: the video stream is copied bit for bit and only the audio is written, which is why this
is not a second encode path (gates/encode_gate.py exists to stop a hand-typed video encode, not a remux). The output is
probed before it is allowed to replace anything.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe_render  # noqa: E402


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", p],
                       capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--audio", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.video, "-i", a.audio,
                    "-map", "0:v:0", "-map", "1:a:0", "-c", "copy", "-shortest", "-movflags", "+faststart",
                    a.out], check=True)
    before, after = probe(a.video), probe(a.out)
    if not after:
        raise SystemExit("remux: the output cannot be probed")
    vb = next(s for s in before["streams"] if s["codec_type"] == "video")
    va = next(s for s in after["streams"] if s["codec_type"] == "video")
    for k in ("codec_name", "width", "height", "pix_fmt", "r_frame_rate", "nb_frames"):
        if vb.get(k) != va.get(k):
            raise SystemExit("remux: the video changed (%s %s -> %s)" % (k, vb.get(k), va.get(k)))
    fails = probe_render.probe(a.out)
    if fails:
        raise SystemExit("remux: probe failed:\n  " + "\n  ".join(fails))
    print("remux: %s -> %s, video copied (%s %sx%s %s), audio %s"
          % (os.path.basename(a.video), os.path.basename(a.out), va["codec_name"], va["width"], va["height"],
             va["pix_fmt"], next(s for s in after["streams"] if s["codec_type"] == "audio")["codec_name"]))


if __name__ == "__main__":
    main()
