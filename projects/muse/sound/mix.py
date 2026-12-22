#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The film's mix: voice + the bed + the plan's cues, mastered to the channel's -14 LUFS / -1.5 dBTP."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
ROOT = Path("/tmp/mgr"); sys.path.insert(0, str(ROOT))
from engine import sfx
from engine.synth import SR

P = Path("/tmp/mgr/projects/muse"); BUILD = P / "build"
plan = json.load(open(BUILD / "motions.json", encoding="utf-8"))
words = json.load(open(P / "alignment.json", encoding="utf-8"))["lines"][0]["words"]
GAP = 0.25; segments = []
for w in words:
    t0, t1 = float(w["s"]), float(w["e"])
    if segments and t0 - segments[-1][1] <= GAP: segments[-1][1] = max(segments[-1][1], t1)
    else: segments.append([t0, t1])
total = 97.28
tl = {"total": total, "starts": [round(a,3) for a,b in segments], "durs": [round(b-a,3) for a,b in segments], "lead": []}
MUSIC = {"style":"calm","bpm":72,"root":36,"under_db":34,"gap_db":22.0,"duck":0.88,"eq_cut":0.68,"seed":57}
cfg = {"name":"muse","sfx_source":"library","absolute_levels":True,"motion_plan":plan,"sfx_gain":1.0,"music":MUSIC}
sfx._PICKS.clear(); sfx._CNT.clear()
sfx.mix(cfg, BUILD, tl, str(P / "take.wav"))
print("mix.wav written")

def lufs(path):
    r = subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",str(path),"-af","ebur128=peak=true","-f","null","-"],
                       capture_output=True, text=True)
    tail = r.stderr.split("Summary:")[-1]
    I = [l for l in tail.splitlines() if "I:" in l][0].split("I:")[1].split("LUFS")[0].strip()
    TP = [l for l in tail.splitlines() if "Peak:" in l][0].split("Peak:")[1].split("dBFS")[0].strip()
    return float(I), float(TP)

i0, p0 = lufs(BUILD / "mix.wav")
print("pre-master: %.2f LUFS, %.2f dBTP" % (i0, p0))
gain = -14.0 - i0
best = None
for k in range(4):
    dst = BUILD / ("master%d.wav" % k)
    subprocess.run(["ffmpeg","-y","-v","error","-i",str(BUILD/"mix.wav"),
                    "-af","volume=%.2fdB,alimiter=limit=0.80:level=false" % gain,
                    "-c:a","pcm_s16le",str(dst)], check=True)
    i1, p1 = lufs(dst)
    print("pass %d: gain %+.2f -> %.2f LUFS, %.2f dBTP" % (k, gain, i1, p1))
    if best is None or abs(i1 + 14) < abs(best[0] + 14): best = (i1, p1, dst)
    if -14.9 <= i1 <= -13.4 and p1 <= -1.1: break
    gain += (-14.0 - i1)
i1, p1, src = best
subprocess.run(["ffmpeg","-y","-v","error","-i",str(src),"-c:a","aac","-b:a","160k",str(BUILD/"audio.m4a")], check=True)
json.dump({"pre_lufs": i0, "pre_tp": p0, "lufs": i1, "tp": p1, "music": MUSIC, "cues": len(plan["sfx"])},
          open(BUILD/"mix_report.json","w"), indent=1)
print("audio.m4a: %.2f LUFS %.2f dBTP" % (i1, p1))
