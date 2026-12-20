import json
import sys

from faster_whisper import WhisperModel

path = sys.argv[1]
out = sys.argv[2]
model_size = sys.argv[3] if len(sys.argv) > 3 else "medium"
model = WhisperModel(model_size, device="cpu", compute_type="int8")
segments, info = model.transcribe(path, word_timestamps=True, vad_filter=False, language="ar", beam_size=5)
words = []
for seg in segments:
    for w in (seg.words or []):
        words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
json.dump({"model": model_size, "duration": round(info.duration, 3), "words": words}, open(out, "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("%s: %d words in %.2fs" % (model_size, len(words), info.duration))
print(" ".join(w["w"] for w in words))
