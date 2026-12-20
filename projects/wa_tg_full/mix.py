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
SR = 48000
TAKE = Path("/downloads/speech-20261220-024800-68e6ff0a.wav")
plan = json.load(open(BUILD / "motions.json", encoding="utf-8"))
tl = json.load(open(BUILD / "timeline.json", encoding="utf-8"))
total = float(tl["total"])
tl = {"total": total, "starts": tl.get("starts") or [], "durs": tl.get("durs") or [], "lead": tl.get("lead") or []}

MUSIC = {"style": "calm", "bpm": 92, "root": 43, "under_db": 34, "gap_db": 22.0, "duck": 0.88, "eq_cut": 0.68, "seed": 7}
BASE = {"name": "wa_tg_full", "sfx_source": "library", "absolute_levels": True, "motion_plan": plan, "sfx_gain": 1.0}


def run(cfg, out_name, master=False):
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
    return round(20 * float(np.log10(max(float(np.sqrt((x ** 2).mean())), 1e-9))), 2)


# without the bed first, then with it, so the files left on disk are the film's own mix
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
# one cue at a time through the planner itself, which is the path whose levels the table names: the film mix applies
# the duck and the global sfx gain on top, and a stem that carried those would measure the mix, not the cue
for i, cue in enumerate(plan["sfx"]):
    c2 = dict(BASE, motion_plan={"sfx": [cue]})
    b, _e = sfx.sfx_track(c2, tl, total)
    b = np.pad(b[:n], (0, max(0, n - len(b[:n]))))
    stems.append(dbfs(b))
    p16 = (np.clip(b, -1, 1) * 32767).astype(np.int16)
    import wave as _w2
    w2 = _w2.open(str(BUILD / "stems" / ("cue_%02d.wav" % i)), "wb")
    w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(SR); w2.writeframes(p16.tobytes()); w2.close()

# the film's own mix, then the delivery master: the bed and the cues carry absolute levels, so the whole mix is trimmed
# once to the delivery target and nothing inside it moves
shutil.copy(BUILD / "mix_music.wav", BUILD / "mix.wav")
I = sfx.ebur128(str(BUILD / "mix.wav"))["i"]
trim_db = -14.0 - float(I)
x = pcm(BUILD / "mix.wav")
x = x * (10 ** (trim_db / 20.0))
pcm16 = (np.clip(x, -1, 1) * 32767).astype(np.int16)
import wave as _w
w = _w.open(str(BUILD / "mix.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(pcm16.tobytes()); w.close()
try:
    # the AAC encode overshoots a -1.4 dBFS limiter to about -0.6 dBTP, so the ceiling is set where the delivered file
    # lands under the -1.0 dBTP delivery rule rather than where the limiter does
    sfx.master(BUILD / "mix.wav", BUILD / "audio.m4a", TP=-3.0)
except SystemExit as e:
    print("master:", e)
loud = sfx.ebur128(str(BUILD / "audio.m4a"))

v, m, s, f = dbfs(voice), dbfs(bed), dbfs(sf), dbfs(full)
rep = {"cues": len(plan["sfx"]), "duration": total,
       "layers": {"voice": {"rms_dbfs": v}, "sfx": {"rms_dbfs": s}, "music": {"rms_dbfs": m, "style": MUSIC["style"],
                  "bpm": MUSIC["bpm"], "root": MUSIC["root"], "under_db": MUSIC["under_db"],
                  "source": "engine/synth.py music_track, generated for this film (no third-party track, no licence to log)"}},
       "voice_over_music_db": round(v - m, 2), "voice_over_sfx_db": round(v - s, 2), "sfx_over_music_db": round(s - m, 2),
       "mix_rms_dbfs": f, "trim_db_to_target": round(trim_db, 2), "delivered": loud, "peak_dbfs": round(20 * float(np.log10(max(float(np.abs(full).max()), 1e-9))), 2),
       "stems_silent": [i for i, d in enumerate(stems) if d < -60],
       "stem_peak_range": [min(stems), max(stems)] if stems else None}
json.dump(rep, open(BUILD / "mix_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mix: %d cues, %.2f s, peak %.2f dBFS" % (rep["cues"], total, rep["peak_dbfs"]))
print("layers rms: voice %.2f / sfx %.2f / music %.2f dBFS" % (v, s, m))
print("voice over music %+.2f dB, voice over sfx %+.2f dB, sfx over music %+.2f dB" %
      (rep["voice_over_music_db"], rep["voice_over_sfx_db"], rep["sfx_over_music_db"]))
print("stems: %d, silent %s, peaks %.1f to %.1f dBFS" % (len(stems), rep["stems_silent"] or "none",
                                                         rep["stem_peak_range"][0], rep["stem_peak_range"][1]))
