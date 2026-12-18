"""Build the soundcheck film: a short real film whose only job is to be measured.

The master rule is -14 LUFS / -1 dBTP, and an integrated loudness needs three seconds of audio before ebur128 will
report one (EBU R 128). The golden fixture is 1.5 s and stays 1.5 s, so the loudness gate stands down on it with that
reason - which leaves the rule with nothing to measure in CI. This fixture is the file it measures: 4.5 s, encoded the
way a delivery is encoded (1080x1920, 60 fps, h264 yuv420p, an audio track), with its sound made by the engine and
passed through a real palette and the real master chain. No third-party sample, nothing paid.

    python3 fixtures/soundcheck/make_soundcheck.py
    python3 gates/loudness_gate.py --project fixtures/soundcheck
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))

from engine import palette as palmod      # noqa: E402
from engine import sfx as sfxmod          # noqa: E402
from engine import synth                  # noqa: E402

DUR = 4.5
SR = 48000
build = HERE / "build"
build.mkdir(exist_ok=True)

pal = palmod.build("soundcheck")
print("palette: %s, seed %s, archetype %s" % (pal["film"], pal["seed"], pal["archetype"]))

# the bed: one voiced cue per family the table holds, spaced so no two overlap, each through the film's palette chain
table = json.loads((ROOT / "sound" / "motion_sound.json").read_text(encoding="utf-8"))
# the bed is continuous, like a film's: cues every 0.35 s with the palette's own tails overlapping, so the master
# chain sees the material it was designed for instead of ten isolated transients
bed = np.zeros(int(DUR * SR), np.float32)
kinds = ["pop", "whoosh", "pop", "riser", "pop", "whoosh"]
for i in range(int((DUR - 0.5) / 0.35)):
    y = synth.sfx(kinds[i % len(kinds)], seed=pal["seed"] + i)
    y = sfxmod.palette_chain(y, pal)
    y = y / (np.abs(y).max() + 1e-9) * (10 ** (-20.0 / 20.0))
    at = int((0.35 + i * 0.35) * SR)
    end = min(len(bed), at + len(y))
    bed[at:end] += y[:end - at]

# the bed is brought to a working level before the master chain: five sparse cues sit near -33 LUFS, and asking the
# master for 20 dB of gain pushes the limiter into a true-peak overshoot that no amount of looping fixes
raw = build / "mix.wav"
w = wave.open(str(raw), "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()
pre = sfxmod.ebur128(raw)
if pre and pre["i"] < -23.0:
    bed = bed * (10 ** ((-22.0 - pre["i"]) / 20.0))
    print("bed: %.1f LUFS, lifted to about -20 before the master" % pre["i"])
w = wave.open(str(raw), "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(bed, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()

audio = build / "audio.m4a"
meas = sfxmod.master(raw, audio)          # loudnorm two-pass, gain into the limiter, measured with ebur128
print("master: %.2f LUFS, %.2f dBTP, LRA %.1f" % (meas["i"], meas["tp"], meas["lra"] or 0.0))

out = HERE / "soundcheck_60fps.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "color=c=0x141210:s=1080x1920:r=60:d=%s" % DUR,
                "-i", str(audio),
                "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-r", "60", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                "-shortest", str(out)], check=True)
(build / "timeline.json").write_text(json.dumps({"total": DUR, "fps": 60}, indent=1) + "\n", encoding="utf-8")
(build / "render-provenance.json").write_text(json.dumps({
    "mode": "delivery", "frames": int(DUR * 60), "fps": 60, "size": [1080, 1920],
    "source": "fixtures/soundcheck/make_soundcheck.py"}, indent=1) + "\n", encoding="utf-8")
print("soundcheck: %s (%.2f s)" % (out.name, DUR))
