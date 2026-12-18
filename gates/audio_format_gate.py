#!/usr/bin/env python3
"""GATE audio-format: the delivered film's audio is 48 kHz stereo, like every other film in the project.

The WhatsApp/Telegram film went out with a 44.1 kHz mono AAC track: the engine's mix renders mono at 44.1 kHz for its
own measurement, and the encode muxed that file as it was. Every other film in the project ships 48 kHz stereo, and a
delivery is not the place to discover that the mix's own format went through unchecked.

    python3 gates/audio_format_gate.py --project projects/<name>

Pass: an audio stream at 48000 Hz with two channels, in the delivered file.
Fail: anything else, including a film with no audio stream at all.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATE = 48000
CHANNELS = 2


def streams(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(path)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return []
    return json.loads(r.stdout or "{}").get("streams", [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    a = ap.parse_args()
    pdir = a.project if os.path.isabs(a.project) else os.path.join(ROOT, a.project)
    mp4s = sorted(f for f in os.listdir(pdir) if f.endswith(".mp4")) if os.path.isdir(pdir) else []
    if not mp4s:
        print("SKIP audio-format: no .mp4 in %s - nothing has been delivered" % a.project)
        return 0
    film = os.path.join(pdir, mp4s[-1])
    audio = [s for s in streams(film) if s.get("codec_type") == "audio"]
    if not audio:
        print("FAIL audio-format: %s has no audio stream" % mp4s[-1])
        return 1
    bad = []
    for s in audio:
        rate, ch = int(s.get("sample_rate") or 0), int(s.get("channels") or 0)
        if rate != RATE:
            bad.append("%d Hz" % rate)
        if ch != CHANNELS:
            bad.append("%d channel(s)" % ch)
    if bad:
        print("FAIL audio-format: %s carries %s, and the project delivers %d Hz %d-channel audio"
              % (mp4s[-1], " and ".join(bad), RATE, CHANNELS))
        print("  fix: mux the mix at %d Hz stereo (ffmpeg -ar %d -ac %d) and re-encode through "
              "tools/encode_film.py" % (RATE, RATE, CHANNELS))
        return 1
    print("PASS audio-format: %s carries %d Hz %d-channel audio" % (mp4s[-1], RATE, CHANNELS))
    return 0


if __name__ == "__main__":
    sys.exit(main())
