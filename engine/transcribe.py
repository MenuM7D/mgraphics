"""Whisper word timings for any voice file -> the JSON shape engine/timing.py reads.

    python3 engine/transcribe.py ref/audio.m4a ref/asr.json

Uses faster-whisper (small, int8 on CPU) with word timestamps, so every word
carries its own start and end. Run this on the delivered voiceover before
touching any scene timing.
"""
import json
import sys

MODEL = "small"


def transcribe(path, out):
    from faster_whisper import WhisperModel
    model = WhisperModel(MODEL, device="cpu", compute_type="int8")
    segments, info = model.transcribe(path, word_timestamps=True, vad_filter=True,
                                      language="ar", beam_size=5)
    data = []
    for seg in segments:
        words = [{"w": " " + w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)}
                 for w in (seg.words or [])]
        data.append({"start": round(seg.start, 3), "end": round(seg.end, 3),
                     "text": seg.text.strip(), "words": words})
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(s["words"]) for s in data)
    print("wrote %s: %d segments, %d words, audio %.2fs" % (out, len(data), n, info.duration))


if __name__ == "__main__":
    transcribe(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "ref/asr.json")
