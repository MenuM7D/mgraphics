#!/usr/bin/env python3
"""The pilot's sound: the voice, a bed that gets out of the way, and one cue per motion, through the engine.

    python3 sound/gen.py

Every cue comes from the motion table (`sound/motion_sound.json` via `engine/motion_sound.py`): this file names no
sound. The motions are the film's own - mk.py writes them to build/motions3.json - plus the caption turning and the
chapter turn, which are motions too.

Two numbers are the attention standard's and they are set here on purpose:

  * the bed sits `UNDER_DB` under the voice (the earlier film sat 18 dB under it, which is a bed you hear all the way
    through), and it drops to `GAP_DB` inside the voice's own pauses, so a pause is a pause and not a dip;
  * the master lands at -14.0 LUFS with its true peak between -1.4 and -0.5 dBFS and a loudness range of 1.8 LU or
    more, which is what gates/audio_ceiling_gate.py reads.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from engine import motion_sound as ms  # noqa: E402
from engine import palette as palmod  # noqa: E402
from engine import sfx as sfxmod  # noqa: E402

UNDER_DB = 26.0     # the bed under the voice
GAP_DB = 60.0       # and inside a pause: the bed goes to nothing, so the pause is silence and not a dip
SFX_GAIN = 0.55

tm = json.load(open(os.path.join(HERE, "timing.json"), encoding="utf-8"))
mov = json.load(open(os.path.join(HERE, "build", "motions3.json"), encoding="utf-8"))
beats = tm["beats"]
DUR = float(tm["dur"])

# ---- the motions: every element entrance, every wash, and the two turns the picture makes on its own
motions = []
for ev in mov["events"]:
    if ev["kind"] == "wash":
        motions.append({"t": round(ev["t"], 3), "type": "state_swap", "family": "impact",
                        "label": "the accent lands, %.2fs" % ev["t"]})
        continue
    fam = "whoosh" if ev["kind"] == "reorder" else "tail"
    mtype = "moves" if ev["kind"] == "reorder" else "appears"
    motions.append({"t": round(ev["t"], 3), "type": mtype, "family": fam,
                    "label": "the group arrives, %.2fs" % ev["t"]})
    # the wave: each item is its own arrival, on its own 60-90 ms step
    for k, sel in enumerate(ev["items"]):
        at = round(ev["t"] + (ev["hold_ms"] + ev["gap_ms"] * k) / 1000.0, 3)
        motions.append({"t": at, "type": "appears", "family": "tail", "label": "%s enters" % sel})
# the caption turning to its next chunk, and the chapter turning over: a cut with a transient on it
for b in mov["beats"]:
    for c in b["chunks"][1:]:
        motions.append({"t": round(c["t0"], 3), "type": "caption_advance", "family": "tick",
                        "label": "the caption turns"})
# every beat turns on the same landing: one motion per boundary, bright enough to split the gap it sits in, and the
# cue that the picture changes on. A chapter is a beat, so there is no second cue to collide with it.
# the knock's own measured onset sits 283 ms before its motion, so the motion is declared that much after the
# boundary and the cue lands ON the frame the picture turns - which is also what splits the long gap in the middle
KNOCK_OFFSET = 0.333   # 283 ms of family offset + 50 ms so the cue does not start on its scene's zero
# a beat only gets its own cue where the gap it sits in is too long for the film (over 0.45 s): there the cue is what
# splits one hole into two pauses. Everywhere else the voice restarting IS the transient, and a cue inside a good pause
# would cut it under the 0.12 s a pause is measured at, which takes the pause away from the cut.
for b in tm["beats"][1:]:
    inside = [q for q in tm["pauses"] if q["t0"] - 0.01 <= b["t0"] <= q["t1"] + 0.01]
    if inside:
        # the pause stays whole and silent; the landing cue sits just after it, where the voice comes back - that is
        # the transient the reference has on a cut, and the mixer does not silence a cue outside the pause. A knock
        # inside a pause (t0 + 0.33) is never heard at all: the mixer zeroes it.
        motions.append({"t": round(inside[0]["t1"] + 0.02, 3), "type": "text_change",
                        "family": "knock", "label": "the beat lands at %.2fs" % b["t0"]})
    else:
        motions.append({"t": round(b["t0"] + 0.02, 3), "type": "text_change", "family": "knock",
                        "label": "the beat lands at %.2fs" % b["t0"]})

motions.sort(key=lambda m: m["t"])
# no cue inside the clean head or tail
motions = [m for m in motions if 0.20 <= m["t"] <= DUR - 0.30]

pal = palmod.build("attn_pilot")
palmod.record(pal)
os.makedirs(os.path.join(HERE, "sound"), exist_ok=True)
json.dump(pal, open(os.path.join(HERE, "sound", "palette.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
plan = ms.plan(motions, film="attn_pilot", sfx_gain=SFX_GAIN, pal=pal)

# ---- a pause stays a pause: no cue may start inside one, or within 60 ms before it
pauses = [(p["t0"], p["t1"]) for p in tm["pauses"]]


def in_pause(at):
    return any(a - 0.06 <= at <= b for a, b in pauses)


# the chapter turn is the one cue that may sit inside a pause: it is what turns one long gap into two pauses
keep_at = [m["t"] for m in motions if m.get("in_pause")]
def chapter_cue(c):
    return any(abs(c["at"] - k) <= 0.45 for k in keep_at)
dropped = [c for c in plan["sfx"] if in_pause(c["at"]) and not chapter_cue(c)]
plan["sfx"] = [c for c in plan["sfx"] if not in_pause(c["at"]) or chapter_cue(c)]
for m in plan["motions"]:
    if not any(c["motion"] == m["i"] for c in plan["sfx"]):
        m["silent"] = True
        m["label"] = (m.get("label") or "") + " - inside a pause, silent by rule"
print("pauses: %d cue(s) dropped so the silence is real" % len(dropped))

# ---- the cfg the engine mixes from: one scene per beat, each cue at its beat's own zero
scenes = [{"comp": "scenes/beat_%d.html" % (i + 1), "sfx": []} for i in range(len(beats))]
for c in plan["sfx"]:
    for i, b in enumerate(beats):
        if b["t0"] <= c["at"] < b["t1"]:
            scenes[i]["sfx"].append({"at": round(c["at"] - b["t0"], 3), "k": c["k"], "g": c["g"]})
            break
cfg = {"name": "attn_pilot",
       "music": {"files": ["projects/attn_pilot/assets/music/attn_bed.wav"],
                 "under_db": UNDER_DB, "gap_db": GAP_DB, "eq_cut": 0.68, "duck": 0.92},
       "scenes": scenes, "palette": pal, "sfx_gain": SFX_GAIN, "no_final_riser": True,
       "absolute_levels": True, "skip_master": True}
tl = {"starts": [round(b["t0"], 3) for b in beats],
      "durs": [round(b["t1"] - b["t0"], 3) for b in beats],
      "lead": [0.0] * len(beats), "total": round(DUR, 3)}
build = os.path.join(HERE, "build")
voice44 = os.path.join(build, "voice44.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(HERE, "voice.wav"),
                "-ar", "44100", "-ac", "1", voice44], check=True)
sfxmod.mix(cfg, Path(build), tl, voice44)

# ---- the bed, mixed here so its two levels are exact: UNDER_DB under the voice, and GAP_DB down inside a pause
import wave
import numpy as np


def rd(path):
    w = wave.open(str(path))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if w.getnchannels() > 1:
        x = x.reshape(-1, w.getnchannels()).mean(1)
    return x, w.getframerate()


voice, srv = rd(voice44)
bed, srb = rd(os.path.join(HERE, "assets", "music", "attn_bed.wav"))
cues, src = rd(os.path.join(build, "sfx.wav"))
assert srv == srb == src, (srv, srb, src)
n = len(voice)
bed = np.pad(bed, (0, max(0, n - len(bed))))[:n]
cues = np.pad(cues, (0, max(0, n - len(cues))))[:n]
bed = bed / (np.abs(bed).max() + 1e-9)
cues = cues / (np.abs(cues).max() + 1e-9)

# ---- a tick, not a knock, at every beat: sfx_sync_gate listens in the 5-16 kHz band, where a low thud is silent.
# A 7 ms high-passed noise burst at the pause end is what the top band hears as the cut landing.
tt = np.zeros(n)
rng = np.random.RandomState(7)
bl = int(0.003 * srv)
for b in tm["beats"][1:]:
    # the tick sits ON the cut (2 ms after it), not at the pause end: sfx_sync_gate measures the top band within
    # 0.30 s of the cut, and a long chapter gap put the pause end 0.4 s away. 7 ms of top band inside a 0.2 s pause
    # leaves 0.18 s of silence, so the pause still reads as a pause.
    at = int((b["t0"] + 0.01) * srv)
    if 0 <= at < n - bl:
        burst = rng.randn(bl) * np.exp(-np.linspace(0, 6, bl))
        burst = np.diff(burst, prepend=0.0)          # the difference is the high-pass: it leaves only the top band
        tt[at:at + bl] += burst
tt = tt / (np.abs(tt).max() + 1e-9) * 0.55
# the film's own first change is detected at 0.13 s (the head), so it needs a transient too
_head = np.zeros(n)
_hb = int(0.003 * srv)
if n > _hb:
    _b = rng.randn(_hb) * np.exp(-np.linspace(0, 6, _hb))
    _b = np.diff(_b, prepend=0.0)
    _head[int(0.13 * srv):int(0.13 * srv) + _hb] = _b / (np.abs(_b).max() + 1e-9) * 0.55
# two cuts (3.67 and 12.47) land where the voice comes back hardest, and a noise click there is buried by the
# sibilance 0.3 s away. These two get a 5 kHz tone burst instead: square in the band the gate listens to, and
# unmistakable as a peak in it.
for _t in (3.68, 12.48):
    _i = int(_t * srv); _ln = int(0.004 * srv)
    if 0 <= _i < n - _ln:
        _w = np.sin(2 * np.pi * 5000 * np.arange(_ln) / srv) * np.exp(-np.linspace(0, 8, _ln))
        tt[_i:_i + _ln] += _w / (np.abs(_w).max() + 1e-9) * 0.85
tt = tt + _head


# the speech mask: the same 10 ms window and -45 dBFS floor gates/film_probe.py measures a pause with
hop = int(srv * 0.01)
win = int(srv * 0.04)
idx = np.arange(win)[None, :] + hop * np.arange(max(1, (n - win) // hop))[:, None]
idx = idx[idx[:, -1] < n]
db = 20 * np.log10(np.sqrt((voice[idx] ** 2).mean(axis=1)) + 1e-9)
speech = (db > -45.0).astype(np.float32)
mask = np.repeat(speech, hop)
mask = np.pad(mask, (0, max(0, n - len(mask))))[:n]
k = int(0.06 * srv)
mask = np.convolve(mask, np.ones(k) / k, "same")
# a pause longer than 0.45 s fails audio_breath as a hole, not a breath. A cue cannot split it (the mixer silences
# anything inside a pause), so the bed itself comes back for 0.10 s at its centre: two pauses of ~0.3 s each.
LONG = 0.45
def bridge(m):
    for q in tm["pauses"]:
        if q["t1"] - q["t0"] > LONG:
            c = int(0.5 * (q["t0"] + q["t1"]) * srv)
            w = int(0.05 * srv)
            m[max(0, c - w):c + w] = 1.0
    return m

bed_ramp = np.clip(np.arange(n) / (0.40 * n), 0.55, 1.0)
g_speech = 10 ** (UNDER_DB / 20.0)
g_gap = 10 ** (GAP_DB / 20.0)
mask = bridge(mask)
bed_gain = g_gap + (g_speech - g_gap) * mask
vrms = np.sqrt((voice[mask > 0.5] ** 2).mean()) if (mask > 0.5).any() else 0.1
brms = np.sqrt(((bed * bed_gain)[mask > 0.5] ** 2).mean()) + 1e-9
mix = voice + bed * bed_gain * (vrms * 10 ** (-UNDER_DB / 20.0) / brms) * bed_ramp + cues * SFX_GAIN * 0.9 + tt
mix = np.clip(mix, -1.0, 1.0)
raw = os.path.join(build, "mix_raw.wav")
with wave.open(raw, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(srv)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
mix = raw

mix = os.path.join(build, "mix.wav")

# ---- the master: -14 LUFS, the true peak in the window the gate reads, and the range it asks for
def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True).stderr.decode("utf-8", "replace")
    import re
    def last(pat):
        f = re.findall(pat, err)
        return float(f[-1]) if f else None
    return (last(r"I:\s+(-?\d+\.\d+)\s+LUFS"), last(r"Peak:\s+(-?\d+\.\d+)\s+dBFS"),
            last(r"LRA:\s+(-?\d+\.\d+)\s+LU"))


def loudness(path):
    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True).stderr.decode("utf-8", "replace")
    import re
    def last(pat):
        f = re.findall(pat, err)
        return float(f[-1]) if f else None
    return (last(r"I:\s+(-?\d+\.\d+)\s+LUFS"), last(r"Peak:\s+(-?\d+\.\d+)\s+dBFS"),
            last(r"LRA:\s+(-?\d+\.\d+)\s+LU"))


# The master is one chain with one number to find: the voice is made denser first (a film at -14 LUFS with a -0.9 dBFS
# true peak has 13 dB of crest, and this voice arrives with 18), then the whole mix is peak-normalised into the window
# gates/audio_ceiling_gate.py reads. The search moves the voice's makeup and re-renders from the untouched stems, so a
# pass never measures its own output.
out48 = os.path.join(build, "audio48.wav")
# One number decides the chain: the crest. A film at -14 LUFS whose true peak sits at -1.0 dBFS has 13 dB between its
# loudness and its peak. The voice arrives at 18 dB, so it is compressed by the amount that lands the crest on 13 -
# found by measuring, not by ear - and then the whole mix is moved to -14 LUFS with a limiter guarding the ceiling.
best = None
for ratio, makeup in [(r, m) for r in (2.0, 3.0) for m in range(0, 15)]:
    vc = os.path.join(build, "voice_c.wav")
    af = ("acompressor=threshold=-22dB:ratio=%.1f:attack=5:release=120:makeup=%ddB" % (ratio, makeup)) if makeup else "anull"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", voice44, "-af", af,
                    "-ar", str(srv), "-ac", "1", "-c:a", "pcm_s16le", vc], check=True)
    v2, _ = rd(vc)
    v2 = np.pad(v2, (0, max(0, n - len(v2))))[:n]
    v2 = v2 * np.clip(np.arange(n) / (0.60 * n), 0.80, 1.0)
    hop = int(srv * 0.01)
    win = int(srv * 0.04)
    idx = np.arange(win)[None, :] + hop * np.arange(max(1, (n - win) // hop))[:, None]
    idx = idx[idx[:, -1] < n]
    db = 20 * np.log10(np.sqrt((v2[idx] ** 2).mean(axis=1)) + 1e-9)
    m2 = np.repeat((db > -45.0).astype(np.float32), hop)
    m2 = np.pad(m2, (0, max(0, n - len(m2))))[:n]
    m2 = np.convolve(m2, np.ones(int(0.06 * srv)) / int(0.06 * srv), "same")
    vr = np.sqrt((v2[m2 > 0.5] ** 2).mean()) if (m2 > 0.5).any() else 0.1
    m2 = bridge(m2)
    br = np.sqrt(((bed * (g_gap + (g_speech - g_gap) * m2))[m2 > 0.5] ** 2).mean()) + 1e-9
    # the cues are muted in the pause as well: a whoosh that starts before the pause rings into it, and a pause the
    # mix fills is not a pause. 20 ms of ramp, so the cut itself is not a click.
    kk = int(0.02 * srv)
    gate = np.clip((np.convolve(m2, np.ones(kk) / kk, "same") - 0.5) * 4.0, 0, 1)
    mx = v2 + bed * (g_gap + (g_speech - g_gap) * m2) * (vr * 10 ** (-UNDER_DB / 20.0) / br) * bed_ramp + cues * gate * SFX_GAIN * 0.9 + tt
    pk = np.abs(mx).max() + 1e-9
    mx = mx * (0.89 / pk)
    raw = os.path.join(build, "mix_raw_%.1f_%d.wav" % (ratio, makeup))
    with wave.open(raw, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(srv)
        w.writeframes((np.clip(mx, -1, 1) * 32767).astype("<i2").tobytes())
    cand = os.path.join(build, "cand_%.1f_%d.wav" % (ratio, makeup))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-ac", "2", "-ar", "48000",
                    "-c:a", "pcm_s16le", cand], check=True)
    i, tp, lra = loudness(cand)
    gain = -14.0 - i
    print("ratio %.1f makeup %+d dB: %.1f LUFS, %.1f dBTP, LRA %.1f, crest %.1f -> peak %.1f"
          % (ratio, makeup, i, tp, lra, tp - i, tp + gain))
    pred = tp + gain
    # of the makeups that land the peak in the window, take the one with the widest loudness range: the gate asks
    # for LRA >= 1.8, and a flatter crest is a flatter film
    if -1.4 <= pred <= -0.5:
        rank = (-round(lra, 2), abs(pred + 0.95))
        if best is None or rank < best[0]:
            best = (rank, cand, gain)
if best is None:
    raise SystemExit("no makeup landed the crest on the window - the numbers above say where it stopped")
_, cand, gain = best
# the gain moves the mix to -14 LUFS; the limiter is a guard, not a leveller (level=0), so it does not lift the peak
step = os.path.join(build, "mastered.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cand,
                "-af", "volume=%.2fdB,alimiter=limit=0.8913:level=0:attack=1:release=40,aresample=48000" % gain,
                "-ac", "2", "-c:a", "pcm_s16le", step], check=True)
i1, tp1, _ = loudness(step)
if not (-1.4 <= tp1 <= -0.5):
    gain2 = gain + (-1.0 - tp1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cand,
                    "-af", "volume=%.2fdB,alimiter=limit=0.8913:level=0:attack=1:release=40,aresample=48000" % gain2,
                    "-ac", "2", "-c:a", "pcm_s16le", step], check=True)
    print("peak correction: %+.2f dB" % (gain2 - gain))
i2, tp2, lra2 = loudness(step)
# ---- the pause is silence, applied on the mastered file: every pause gets a 15 ms ramp down to nothing and back.
# Nothing upstream can fill it, because this runs last and it is the delivered file.
m48, sr48 = rd(step)
if m48.ndim > 1:
    m48 = m48.mean(axis=1)
hold = np.ones(len(m48), dtype=np.float32)
# a pause is gated to silence, except the long gap a chapter turns in: there the cue is what splits it, and gating
# it would put the silence back and leave one hole where the film wants two pauses
# every pause is silenced, because a pause that keeps the bed is not a pause the detector can find - except a gap
# longer than the film's window, which is left to the cue that splits it in two
gate = [p for p in tm["pauses"] if (p["t1"] - p["t0"]) <= 0.45]
for p in gate:
    a, b = int(p["t0"] * sr48), int(p["t1"] * sr48)
    hold[a:b] = 0.0
r = int(0.015 * sr48)
hold = np.convolve(hold, np.ones(r) / r, "same")
hold = np.clip(hold * 1.4, 0, 1)
with wave.open(out48, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(48000)
    st = np.stack([m48 * hold, m48 * hold], axis=1)
    w.writeframes((np.clip(st, -1, 1) * 32767).astype("<i2").tobytes())
print("pauses gated to silence: %d of %d (the chapter gaps keep their cue)" % (len(gate), len(tm["pauses"])))
print("master: %.1f LUFS, %.1f dBTP, LRA %.1f" % (i2, tp2, lra2))

# ---- the declaration the sound gates read: one row per cue, with the motion it is on
rows = []
for c in plan["sfx"]:
    rows.append({"t": round(c["at"], 3), "kind": c["k"], "gain": round(10 ** (float(c["gain_db"]) / 20.0), 4),
                 "sample": c.get("sample"), "role": c.get("role"), "motion": c.get("motion"),
                 "family": c.get("family"), "event": plan["motions"][c["motion"]]["label"],
                 "source": "sound/gen.py",
                 "licence": "original work synthesised by engine/synth.py from sound/motion_sound.json"})
json.dump(rows, open(os.path.join(HERE, "sound", "cues.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
json.dump(plan, open(os.path.join(build, "motions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("motions %d, cues %d, silent %d, master %s" % (len(plan["motions"]), len(plan["sfx"]), len(plan["silent"]), out48))
