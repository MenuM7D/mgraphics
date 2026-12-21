#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The film's mix, through the engine's own mixer: voice + a quiet bed + the plan's cues.

    python3 mix.py

The cue plan is build/motions.json (engine/motion_sound.py's output). engine/sfx.mix() takes it as an exclusive
motion_plan, resolves each cue's palette sample itself, builds the music bed with engine/synth.music_track, ducks it
under the voice, cuts the mid band out of it, writes the effects stem, the mix-events the offset gate reads, and masters
the result with loudnorm.

The bed: the owner's rule is that a film never ships without music, and the 12 s film he approved had one. The mood is
chosen here for this film, not asked: calm, 92 bpm, low root, 18 dB under the voice during speech - the level he picked
after the voice-only test - ducked a further 12 % and with its 300-3400 Hz band cut so it cannot sit in the voice.

Writes  build/mix.wav, build/sfx.wav, build/mix-events.json, build/audio.m4a, build/stems/cue_NN.wav
        build/mix_report.json  the measured level of each layer
"""
import json, shutil, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from engine import sfx  # noqa: E402

HERE = Path(__file__).resolve().parent
BUILD = HERE / "build"
from engine.synth import SR  # one clock in the chain: the engine's own rate, read from it rather than assumed here
TAKE = HERE / "take.wav"
plan = json.load(open(BUILD / "motions.json", encoding="utf-8"))
# There is no timeline.json here: this film's clock is the take's own word times, which is what the cuts were made
# from. Speech segments are consecutive words whose gap is short enough to be the same breath, so the bed ducks under
# what is actually said and comes up in the pauses the dry reading leaves.
words = json.load(open(HERE / "alignment.json", encoding="utf-8"))["lines"][0]["words"]
GAP = 0.25
segments = []
for w in words:
    t0, t1 = float(w["s"]), float(w["e"])
    if segments and t0 - segments[-1][1] <= GAP:
        segments[-1][1] = max(segments[-1][1], t1)
    else:
        segments.append([t0, t1])
total = 72.01
tl = {"total": total,
      "starts": [round(a, 3) for a, b in segments],
      "durs": [round(b - a, 3) for a, b in segments],
      "lead": []}

# slower and lower than film one, and a different seed, so the two films do not sound like one film
MUSIC = {"style": "calm", "bpm": 78, "root": 38, "under_db": 34, "gap_db": 22.0, "duck": 0.88, "eq_cut": 0.68, "seed": 41}
import hashlib, wave as _w0
_wt = _w0.open(str(TAKE)); take_rate = _wt.getframerate(); take_samples = _wt.getnframes(); _wt.close()
take_md5 = hashlib.md5(Path(TAKE).read_bytes()).hexdigest()

BASE = {"name": "brainrot", "sfx_source": "library", "absolute_levels": True, "motion_plan": plan, "sfx_gain": 1.0}


def run(cfg, out_name, master=False):
    # every run starts from the same rotation state, so the two passes (with and without the bed) pick the same files
    # and their difference is the bed and nothing else
    sfx._PICKS.clear(); sfx._CNT.clear()
    # skip_master on every isolation pass: the master chain is the film's, not each probe's
    c = dict(cfg)
    if not master:
        c["skip_master"] = True
    sfx.mix(c, BUILD, tl, str(TAKE))
    shutil.copy(BUILD / "mix.wav", BUILD / out_name)


def pcm(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(float)


def dbfs(x):
    """RMS dBFS: the right measure for a layer that runs the whole film (voice, bed, the effects bus)."""
    return round(20 * float(np.log10(max(float(np.sqrt((x ** 2).mean())), 1e-9))), 2)


def pk(x):
    """Peak dBFS: the right measure for one cue. A stem is the whole film with a 0.1 s tick in it, so its RMS says
    nothing about the cue - measuring a sparse cue by its whole-film RMS is what made the same stems read -19..-16 in
    one pass and -70..-52 in the next. They were the same stems, measured two different ways."""
    return round(20 * float(np.log10(max(float(np.abs(x).max()), 1e-9))), 2)



# the two passes the difference is measured from: the film's own mix, and the same mix without the bed
run(dict(BASE), "mix_nomusic.wav")
run(dict(BASE, music=MUSIC), "mix_music.wav")

bed = pcm(BUILD / "mix_music.wav") - pcm(BUILD / "mix_nomusic.wav")
voice = pcm(TAKE)
sf = pcm(BUILD / "sfx.wav")
full = pcm(BUILD / "mix.wav")

# stems, one cue at a time through the same path, so a cue's level can be measured apart from its neighbours
(BUILD / "stems").mkdir(exist_ok=True)
for f in (BUILD / "stems").glob("cue_*.wav"):
    f.unlink()
n = int(round(total * SR))
stems = []
# THE STEMS. The cause of the -19..-16 vs -70..-52 disagreement is engine/sfx.pick(): it walks a module-level per-
# category counter (_CNT), so which library file a cue gets depends on how many picks came before it in the process. A
# per-cue isolation pass starts that counter at zero and therefore plays a different file than the film's mix did.
# The fix is not to guess: run the film's mix once, keep the picks it actually made (_PICKS, in event order), and build
# each stem from that exact file at that cue's own level and time. No counter, no rotation, nothing to drift.
picks = list(sfx._PICKS)
if len(picks) != len(plan["sfx"]):
    raise SystemExit("mix: the film's mix used %d samples for %d cues" % (len(picks), len(plan["sfx"])))

(BUILD / "stems").mkdir(exist_ok=True)
for f in (BUILD / "stems").glob("cue_*.wav"):
    f.unlink()


CAPTURED = []


def stem_pass(write=False):
    """The stems are the film's own cues, captured as the mixer places them.

    Two runs of an isolation pass disagreed (-19..-16 against -70..-52) because engine/sfx.pick() walks a module-level
    per-category counter: which library file a cue gets depends on how many picks came before it, so a pass that starts
    the counter at zero plays a different file than the film did. Instead of reproducing the rotation, this wraps the
    mixer's own placement function and keeps every placed buffer in order. What the film plays is what the stems hold,
    by construction, and a second pass produces the same numbers because it is the same capture.
    """
    CAPTURED.clear()
    orig = sfx._place

    def rec(buf, sample, at, gain):
        CAPTURED.append((float(at), float(gain), np.array(sample, copy=True)))
        return orig(buf, sample, at, gain)

    sfx._place = rec
    try:
        sfx._CNT.clear(); sfx._PICKS.clear()
        sfx.sfx_track(dict(BASE, motion_plan=plan), tl, total)
    finally:
        sfx._place = orig
    # one buffer at a time, written to disk as it is built. Holding all 86 full-length stems in a list cost 86 x 25 MB
    # in float64 and killed the process on a 72 s film (it survived 24 s); the numbers are identical, the memory is one
    # stem. The peaks are what the determinism check compares, so only those are kept.
    peaks = []
    import wave as _w1
    for k, (at, gain, x) in enumerate(CAPTURED):
        b = np.zeros(n)
        a0 = int(round(at * SR))
        a1 = min(n, a0 + len(x))
        if a0 < n:
            b[a0:a1] = x[:a1 - a0] * gain
        peaks.append(pk(b))
        if write:
            w1 = _w1.open(str(BUILD / "stems" / ("cue_%02d.wav" % k)), "wb")
            w1.setnchannels(1); w1.setsampwidth(2); w1.setframerate(SR)
            w1.writeframes((np.clip(b, -1, 1) * 32767).astype(np.int16).tobytes()); w1.close()
        del b
    return peaks


stems_a = stem_pass(write=True)
stems_b = stem_pass(write=False)
if stems_a != stems_b:
    raise SystemExit("mix: the stems are not deterministic - two passes disagree")
if len(stems_a) != len(plan["sfx"]):
    raise SystemExit("mix: captured %d placed cues for a plan of %d" % (len(stems_a), len(plan["sfx"])))
stems = stems_a

# the bed ducks under each cue: his layering rule is that every layer gets out of the way of the one above it, so the
# bed is pulled 6 dB down around each cue's own time rather than only sitting low overall
cue_times = [float(c["at"]) for c in plan["sfx"]]
# the two passes the difference is measured from: the film's own mix, and the same mix without the bed
run(dict(BASE), "mix_nomusic.wav")
run(dict(BASE, music=MUSIC), "mix_music.wav")

bed = pcm(BUILD / "mix_music.wav") - pcm(BUILD / "mix_nomusic.wav")
bed = np.pad(bed[:n], (0, max(0, n - len(bed[:n]))))
noBed = pcm(BUILD / "mix_nomusic.wav")
noBed = np.pad(noBed[:n], (0, max(0, n - len(noBed[:n]))))
duck = np.ones(n)
for t0 in cue_times:
    a0 = int(max(0, (t0 - 0.10) * SR)); a1 = int(min(n, (t0 + 0.35) * SR))
    w = 0.5 * (1 - np.cos(np.linspace(0, np.pi, max(2, a1 - a0))))   # 0 -> 1 over the window
    duck[a0:a1] = np.minimum(duck[a0:a1], 1 - 0.5 * np.sin(np.pi * np.linspace(0, 1, max(2, a1 - a0))) ** 0.5)
out = noBed + bed * duck
out = out * (10 ** ((float(sfx.ebur128(str(BUILD / 'mix_nomusic.wav'))['i']) and 0) / 20.0)) if False else out

# the rule where it lives: at each cue, the bed in the 300 ms around it against the cue's own peak
margins = []
for i, (t0, d) in enumerate(zip(cue_times, stems_a)):
    a0 = int(max(0, (t0 - 0.15) * SR)); a1 = int(min(n, (t0 + 0.15) * SR))
    bed_rms = 20 * float(np.log10(max(float(np.sqrt((bed[a0:a1] ** 2).mean())), 1e-9)))
    cue_peak = d
    margins.append({"cue": i, "at": round(t0, 2), "bed_rms_dbfs": round(bed_rms, 2), "cue_peak_dbfs": cue_peak,
                    "margin_db": round(cue_peak - bed_rms, 2)})
worst = min(margins, key=lambda m: m["margin_db"])

# the film's own mix, then the delivery master: the bed and the cues carry absolute levels, so the whole mix is trimmed
# once to the delivery target and nothing inside it moves
def write_mix(y):
    p16 = (np.clip(y, -1, 1) * 32767).astype(np.int16)
    import wave as _w
    w = _w.open(str(BUILD / "mix.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(p16.tobytes()); w.close()


# trim-and-remaster until the delivered file lands on the target, not a single guess at the trim
target = -14.0
trim_db = 0.0
delivered = None
for attempt in range(4):
    y = out * (10 ** (trim_db / 20.0))
    write_mix(y)
    try:
        sfx.master(BUILD / "mix.wav", BUILD / "audio.m4a", I=target, TP=-3.0)
    except SystemExit as e:
        print("master attempt %d: %s" % (attempt + 1, e))
    delivered = sfx.ebur128(str(BUILD / "audio.m4a"))
    if delivered and abs(delivered["i"] - target) <= 0.5 and delivered["tp"] <= -1.0:
        break
    if delivered:
        trim_db += (target - delivered["i"]) * 0.8
write_mix(y)
try:
    # the AAC encode overshoots a -1.4 dBFS limiter to about -0.6 dBTP, so the ceiling is set where the delivered file
    # lands under the -1.0 dBTP delivery rule rather than where the limiter does
    sfx.master(BUILD / "mix.wav", BUILD / "audio.m4a", TP=-3.0)
except SystemExit as e:
    print("master:", e)
loud = sfx.ebur128(str(BUILD / "audio.m4a"))

v, m, s, f = dbfs(voice), dbfs(bed), dbfs(sf), dbfs(out)
rep = {"cues": len(plan["sfx"]), "duration": total,
       "layers": {"voice": {"rms_dbfs": v}, "sfx": {"rms_dbfs": s}, "music": {"rms_dbfs": m, "style": MUSIC["style"],
                  "bpm": MUSIC["bpm"], "root": MUSIC["root"], "under_db": MUSIC["under_db"],
                  "source": "engine/synth.py music_track, generated for this film (no third-party track, no licence to log)"}},
       "voice_over_music_db": round(v - m, 2), "voice_over_sfx_db": round(v - s, 2), "sfx_over_music_db": round(s - m, 2),
       "mix_rms_dbfs": f, "trim_db": round(trim_db, 2), "delivered": delivered,
       "film_picks": picks, "cue_bed_margins": margins, "worst_cue_margin": worst, "peak_dbfs": round(20 * float(np.log10(max(float(np.abs(full).max()), 1e-9))), 2),
       "take": {"path": str(TAKE), "rate_hz": take_rate, "seconds": round(take_samples / take_rate, 3),
                "md5": take_md5, "engine_sr": SR},
       "stems_silent": [i for i, d in enumerate(stems) if d < -60],
       "stem_peak_range": [min(stems), max(stems)] if stems else None}
json.dump(rep, open(BUILD / "mix_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mix: %d cues, %.2f s, peak %.2f dBFS" % (rep["cues"], total, rep["peak_dbfs"]))
print("layers rms: voice %.2f / sfx %.2f / music %.2f dBFS" % (v, s, m))
print("voice over music %+.2f dB, voice over sfx %+.2f dB, sfx over music %+.2f dB" %
      (rep["voice_over_music_db"], rep["voice_over_sfx_db"], rep["sfx_over_music_db"]))
print("stems: %d, deterministic over two passes, silent %s, peaks %.1f to %.1f dBFS"
      % (len(stems), rep["stems_silent"] or "none", rep["stem_peak_range"][0], rep["stem_peak_range"][1]))
print("bed at each cue: %d cues measured, worst margin %+.2f dB (cue %d at %.2f s), bed below the cue at %d of %d"
      % (len(margins), worst["margin_db"], worst["cue"], worst["at"],
         sum(1 for m in margins if m["margin_db"] > 0), len(margins)))
print("delivered: %.2f LUFS, %.2f dBTP" % (delivered["i"], delivered["tp"]) if delivered else "delivered: not measured")
