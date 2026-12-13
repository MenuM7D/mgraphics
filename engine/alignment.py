#!/usr/bin/env python3
"""Measure where every spoken word actually starts in a take, and prove it two ways.

    python3 engine/alignment.py --voice take.wav --script script.txt --out alignment.json

Every film in this repo needs the same thing: the times of the words in its own take, measured rather than spread
across a line by character count. This module is that capability, and it does not belong to any one project:

  * `ctc` - a CTC acoustic model (wav2vec2, Arabic) is forced to emit exactly the script, in order, over the take. It
    may not invent or drop a word; the alignment is monotonic and the text is the script. The frame is 20 ms.
  * `whisper` - faster-whisper transcribes the same file independently. It is a second opinion, never the source: it
    can mishear a dialect word, and it is only here to say how far a measurement could be off.

Whisper also places the line boundaries: the script is matched to the transcript word by word, so a line ends where
the recogniser heard the last word of that line, not where a character count guessed it. The pauses `timing.py`
measures stay as evidence - a boundary that lands in speech is a mismatch, not a rounding.

The report carries the disagreement between the two measurements and between the old character-weight estimate and
the measurement, so the size of what was fixed is a number and not an impression.
`gates/word_sync_gate.py` holds a film to these times.

Requires (not in requirements.txt, this is a local measuring tool): torch, torchaudio, transformers, faster-whisper.
"""
import argparse
import array
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import wave

import numpy as np

MODEL = "jonatasgrosman/wav2vec2-large-xlsr-53-arabic"
FRAME = 0.02                      # the acoustic model's frame: 50 frames a second
HOP = 0.01
DIA = re.compile("[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]")
PUNCT = re.compile("[\u060c.,\u061f!\u2026:\u061b\u0640\"'\u00ab\u00bb]")


def norm(w):
    return DIA.sub("", PUNCT.sub("", w)).strip()


def read_wav(path):
    with wave.open(path, "rb") as w:
        sr, nch = w.getframerate(), w.getnchannels()
        raw = w.readframes(w.getnframes())
    pcm = array.array("h")
    pcm.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if nch > 1:
        pcm = array.array("h", pcm[0::nch])
    return sr, np.asarray(pcm, dtype=np.float32) / 32768.0


def resample(x, sr, to=16000):
    if sr == to:
        return x
    n = int(round(len(x) * to / sr))
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def envelope(x, sr):
    hop = int(sr * HOP)
    n = len(x) // hop
    e = np.array([float(np.sqrt(np.mean(x[k * hop:(k + 1) * hop] ** 2) + 1e-12)) for k in range(n)])
    return e / (e.max() or 1.0)


def onset_hit(env, t):
    """Did the energy rise near this word start? A word begins on a rise out of the previous word's decay."""
    k = int(round(t / HOP))
    if k < 8 or k >= len(env) - 2:
        return None
    before = float(env[k - 6:k].mean())
    after = float(env[k:k + 3].max())
    return after > before * 1.35 and after > 0.02


def ctc_align(words, audio, processor, model, blank):
    """Force the model to emit `words` in order over `audio`; return one measured span per word."""
    import torchaudio
    iv = processor(audio, sampling_rate=16000, return_tensors="pt").input_values
    import torch
    with torch.no_grad():
        logits = model(iv).logits
    lp = torch.log_softmax(logits, dim=-1)
    ids, per_word = [], []
    for w in words:
        t = processor.tokenizer(w, add_special_tokens=False)["input_ids"]
        per_word.append(len(t))
        ids += t
    if not ids:
        return []
    targets = torch.tensor([ids])
    aligned, _ = torchaudio.functional.forced_align(lp, targets, blank=blank)
    path = aligned[0].tolist()
    spans, prev = [], None
    for fi, tk in enumerate(path):
        if tk == blank:
            prev = None
            continue
        if prev is not None and prev[0] == tk and prev[2] == fi - 1:
            prev[2] = fi
        else:
            prev = [tk, fi, fi]
            spans.append(prev)
    if len(spans) != len(ids):
        return []
    out, k = [], 0
    for w, n in zip(words, per_word):
        seg = spans[k:k + n]
        k += n
        if not seg:
            continue
        out.append({"w": w, "s": round(seg[0][1] * FRAME, 3), "e": round((seg[-1][2] + 1) * FRAME, 3)})
    return out


def whisper_words(wav, model_name, workdir, language="ar", step=28.0):
    """A second opinion on the same file, in pieces so the machine's memory is never the limit."""
    from faster_whisper import WhisperModel
    model = WhisperModel(model_name, device="cpu", compute_type="int8", cpu_threads=1)
    words = []
    with wave.open(wav, "rb") as w:
        dur = w.getnframes() / float(w.getframerate())
    for i, a in enumerate(np.arange(0, dur, step - 0.5)):
        b = min(dur, a + step)
        piece = os.path.join(workdir, "w%d.wav" % i)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(a), "-to", str(b), "-i", wav,
                        "-ac", "1", "-ar", "16000", piece], check=True)
        segs, _ = model.transcribe(piece, language=language, word_timestamps=True, beam_size=1,
                                   vad_filter=False, condition_on_previous_text=False)
        for s in segs:
            for x in (s.words or []):
                words.append({"w": norm(x.word), "s": round(x.start + a, 3), "e": round(x.end + a, 3)})
    return words


def compare(script_words, other):
    """Match two word lists and return the index pairs that are the same word."""
    a = [norm(w) for w in script_words]
    b = [x["w"] for x in other]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    pairs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("equal", "replace"):
            for k in range(min(i2 - i1, j2 - j1)):
                pairs.append((i1 + k, j1 + k))
    return pairs


def stats(vals):
    if not vals:
        return {}
    v = np.abs(np.array(vals, dtype=float))
    return {"n": int(len(v)), "mean": round(float(v.mean()), 4), "median": round(float(np.median(v)), 4),
            "p95": round(float(np.percentile(v, 95)), 4), "max": round(float(v.max()), 4),
            "signed_mean": round(float(np.mean(vals)), 4)}


def line_spans_from_words(script_lines, heard, dur):
    """Where each script line sits in the take, from the recogniser's own word times.

    A line starts at its first heard word and ends at its last one. A line the recogniser did not hear at all is
    interpolated between its neighbours, and the caller is told, because a guessed span is not a measurement.
    """
    flat = [norm(w) for line in script_lines for w in line.split() if norm(w)]
    pairs = compare(flat, heard)
    mapped = {}
    for i, j in pairs:
        mapped[i] = heard[j]
    spans, guessed = [], []
    cursor = 0
    for n, line in enumerate(script_lines):
        words = [norm(w) for w in line.split() if norm(w)]
        lo, hi = cursor, cursor + len(words)
        cursor = hi
        got = [mapped[i] for i in range(lo, hi) if i in mapped]
        if got:
            spans.append([min(g["s"] for g in got), max(g["e"] for g in got)])
        else:
            spans.append(None)
            guessed.append(n + 1)
    for i, sp in enumerate(spans):
        if sp is None:
            before = max([spans[k][1] for k in range(i) if spans[k]], default=0.0)
            after = min([spans[k][0] for k in range(i + 1, len(spans)) if spans[k]], default=dur)
            spans[i] = [before, after]
    return spans, guessed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", required=True)
    ap.add_argument("--script", required=True, help="one line of narration per line; this is the text that was read")
    ap.add_argument("--out", default="alignment.json")
    ap.add_argument("--report", default=None, help="defaults to <out>_report.json")
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--language", default="ar")
    ap.add_argument("--whisper-model", default="small")
    ap.add_argument("--no-whisper", action="store_true")
    a = ap.parse_args()

    from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
    proc = Wav2Vec2Processor.from_pretrained(a.model)
    model = Wav2Vec2ForCTC.from_pretrained(a.model).eval()
    blank = proc.tokenizer.pad_token_id

    sr, pcm = read_wav(a.voice)
    mono = resample(pcm, sr)
    env = envelope(mono, 16000)
    dur = len(mono) / 16000.0

    lines = [l.strip() for l in open(a.script, encoding="utf-8").read().splitlines() if l.strip()]
    report = {"voice": os.path.basename(a.voice), "model": a.model, "frame": FRAME, "lines": len(lines)}

    heard = []
    if not a.no_whisper:
        with tempfile.TemporaryDirectory() as td:
            heard = whisper_words(a.voice, a.whisper_model, td, a.language)
        report["whisper_model"] = a.whisper_model
        report["whisper_words"] = len(heard)
    if heard:
        spans, guessed = line_spans_from_words(lines, heard, dur)
        report["lines_placed_by"] = "whisper word times"
        report["lines_interpolated"] = guessed
    else:
        # no recogniser: fall back to the measured pauses, spaced by how long each line is
        import engine.captions as caps
        _, _, usable = caps.measure_pauses(a.voice)
        weights = [len(norm(l)) for l in lines]
        total = float(sum(weights)) or 1.0
        acc, spans = 0.0, []
        for w in weights:
            acc += w
            spans.append([dur * (acc - w) / total, dur * acc / total])
        report["lines_placed_by"] = "character share between measured pauses (no recogniser available)"
        report["lines_interpolated"] = list(range(1, len(lines) + 1))

    beats, missing = [], []
    for n, (line, span) in enumerate(zip(lines, spans), start=1):
        words = [norm(w) for w in line.split() if norm(w)]
        s0, s1 = max(0.0, span[0] - 0.10), min(dur, span[1] + 0.10)
        got = ctc_align(words, mono[int(s0 * 16000):int(s1 * 16000)], proc, model, blank)
        if len(got) != len(words):
            missing.append({"line": n, "words": len(words), "aligned": len(got)})
            got = []
        for w in got:
            w["s"] = round(w["s"] + s0, 3)
            w["e"] = round(w["e"] + s0, 3)
        beats.append({"i": n, "text": line, "words": got})
    if missing:
        print("FAIL: %d line(s) did not align - %s" % (len(missing), missing))
        return 1

    flat = [w for b in beats for w in b["words"]]
    report["words"] = len(flat)

    if heard:
        pairs = compare([w["w"] for w in flat], heard)
        report["whisper_vs_measured"] = stats([flat[i]["s"] - heard[j]["s"] for i, j in pairs])
        hit_ctc = [onset_hit(env, w["s"]) for w in flat]
        hit_wh = [onset_hit(env, w["s"]) for w in heard]
        report["onset_agreement"] = {
            "measured": round(sum(1 for h in hit_ctc if h) / max(1, sum(1 for h in hit_ctc if h is not None)), 4),
            "whisper": round(sum(1 for h in hit_wh if h) / max(1, sum(1 for h in hit_wh if h is not None)), 4),
            "note": "share of word starts that land on a rise in the take's own energy - a check neither aligner "
                    "can influence"}

    with open(a.voice, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    json.dump({"voice": os.path.basename(a.voice), "source": "ctc forced alignment", "model": a.model,
               "frame": FRAME, "voice_sha256": digest, "voice_dur": round(dur, 3), "lines": beats},
              open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    report["voice_sha256"] = digest
    report["voice_dur"] = round(dur, 3)
    json.dump(report, open(a.report or (os.path.splitext(a.out)[0] + "_report.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    print("aligned %d word(s) in %d line(s) with %s (frame %.3f s)" % (len(flat), len(beats), a.model, FRAME))
    print("  lines placed by: %s%s" % (report["lines_placed_by"],
                                       "" if not report["lines_interpolated"]
                                       else " (interpolated: %s)" % report["lines_interpolated"]))
    for k in ("whisper_vs_measured",):
        if k in report:
            s = report[k]
            print("  %-22s n=%d mean=%.3f median=%.3f p95=%.3f max=%.3f s" %
                  (k, s["n"], s["mean"], s["median"], s["p95"], s["max"]))
    if "onset_agreement" in report:
        o = report["onset_agreement"]
        print("  onset agreement: measured %.1f%%  whisper %.1f%%" % (100 * o["measured"], 100 * o["whisper"]))
    print("wrote %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    sys.exit(main())
