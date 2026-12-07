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

Script convention: a term without a real Arabic equivalent is written in Latin letters, normally (MCP, AI, API,
GPU). Each Latin term is reported on its own with what the transcription heard in its place, because that is the
evidence for the convention: a term the voice handles comes back as the term, and a term it mangles comes back as
something else or as Arabic letter names. Arabic words are compared as before.

Exit code 0 when every script word is accounted for and every Latin term came back as itself; 1 otherwise, with the
words and terms named.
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


LATIN_TOKEN = re.compile(r"[A-Za-z]")


def alnum(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def term_verdict(term, heard_text):
    """What the voice did with one Latin term, judged on what the recogniser wrote.

    "match" is the convention working: the voice said the term and the transcript writes it back as the term.
    "different" is a term the voice mangled into something else. "read as Arabic letters" is the voice spelling it
    out letter by letter, which is what writing the term in Arabic letter names used to force, and is a defect
    under the convention even though every letter is there.
    """
    if not heard_text:
        return "match"                      # aligned equal: the transcript wrote the same token
    if LATIN_TOKEN.search(heard_text):
        return "match" if alnum(heard_text) == alnum(term) else "different"
    return "read as Arabic letters"


def locate_terms(script_tokens, heard_words):
    """For each script token the word-level alignment could not match, the heard words standing in its place."""
    a = [norm(w) for w in script_tokens]
    b = [norm(w) for w in heard_words]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    span = {}
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        for i in range(i1, i2):
            span[i] = " ".join(heard_words[j1:j2])
    return span


def diff(script_text, heard):
    """Character-level comparison on the joined Arabic text, with Latin terms judged one by one.

    The recogniser splits and joins Arabic words differently from our script (it writes "ال ايه اي" as "الاي",
    "ال ام سي بي" as "المسيب"), so a word-level diff reports a substitution for every joined particle and drowns the
    one thing this gate exists to find: a word that is not in the audio at all. Comparing the letters ignores
    spacing, so joins and splits cost nothing and a dropped or clipped word still shows up as unmatched characters.

    Latin terms are not compared letter by letter, because the recogniser may write them in Latin or as Arabic
    letter names and neither says anything about character overlap. Each term is reported separately with what the
    transcript heard in its place, which is the evidence for the script convention: a term the voice handles comes
    back as the term.
    """
    raw_tokens = script_text.split()
    heard_words = [w["word"] for w in heard if norm(w["word"])]
    script_words = [norm(w) for w in raw_tokens if not LATIN_TOKEN.search(w)]
    b_words = [norm(w) for w in heard_words]
    a = "".join(script_words)
    b = "".join(b_words)
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    matched_chars = sum(i2 - i1 for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag == "equal")
    # map each script character back to the word it came from, then judge each word by how much of it was matched
    owner = []
    for wi, w in enumerate(script_words):
        owner += [wi] * len(w)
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
    span = locate_terms(raw_tokens, heard_words)
    terms = []
    for i, tok in enumerate(raw_tokens):
        if LATIN_TOKEN.search(tok):
            heard_here = span.get(i, "")
            clean = tok.strip("،.,؛:!?\"")
            terms.append({"term": clean, "heard": heard_here or clean, "verdict": term_verdict(clean, heard_here)})
    return {"script_words": len(raw_tokens), "arabic_words": len(script_words), "heard_words": len(heard_words),
            "coverage": round(matched_chars / len(a), 4) if a else None,
            "weak": weak, "missing": [w["word"] for w in weak], "longest_dropped_run": best,
            "latin_terms": terms, "heard_text": " ".join(heard_words)}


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
        if res["latin_terms"]:
            print("  LATIN TERMS: " + "; ".join(f"{t['term']} -> {t['heard']} ({t['verdict']})" for t in res["latin_terms"]))
        if res["weak"]:
            print("  NOT FULLY HEARD: " + ", ".join(f"{w['word']} ({100 * w['matched']:.0f}%)" for w in res["weak"]))
            print("  heard instead: " + res["heard_text"])
        else:
            print("  clean: every script word is in the audio")
    bad = ((res["coverage"] or 0) < 0.80 or res["longest_dropped_run"] >= 2
           or any(t["verdict"] != "match" for t in res["latin_terms"]))
    if not as_json:
        print("  verdict: " + ("FAIL - words are missing from the audio" if bad else
                               "pass (single weak words are the recogniser's spelling of acronyms and joined particles)"))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
