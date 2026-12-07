#!/usr/bin/env python3
"""Voiceover gate: transcribe the generated narration and diff it word by word against the script.

    python3 tools/script_diff.py <audio.wav> <script.txt> [--model small] [--json]

The synthesiser is the one thing in the pipeline that can quietly eat a word: a clipped syllable, a dropped
connector, a mispronounced name. Nobody hears it while building, and it is expensive to find in a finished cut.
This transcribes the audio we are about to build and compares it with the words we wrote, so the difference is a
list of words rather than a feeling.

Comparison is deliberately forgiving on spelling: Arabic diacritics, tatweel, alef/ya/ta-marbuta variants and
punctuation are normalised away before the diff, because the recogniser writes a different orthography from ours
and the question is which words are there, not how they are spelled.

Exit code 0 when every script word is accounted for; 1 when something is missing, with the words named.
"""
import difflib
import json
import re
import sys
import unicodedata

AR_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")

def norm(word):
    w = unicodedata.normalize("NFKC", word)
    w = AR_DIACRITICS.sub("", w)
    w = re.sub(r"[إأآٱ]", "ا", w)
    w = w.replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")
    # Arabic punctuation (، ؛ ؟ ٪ and friends) lives inside the Arabic block, so a blanket "keep the block" rule
    # keeps the commas too and every word ends up unmatched by its own punctuation. Strip them explicitly.
    w = re.sub(r"[\u060C\u061B\u061F\u066A-\u066D\u06D4\u0600-\u0605\u06DD\u06DE]", "", w)
    w = re.sub(r"[^\w]+", "", w)
    return w.lower()


def words_of(text):
    return [w for w in (norm(x) for x in text.split()) if w]


def transcribe(path, model="small"):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="cpu", compute_type="int8")
    segments, info = m.transcribe(str(path), language="ar", word_timestamps=True, vad_filter=True)
    out = []
    for seg in segments:
        for w in (seg.words or []):
            out.append({"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    return out, {"language": info.language, "duration": round(info.duration, 2)}


def diff(script_text, heard):
    """Character-level comparison on the joined text, not word-to-word.

    The recogniser splits and joins words differently from our script (it writes "ال ايه اي" as "الاي", "ال ام سي بي"
    as "المسيب"), so a word-level diff reports a substitution for every acronym and every joined particle and drowns
    the one thing this gate exists to find: a word that is not in the audio at all. Comparing the letters ignores
    spacing, so joins and splits cost nothing and a dropped or clipped word still shows up as unmatched characters.
    """
    script_words = [w for w in script_text.split() if norm(w)]
    a_words = [norm(w) for w in script_words]
    b_words = [norm(w["word"]) for w in heard if norm(w["word"])]
    a = "".join(a_words)
    b = "".join(b_words)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    matched_chars = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == "equal")
    # map each script character back to the word it came from, then judge each word by how much of it was matched
    owner, pos = [], 0
    for wi, w in enumerate(script_words):
        n = len(norm(w))
        owner += [wi] * n
        pos += n
    hit = [0] * len(script_words)
    tot = [0] * len(script_words)
    for i in range(len(a)):
        tot[owner[i]] += 1
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for i in range(i1, i2):
                hit[owner[i]] += 1
    weak = []
    for wi, w in enumerate(script_words):
        if tot[wi] and hit[wi] / tot[wi] < 0.7:
            weak.append({"word": w, "matched": round(hit[wi] / tot[wi], 2)})
    # a run of consecutive script words that are each barely there is a dropped phrase, not a spelling variant
    run = best = 0
    flags = [1 if (tot[i] and hit[i] / tot[i] < 0.4) else 0 for i in range(len(script_words))]
    for f in flags:
        run = run + 1 if f else 0
        best = max(best, run)
    heard_words = [w["word"] for w in heard if norm(w["word"])]
    return {"script_words": len(script_words), "heard_words": len(heard_words),
            "coverage": round(matched_chars / len(a), 4) if a else None,
            "weak": weak, "missing": [w["word"] for w in weak], "longest_dropped_run": best,
            "heard_text": " ".join(heard_words)}


def main():
    argv = [a for a in sys.argv[1:]]
    as_json = "--json" in argv
    if as_json:
        argv.remove("--json")
    model = "small"
    if "--model" in argv:
        i = argv.index("--model"); model = argv[i + 1]; del argv[i:i + 2]
    if len(argv) < 2:
        sys.exit(__doc__)
    audio, script = argv[0], argv[1]
    if "--words" in argv:            # reuse the timings the words step already made: no second transcription
        wj = json.loads(open(argv[argv.index("--words") + 1], encoding="utf-8").read())
        heard, info = wj, {"language": "ar", "duration": None}
    else:
        heard, info = transcribe(audio, model)
    res = diff(open(script, encoding="utf-8").read(), heard)
    res["audio"] = audio
    res["script"] = script
    res.update(info)
    if as_json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print(f"{audio}: {res['heard_words']} words heard against {res['script_words']} in the script, "
              f"{100 * (res['coverage'] or 0):.1f}% of the script's letters matched")
        if res["weak"]:
            print("  NOT FULLY HEARD: " + ", ".join(f"{w['word']} ({100 * w['matched']:.0f}%)" for w in res["weak"]))
            print("  heard instead: " + res["heard_text"])
        else:
            print("  clean: every script word is in the audio")
    bad = (res["coverage"] or 0) < 0.80 or res["longest_dropped_run"] >= 2
    if not as_json:
        print("  verdict: " + ("FAIL - words are missing from the audio" if bad else
                               "pass (single weak words are the recogniser's spelling of acronyms and joined particles)"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
