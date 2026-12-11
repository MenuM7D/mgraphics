"""Bed and effects for the NVIDIA film: the room tone is generated here, the effects come from the project bank.

The voice is the score. Every effect is placed on a word the voice actually says, and the bed ducks under the
measured loudness envelope of the narration (env.json), so nothing competes with the words.
"""
import json
import subprocess
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SR = 24000
VOICE = Path("/downloads/speech-20261211-160356-063d716b.wav")
BANK = Path("/downloads/mg/mgraphics/projects/wa_scheduled/sound/sfx_bank")

tm = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
env = json.loads((HERE / "env.json").read_text(encoding="utf-8"))
DUR = tm["voice_dur"] if "voice_dur" in tm else 64.20
N = int(round(DUR * SR))


def read_wav(path):
    w = wave.open(str(path))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    sr = w.getframerate()
    if w.getnchannels() == 2:
        x = x.reshape(-1, 2).mean(axis=1)
    if sr != SR:
        t0 = np.arange(len(x)) / sr
        t1 = np.arange(int(len(x) * SR / sr)) / SR
        x = np.interp(t1, t0, x)
    return x


def lowpass(x, hz):
    a = np.exp(-2 * np.pi * hz / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


t = np.arange(N) / SR
rng = np.random.default_rng(7)

# --- the room: a low drone that breathes, and air above it ------------------------------------------------
bed = np.zeros(N)
for f, amp, lfo_hz, phase in ((55.0, 0.55, 0.031, 0.0), (82.5, 0.30, 0.043, 1.7),
                              (110.0, 0.26, 0.027, 3.1), (164.8, 0.10, 0.019, 4.4)):
    lfo = 0.65 + 0.35 * np.sin(2 * np.pi * lfo_hz * t + phase)
    bed += amp * lfo * np.sin(2 * np.pi * f * t + phase)
    bed += amp * 0.35 * lfo * np.sin(2 * np.pi * (f + 0.17) * t + phase * 1.3)

air = rng.normal(0, 1, N)
air = lowpass(air, 1400) - lowpass(air, 320)          # a band of soft air, no hiss
air /= max(1e-9, np.abs(air).max())
bed += 0.22 * air * (0.5 + 0.5 * np.sin(2 * np.pi * 0.013 * t + 0.6))

# one slow pulse every four seconds, the room keeping time under the voice
for k in range(int(DUR / 4) + 1):
    at = 0.6 + k * 4.0
    if at >= DUR:
        break
    i0 = int(at * SR)
    n = int(0.9 * SR)
    seg = np.exp(-np.arange(n) / (0.28 * SR)) * np.sin(2 * np.pi * 55.0 * np.arange(n) / SR)
    bed[i0:i0 + n] += 0.10 * seg[:max(0, min(n, N - i0))]

bed = lowpass(bed, 2600)
bed *= 0.18 / max(1e-9, np.abs(bed).max())

# --- duck under the voice: env.json is the measured loudness per render frame ---------------------------------
e = np.asarray(env, dtype=float)
e = np.clip(e / max(1e-9, np.percentile(e, 96)), 0, 1)
if len(e) > 1:
    k = np.hanning(9); k /= k.sum()
    e = np.convolve(e, k, mode="same")
t_env = np.linspace(0, DUR, len(e))
duck = 1.0 - 0.62 * np.interp(t, t_env, e)
bed *= duck

# --- effects on the words that carry them --------------------------------------------------------------------
def word_time(w):
    for x in tm["words"]:
        if x["w"].strip("،.!?") == w:
            return x["s"]
    raise SystemExit("word not spoken: %s" % w)


sfx = np.zeros(N)
placed = []


def place(name, at, gain):
    x = read_wav(BANK / name) * gain
    i0 = max(0, int(round(at * SR)))
    n = min(len(x), N - i0)
    sfx[i0:i0 + n] += x[:n]
    placed.append((name, round(at, 2), round(gain, 3)))


for b in tm["beats"][1:]:
    place("cut_0.wav", b["t0"] - 0.02, 0.16)
for w, g in (("٧٢", 0.20), ("DeepSeek", 0.16), ("Nemotron-CC", 0.16), ("السؤال", 0.18)):
    place("notify_0.wav", word_time(w), g)

voice = read_wav(VOICE)
if len(voice) < N:
    voice = np.pad(voice, (0, N - len(voice)))

mix = voice + bed + sfx
peak = np.abs(mix).max()
CEIL = 10 ** (-1.0 / 20)          # -1 dBFS: headroom for phone playback
if peak > CEIL:
    mix *= CEIL / peak
out = HERE / "sound"
out.mkdir(exist_ok=True)
with wave.open(str(out / "mix.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

rms = lambda a: 20 * np.log10(max(1e-9, np.sqrt(np.mean(a ** 2))))
print("bed rms %.1f dB, voice rms %.1f dB, mix rms %.1f dB, peak %.3f" % (rms(bed), rms(voice), rms(mix), peak))
print("effects:", placed)
print("mix:", out / "mix.wav", round(len(mix) / SR, 2), "s")
