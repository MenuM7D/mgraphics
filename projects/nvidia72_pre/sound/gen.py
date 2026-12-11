"""Sound for the pre-real-image cut: the room tone is generated here, and every element that enters has its own cue.

The rule the owner set: a sound for each movement, at its own moment, from varied voices, with no filler. So the cues
are derived from the film itself - every .el in every beat carries the time it lands, and the kind of sound is chosen
from what that element is. Nothing is placed on a timer.
"""
import json
import re
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent
SR = 24000
VOICE = Path("/downloads/speech-20261211-160356-063d716b.wav")

tm = json.loads((HERE / "timing.json").read_text(encoding="utf-8"))
env = json.loads((HERE / "env.json").read_text(encoding="utf-8"))
DUR = tm["dur"]
N = int(round(DUR * SR))
t = np.arange(N) / SR
rng = np.random.default_rng(11)


def read_wav(path):
    w = wave.open(str(path))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    if w.getnchannels() == 2:
        x = x.reshape(-1, 2).mean(axis=1)
    return x


def lowpass(x, hz):
    a = np.exp(-2 * np.pi * hz / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc = (1 - a) * x[i] + a * acc
        y[i] = acc
    return y


def env_exp(n, attack, decay):
    a = np.arange(n) / SR
    return np.minimum(1.0, a / max(1e-4, attack)) * np.exp(-a / max(1e-4, decay))


# --- the room: the same quiet bed the other cut uses, so the two films sit in one world -------------------------
bed = np.zeros(N)
for f, amp, lfo, ph in ((55.0, 0.55, 0.031, 0.0), (82.5, 0.30, 0.043, 1.7), (110.0, 0.26, 0.027, 3.1)):
    l = 0.65 + 0.35 * np.sin(2 * np.pi * lfo * t + ph)
    bed += amp * l * np.sin(2 * np.pi * f * t + ph)
air = rng.normal(0, 1, N)
air = lowpass(air, 1400) - lowpass(air, 320)
air /= max(1e-9, np.abs(air).max())
bed += 0.20 * air * (0.5 + 0.5 * np.sin(2 * np.pi * 0.013 * t + 0.6))
bed = lowpass(bed, 2600)
bed *= 0.16 / max(1e-9, np.abs(bed).max())
e = np.clip(np.asarray(env, float) / max(1e-9, np.percentile(env, 96)), 0, 1)
if len(e) > 1:
    k = np.hanning(9); k /= k.sum(); e = np.convolve(e, k, mode="same")
bed *= 1.0 - 0.60 * np.interp(t, np.linspace(0, DUR, len(e)), e)


# --- the voices of the film: ten short sounds, each made here, each with its own shape ------------------------
def tick(f=2600, dur=0.035):
    n = int(dur * SR); a = np.arange(n) / SR
    return np.sin(2 * np.pi * f * a) * np.exp(-a / 0.010) * 0.5


def tap(f=520, dur=0.10):
    n = int(dur * SR); a = np.arange(n) / SR
    body = np.sin(2 * np.pi * f * a) + 0.4 * np.sin(2 * np.pi * f * 2.02 * a)
    return body * np.exp(-a / 0.030) * 0.55


def thud(f=110, dur=0.22):
    n = int(dur * SR); a = np.arange(n) / SR
    return np.sin(2 * np.pi * f * a * (1 - 0.15 * a)) * np.exp(-a / 0.075) * 0.7


def ping(f=1320, dur=0.30):
    n = int(dur * SR); a = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * a) + 0.5 * np.sin(2 * np.pi * f * 2.76 * a)) * np.exp(-a / 0.11) * 0.42


def chime(f=880, dur=0.45):
    n = int(dur * SR); a = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * a) + 0.6 * np.sin(2 * np.pi * f * 1.5 * a)
            + 0.35 * np.sin(2 * np.pi * f * 2.0 * a)) * np.exp(-a / 0.18) * 0.34


def whoosh(dur=0.26):
    n = int(dur * SR)
    x = rng.normal(0, 1, n)
    x = lowpass(np.abs(x), 2200) * np.sign(x)
    a = np.arange(n) / SR
    return x * np.sin(np.pi * a / dur) ** 2 * 0.5


def page(dur=0.18):
    n = int(dur * SR)
    x = rng.normal(0, 1, n) * env_exp(n, 0.004, 0.05)
    return lowpass(x, 5200) * 0.35


def swell(f=330, dur=0.40):
    n = int(dur * SR); a = np.arange(n) / SR
    return np.sin(2 * np.pi * f * a * (1 + 0.4 * a)) * np.sin(np.pi * a / dur) ** 2 * 0.4


def glass(f=1760, dur=0.36):
    n = int(dur * SR); a = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * a) * 0.5 + np.sin(2 * np.pi * f * 2.4 * a) * 0.25) * np.exp(-a / 0.13) * 0.36


def click(dur=0.05):
    n = int(dur * SR); a = np.arange(n) / SR
    return (rng.normal(0, 1, n) * np.exp(-a / 0.006)) * 0.30


VOICES = {"tick": tick, "tap": tap, "thud": thud, "ping": ping, "chime": chime,
          "whoosh": whoosh, "page": page, "swell": swell, "glass": glass, "click": click}

# which voice a given element gets, by what it is in the film
ROLE = {
    "num": ("chime", 0.34), "drow": ("tap", 0.26), "foot": ("page", 0.22), "stg": ("thud", 0.30),
    "rail": ("click", 0.18), "dcard": ("tap", 0.26), "col": ("thud", 0.30), "chips": ("tick", 0.22),
    "lrow": ("tap", 0.26), "lic2": ("thud", 0.28), "ask": ("glass", 0.30),
}

html = (HERE / "film.html").read_text(encoding="utf-8")
i = html.index("const BEATS = "); j = html.index(";\nconst WORDS", i)
beats = json.loads(html[i + len("const BEATS = "):j])

cues = []
for bi, b in enumerate(beats):
    body = b.get("html", "")
    for m in re.finditer(r'<div class="el ([a-z0-9]+)" data-t="([0-9.]+)"', body):
        cls, at = m.group(1), float(m.group(2))
        role = re.sub(r"\d+$", "", cls)
        kind, gain = ROLE.get(role, ("tap", 0.24))
        cues.append({"t": round(at, 3), "kind": kind, "gain": gain,
                     "event": "the %s element of beat %d enters" % (role, bi + 1)})
# the cut between beats: one swell under each cross-fade, a different voice from the elements
for bi, b in enumerate(beats[1:], start=2):
    cues.append({"t": round(b["t0"] - 0.02, 3), "kind": "swell", "gain": 0.26,
                 "event": "cross-fade into beat %d" % bi})

# keep the head and the tail clean and the cues apart, as the gate requires
HEAD, TAIL, GAP = 0.20, 0.30, 0.12
cues = [c for c in cues if HEAD <= c["t"] <= DUR - TAIL]
cues.sort(key=lambda c: c["t"])
kept = []
for c in cues:
    if kept and c["t"] - kept[-1]["t"] < GAP:
        # an element that lands on top of another still gets its own sound: it moves a hair later, not away
        c = dict(c, t=round(kept[-1]["t"] + GAP, 3))
        if c["t"] > DUR - TAIL:
            continue
    kept.append(c)
cues = kept

sfx = np.zeros(N)
for c in cues:
    v = VOICES[c["kind"]]()
    i0 = int(round(c["t"] * SR))
    n = min(len(v), N - i0)
    sfx[i0:i0 + n] += v[:n] * c["gain"]

voice = read_wav(VOICE)
if len(voice) < N:
    voice = np.pad(voice, (0, N - len(voice)))
mix = voice + bed + sfx
peak = np.abs(mix).max()
CEIL = 10 ** (-1.0 / 20)
if peak > CEIL:
    mix *= CEIL / peak

out = HERE / "sound"
out.mkdir(exist_ok=True)
with wave.open(str(out / "mix.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())

decl = [{"t": c["t"], "kind": c["kind"], "gain": c["gain"], "event": c["event"],
         "source": "sound/gen.py",
         "licence": "original work generated here, no third-party sample"} for c in cues]
(out / "cues.json").write_text(json.dumps(decl, ensure_ascii=False, indent=1), encoding="utf-8")

kinds = sorted({c["kind"] for c in cues})
rms = lambda a: 20 * np.log10(max(1e-9, np.sqrt(np.mean(a ** 2))))
print("cues %d, kinds %d %s" % (len(cues), len(kinds), kinds))
print("bed %.1f dB, sfx %.1f dB, mix peak %.3f (%.1f dBFS), %.2f s"
      % (rms(bed), rms(sfx), np.abs(mix).max(), 20 * np.log10(np.abs(mix).max()), len(mix) / SR))
