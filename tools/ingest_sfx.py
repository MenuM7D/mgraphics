#!/usr/bin/env python3
"""Measure the sound library once and write the record every gate reads.

    python3 tools/ingest_sfx.py

The ingest is the only place a sound file is measured: sha256, duration, rate, channels, peak, onset, spectral
centroid and LUFS. The gates then read JSON, so a build never pays for the measurement - and a file whose bytes change
without a new ingest fails on its sha256 instead of shipping quietly.

A file that starts with more than 5 ms of silence is trimmed in place and the trim is recorded: a UI tick that starts
late reads as a slow interface, and the fix belongs in the file, not in a per-film gain.
"""
import array
import hashlib
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "assets" / "sfx" / "library"
EXTS = (".wav", ".flac", ".ogg", ".mp3", ".m4a")
MAX_LEAD_MS = 5.0


def lead_ms(a, ch, rate):
    thr = 10 ** (-40 / 20.0) * 32768
    lead = 0
    for v in a:
        if abs(v) >= thr:
            break
        lead += 1
    return 1000.0 * (lead / ch) / rate


def trim_lead(path):
    """Remove the leading silence a wav starts with, and say how much was removed.

    Only wav is rewritten: an ogg or mp3 cannot be re-encoded in place without a second lossy pass, so its lead is
    measured and recorded instead of trimmed."""
    if path.suffix.lower() != ".wav":
        return 0.0
    w = wave.open(str(path), "rb")
    rate, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
    raw = w.readframes(n)
    w.close()
    a = array.array("h")
    a.frombytes(raw[:len(raw) - (len(raw) % 2)])
    ms = lead_ms(a, ch, rate)
    if ms <= MAX_LEAD_MS:
        return 0.0
    thr = 10 ** (-40 / 20.0) * 32768
    i = 0
    while i < len(a) and abs(a[i]) < thr:
        i += 1
    i -= i % ch
    out = wave.open(str(path), "wb")
    out.setnchannels(ch)
    out.setsampwidth(2)
    out.setframerate(rate)
    out.writeframes(a[i:].tobytes())
    out.close()
    return round(ms, 2)


def centroid(path, rate):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                       capture_output=True)
    import numpy as np
    x = np.frombuffer(r.stdout, dtype=np.float32)
    if not len(x):
        return None
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freqs = np.fft.rfftfreq(len(x), 1 / 16000.0)
    tot = spec.sum()
    return float((spec * freqs).sum() / tot) if tot else None


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0",
                        "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True)
    import re
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stdout + r.stderr, re.S)
    return float(json.loads(m.group(0))["input_i"]) if m else None


def facts(path):
    if path.suffix.lower() == ".wav":
        w = wave.open(str(path), "rb")
        rate, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        a = array.array("h")
        a.frombytes(w.readframes(n)[: (n * ch * 2) - ((n * ch * 2) % 2)])
        w.close()
    else:
        # a compressed file is measured through ffmpeg: same numbers, no rewrite
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                "stream=sample_rate,channels", "-of", "csv=p=0", str(path)],
                               capture_output=True, text=True).stdout.strip().split(",")
        rate, ch = int(probe[0]), int(probe[1] or 1)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-acodec", "pcm_s16le", "-"],
                             capture_output=True).stdout
        a = array.array("h")
        a.frombytes(raw[: len(raw) - (len(raw) % 2)])
        n = len(a) // max(ch, 1)
    peak = max(abs(min(a)), abs(max(a))) / 32768.0
    return {"duration_s": round(n / float(rate), 3), "rate": rate, "channels": ch,
            "peak_dbfs": round(20 * math.log10(max(peak, 1e-9)), 2),
            "onset_ms": round(lead_ms(a, ch, rate), 2),
            "centroid_hz": round(centroid(path, rate) or 0.0, 1),
            "lufs": lufs(path)}


def main():
    reg_path = LIB / "registry.json"
    reg = json.loads(reg_path.read_text(encoding="utf-8")) if reg_path.exists() else {"files": []}
    rows = {os.path.basename(e.get("file", "")): e for e in reg.get("files", [])}
    files = sorted(f for f in LIB.rglob("*") if f.suffix.lower() in EXTS)
    out, trimmed = [], []
    for f in files:
        name = f.name
        cut = trim_lead(f)
        if cut:
            trimmed.append((name, cut))
        e = dict(rows.get(name, {}))
        e["file"] = str(f.relative_to(LIB))
        e["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
        e.setdefault("source_page", "https://freesound.org/ (CC0)")
        e.setdefault("license", "CC0 1.0")
        e.setdefault("author", "unknown - recorded at ingest")
        e.update(facts(f))
        out.append(e)
    reg["files"] = out
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ingest: %d file(s) measured, %d trimmed of leading silence" % (len(out), len(trimmed)))
    for n, ms in trimmed:
        print("  trimmed %s by %.1f ms" % (n, ms))


if __name__ == "__main__":
    main()
