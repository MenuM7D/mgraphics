#!/usr/bin/env python3
"""The test film's mix: one calm bed under the twelve seconds, an object cue on each of the four,
a transient on each of the three cuts. Code-generated through the engine's own synth, so it is deterministic.

    python3 sound/gen.py      -> build/mix.wav (48 kHz stereo), build/mix.json (what was placed where)

The picture does not depend on this file: the frames render without it, and the mix is muxed last.
"""
import json, os, subprocess, sys, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from engine import synth  # noqa: E402

# The voice is a take, and a take is never committed: it sits beside the project as voice.wav (gitignored) and is
# declared in sources.json, so a checkout without it says "skipped: missing source" instead of dying on a path that
# only ever existed on the machine the film was built on.
WAV = Path(os.environ.get("MG_VOICE") or (HERE / "voice.wav"))
SR = 44100
DUR = 12.0
CUTS = [2.575, 7.042, 10.15]
SHOT_IN = [0.0, 2.575, 7.042, 10.15]

# --- the voice, at the mixer's rate
tmp = HERE / "build" / "voice44.wav"
tmp.parent.mkdir(exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(WAV), "-ac", "1", "-ar", str(SR), str(tmp)], check=True)
w = wave.open(str(tmp))
voice = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
n = int(DUR * SR)
voice = np.pad(voice, (0, max(0, n - len(voice))))[:n]

# --- the bed: calm, one seed, nothing that competes with a speaking voice
bed = synth.music_track({"style": "calm", "bpm": 84, "root": 45, "mode": "major", "seed": 1219}, DUR)[:n]
bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]

# duck the bed under the voice: it steps back while he talks and comes up in the gaps
win = int(0.050 * SR)
env = np.convolve(np.abs(voice), np.ones(win) / win, mode="same")
active = (env > 0.020).astype(np.float64)
k = int(0.150 * SR)
duck = np.convolve(active, np.ones(k) / k, mode="same")          # 0 in a gap, 1 under speech
duck = np.clip(duck * 1.6, 0.0, 1.0)
bed_gain = 10 ** (-13.0 / 20)
bed = bed * bed_gain * (1.0 - 0.62 * duck)

# --- the cues: an object arriving in each shot, a transient on each cut
def put(buf, snd, at, g):
    i = int(at * SR)
    if i < 0:
        snd = snd[-i:]; i = 0
    m = min(len(snd), len(buf) - i)
    if m > 0:
        buf[i:i + m] += snd[:m] * g

cues = []
FAMILY = {"boom": "subdrop", "whoosh": "whoosh", "click": "tick", "pop": "knock", "ding": "impact"}
def cue(at, kind, g, why, **p):
    put(mixbuf, synth.sfx(kind, seed=len(cues) + 3, **p), at, g)
    cues.append({"t": round(at, 3), "kind": kind, "gain": g, "event": why,
                 "family": FAMILY.get(kind, "tail"), "sample": kind,
                 "source": "sound/gen.py",
                 "licence": "original work: synthesised by this project's script through engine/synth.py, no third-party sample",
                 "why": why, "params": p or None})

mixbuf = np.zeros(n)
# object 1: the voice itself, its own loudness filling the frame
cue(0.22, "boom", 0.50, "object 1, the take's loudness arrives", d=1.10, sub=36)
# cut 1 -> object 2, the camera view
cue(CUTS[0], "whoosh", 0.26, "cut 1", d=0.26, up=False, lo=2600, hi=800)
cue(SHOT_IN[1] + 0.06, "whoosh", 0.24, "object 2, the camera view", d=0.55, up=True)
# cut 2 -> object 3, one playhead through photo and voice
cue(CUTS[1], "click", 0.20, "cut 2")
cue(SHOT_IN[2] + 0.05, "pop", 0.26, "object 3, the playhead lands", pitch=560)
# cut 3 -> object 4, the name
cue(CUTS[2], "whoosh", 0.24, "cut 3", d=0.24, up=False, lo=2600, hi=800)
cue(SHOT_IN[3] + 0.05, "ding", 0.30, "object 4, the name", f=1568)

mix = voice * 1.0 + bed + mixbuf
peak = float(np.abs(mix).max()) or 1.0
mix = mix * (0.85 / peak)                       # headroom; the loudness pass sets the delivery level
st = np.stack([mix, mix], axis=1)
pcm = np.clip(st * 32767.0, -32768, 32767).astype(np.int16)

out = HERE / "build" / "mix.wav"
o = wave.open(str(out), "w")
o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes(pcm.tobytes()); o.close()

v_rms = float(np.sqrt((voice ** 2).mean()))
b_rms = float(np.sqrt((bed ** 2).mean()))
# the mix is declared where the repo reads it: <project>/sound/cues.json, bed and cues, committed
(HERE / "sound").mkdir(exist_ok=True)
(HERE / "sound" / "cues.json").write_text(json.dumps({
    "music": {"track": "calm 84 bpm major, one seed", "source": "engine/synth.py music_track",
              "licence": "original work synthesised in the repo, no third-party sample"},
    "cues": [{k: v for k, v in c.items() if k != "params"} for c in cues]
}, ensure_ascii=False, indent=1), encoding="utf-8")
# the cue plan the cue gates read, merged into the motion table the film generates: one file, both halves of what the
# sound does (what moves, and what sounds). Generated here, never typed.
mp = HERE / "build" / "motions.json"
plan = json.loads(mp.read_text(encoding="utf-8")) if mp.exists() else {"motions": []}
plan["sfx"] = [{k: v for k, v in c.items() if k != "params"} for c in cues]
plan["music"] = {"track": "calm 84 bpm major", "source": "engine/synth.py music_track",
                 "licence": "original work synthesised in the repo, no third-party sample"}
mp.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
(HERE / "build" / "mix.json").write_text(json.dumps({
    "dur": DUR, "cues": cues, "voice_rms_db": round(20 * np.log10(v_rms + 1e-9), 1),
    "bed_rms_db": round(20 * np.log10(b_rms + 1e-9), 1),
    "bed_style": "calm 84 bpm major, seed 1219", "source": "engine/synth.py, code-generated, no third-party sample"
}, ensure_ascii=False, indent=1), encoding="utf-8")
print("mix.wav %.2f s, %d cues, voice %.1f dBFS rms, bed %.1f dBFS rms" % (DUR, len(cues), 20 * np.log10(v_rms + 1e-9), 20 * np.log10(b_rms + 1e-9)))
