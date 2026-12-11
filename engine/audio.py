"""Audio step: per-scene audio -> timeline.json (durations, starts, lead, env, ons) + audio.m4a.

Timeline contract (same fields the old hand-built cfg had):
  fps, durs[], starts[], lead[], total, env[frame] (loudness 0..1.2), ons[] (speech onsets, s)
Scene duration = lead + audio length + tail. Narration-local time a = scene time - lead.
"""
import json, os, subprocess, wave
import numpy as np
from pathlib import Path
from scipy.ndimage import gaussian_filter1d
from .common import log

ROOT = Path(__file__).resolve().parent.parent

SR = 16000

def to_wav(src, dst):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ar", str(SR), "-ac", "1", str(dst)], check=True)

def read_wav(p):
    w = wave.open(str(p))
    x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float)
    return x, w.getframerate()

def build(cfg, pdir, build):
    cfg['_pdir'] = str(pdir)          # the cue planner reads the beats' compositions from here
    fps = cfg.get("fps", 20)
    sc = cfg["scenes"]
    wavs, durs, lead = [], [], []
    (build / "audio").mkdir(exist_ok=True)
    for i, s in enumerate(sc):
        w = build / "audio" / f"a{i+1}.wav"
        to_wav(pdir / s["audio"], w)
        x, sr = read_wav(w)
        L = s.get("lead", cfg.get("lead", 0.3)); T = s.get("tail", cfg.get("tail", 0.5))
        wavs.append(w); lead.append(L)
        dur = round(L + len(x) / sr + T, 2)
        # A beat that declares a chain is as long as the chain, not as long as its narration: the fall, the slowest
        # reaction and the settle. Lengthen only - the narration is the floor.
        comp = pdir / s.get("comp", "")
        if s.get("comp") and comp.exists():
            from engine.chain import plan as chain_plan
            cp = chain_plan(comp.read_text(encoding="utf-8"))
            from engine.interact import plan as interact_plan
            ip = interact_plan(comp.read_text(encoding="utf-8"))
            if ip and ip["duration"] > (cp["duration"] if cp else 0) and ip["duration"] > dur:
                log(f"interact: beat {i + 1} is {ip['duration']} s ({ip['fall']} s fall + "
                    f"{ip['consequence']} s consequence + settle), not {dur} s of narration")
                dur = ip["duration"]
            if cp and cp["duration"] > dur:
                log(f"chain: beat {i + 1} is {cp['duration']} s ({cp['fall']} s fall + {cp['slowest_reaction']} s "
                    f"reaction + settle), not {dur} s of narration")
                dur = cp["duration"]
        durs.append(dur)
    starts = [round(sum(durs[:i]), 2) for i in range(len(durs))]
    total = round(sum(durs), 2)
    N = int(total * fps)
    env = np.zeros(N + 1)
    for i, w in enumerate(wavs):
        x, sr = read_wav(w)
        h = int(sr / fps)
        n = len(x) // h
        e = np.sqrt((x[: n * h].reshape(n, h) ** 2).mean(1))
        e = e / (np.percentile(e, 95) + 1e-9)
        e = np.clip(e, 0, 1.2)
        f0 = int(round((starts[i] + lead[i]) * fps))
        m = min(n, N + 1 - f0)
        if m > 0: env[f0:f0 + m] = e[:m]
    env = np.clip(gaussian_filter1d(env, 0.6), 0, 1.2)
    # onsets: start of a voiced run after at least 0.25 s of low energy
    ons, low, voiced = [], 99, False
    for f in range(N):
        if env[f] > 0.25:
            if not voiced and low >= int(0.25 * fps): ons.append(round(f / fps, 2))
            voiced, low = True, 0
        else:
            voiced = False; low += 1
    tl = {"fps": fps, "durs": durs, "starts": starts, "lead": lead, "total": total,
          "env": [round(float(v), 2) for v in env[:N]], "ons": ons}
    (build / "timeline.json").write_text(json.dumps(tl))
    # mix narration into one m4a: each scene audio delayed to start+lead
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for w in wavs: cmd += ["-i", str(w)]
    fl = ";".join(f"[{i}]adelay={int((starts[i] + lead[i]) * 1000)}:all=1[a{i}]" for i in range(len(wavs)))
    fl += ";" + "".join(f"[a{i}]" for i in range(len(wavs))) + f"amix=inputs={len(wavs)}:normalize=0:duration=longest[o]"
    if cfg.get("music") or cfg.get("sfx"):
        cmd += ["-filter_complex", fl, "-map", "[o]", "-t", str(total), "-ar", "44100", "-ac", "1", str(build / "narration.wav")]
        subprocess.run(cmd, check=True)
        from . import cues as cues_mod
        try:
            cues_mod.main(os.path.relpath(pdir, ROOT))
        except Exception as e:                       # the cue map must never break the mix; the gate reports it
            print("cues: could not build the cue map (%s) - the sound gate will fail the build" % e)
        from . import sfx; sfx.mix(cfg, build, tl, build / "narration.wav")
    else:
        cmd += ["-filter_complex", fl, "-map", "[o]", "-t", str(total), "-c:a", "aac", "-b:a", "128k", str(build / "audio.m4a")]
        subprocess.run(cmd, check=True)
    log("timeline:", len(durs), "scenes, total", total, "s,", len(ons), "onsets")
    return tl
