#!/usr/bin/env python3
"""Word timings for one audio file: python3 tools/words.py <audio.wav> [lang]
Prints JSON [{"word","start","end"}, ...] in seconds from the start of that file. Used by tools/words_all.py to
place word-synced captions and word-anchored SFX, and by tools/script_diff.py as the voiceover gate's input.
"""
import json, sys
from faster_whisper import WhisperModel

if len(sys.argv) < 2:
    sys.exit(__doc__)
audio = sys.argv[1]
lang = sys.argv[2] if len(sys.argv) > 2 else "ar"
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, _ = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=True)
out = []
for seg in segments:
    for w in (seg.words or []):
        t = w.word.strip()
        if t:
            out.append({"word": t, "start": round(float(w.start), 2), "end": round(float(w.end), 2)})
print(json.dumps(out, ensure_ascii=False))
