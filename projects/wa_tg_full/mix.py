#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The film's mix, through the engine's own mixer, placed from the plan and never by hand.

    python3 mix.py

The cue plan is build/motions.json, which engine/motion_sound.py made from the film's declared motions. The engine's
sfx.sfx_track reads it as an exclusive `motion_plan` and resolves each cue's palette sample itself - which is the step a
hand mixer cannot do, and the reason the first version of this file wrote a mix that held only the voice while
reporting "42 cues placed".

Writes  build/mix.wav            voice + every cue, at the plan's times and levels
        build/stems/cue_NN.wav   one stem per cue, rendered through the same path, so a cue's level can be measured
                                 apart from its neighbours (gates/cue_offset_gate.py)
        build/mix_report.json    what was placed, and the measured level of each layer
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from engine import sfx  # noqa: E402

HERE = Path(__file__).resolve().parent
SR = 48000
TAKE = Path("/downloads/speech-20261220-024800-68e6ff0a.wav")
plan = json.load(open(HERE / "build" / "motions.json", encoding="utf-8"))
tl = json.load(open(HERE / "build" / "timeline.json", encoding="utf-8"))
total = float(tl["total"])
CFG = {"name": "wa_tg_full", "sfx_source": "library"}


def dbfs(x):
    return round(20 * float(np.log10(max(float(np.abs(x).max()), 1e-9))), 2)


raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(TAKE), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
voice = np.frombuffer(raw, dtype=np.float32).astype(float)
n = int(round(total * SR))
voice = np.pad(voice[:n], (0, max(0, n - len(voice[:n]))))

cfg = dict(CFG); cfg["motion_plan"] = plan
sfxbuf, ev = sfx.sfx_track(cfg, tl, total)
sfxbuf = np.pad(sfxbuf[:n], (0, max(0, n - len(sfxbuf[:n]))))
if len(ev) != len(plan["sfx"]):
    raise SystemExit("mix: the engine placed %d cues, the plan holds %d - refusing to mix" % (len(ev), len(plan["sfx"])))
if dbfs(sfxbuf) < -60:
    raise SystemExit("mix: the effects bus is silent (%.2f dBFS) - refusing to write a mix that only holds the voice"
                     % dbfs(sfxbuf))

(HERE / "build" / "stems").mkdir(parents=True, exist_ok=True)
for f in (HERE / "build" / "stems").glob("cue_*.wav"):
    f.unlink()
stems = []
for i, cue in enumerate(plan["sfx"]):
    c2 = dict(CFG); c2["motion_plan"] = {"sfx": [cue]}
    b, e2 = sfx.sfx_track(c2, tl, total)
    b = np.pad(b[:n], (0, max(0, n - len(b[:n]))))
    stems.append(dbfs(b))
    pcm = np.clip(b, -1, 1).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", str(HERE / "build" / "stems" / ("cue_%02d.wav" % i))],
                   input=pcm.tobytes(), check=True)

mix = voice + sfxbuf
peak = float(np.abs(mix).max()) or 1.0
gain = (10 ** (-1.0 / 20.0)) / peak
mix = mix * gain
pcm = np.clip(mix, -1, 1).astype(np.float32)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-c:a", "pcm_s16le", str(HERE / "build" / "mix.wav")], input=pcm.tobytes(), check=True)

v_rms = float(np.sqrt((voice ** 2).mean()))
s_rms = float(np.sqrt((sfxbuf ** 2).mean()))
rep = {"cues": len(ev), "duration": total, "mix_gain_db": round(20 * np.log10(gain), 2),
       "layers": {"voice": {"peak_dbfs": dbfs(voice), "rms_dbfs": round(20 * np.log10(max(v_rms, 1e-9)), 2)},
                  "sfx": {"peak_dbfs": dbfs(sfxbuf), "rms_dbfs": round(20 * np.log10(max(s_rms, 1e-9)), 2)},
                  "music": {"present": False, "why": "this film has no music layer; the rule's quietest layer is absent, "
                            "not hidden"}},
       "voice_over_sfx_db": round(20 * np.log10(max(v_rms, 1e-9) / max(s_rms, 1e-9)), 2),
       "stems_silent": [i for i, d in enumerate(stems) if d < -60],
       "stem_peak_range": [min(stems), max(stems)]}
json.dump(rep, open(HERE / "build" / "mix_report.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("mix: %d cues through the engine, %.2f s, gain %+.2f dB, peak %.2f dBFS"
      % (len(ev), total, rep["mix_gain_db"], dbfs(mix)))
print("layers: voice rms %.2f dBFS / sfx rms %.2f dBFS / voice over sfx %+.2f dB / no music layer"
      % (rep["layers"]["voice"]["rms_dbfs"], rep["layers"]["sfx"]["rms_dbfs"], rep["voice_over_sfx_db"]))
print("stems: %d written, silent %s, peaks %.1f to %.1f dBFS" % (len(stems), rep["stems_silent"] or "none",
                                                                rep["stem_peak_range"][0], rep["stem_peak_range"][1]))
