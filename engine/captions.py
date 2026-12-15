#!/usr/bin/env python3
"""Caption phrase timings for the style library: config caption entries -> CFG.caps (word-level, narration-local).

A project writes captions as scene["caption"] = [[sec, html], ...] (the plain-caption path the engine has always used).
A caption style (captions/styles/<id>) needs each WORD with its own arrival time, so this turns the same entries into
[{tin, tout, words:[{text, t0, term}]}] in narration-local seconds (the same clock as the engine's `at`).

Word times: the Whisper timings in build/words/a<N>.json when the recogniser produced exactly one token per caption
word; otherwise a syllable/character-weighted spread inside the phrase window. The spread is the fallback on purpose:
Arabic tokenisation differs between the caption text and the recogniser, and a mis-assigned word time is worse than an
even one. Mark the highlighted word in the caption html with <b>...</b> to give it the plate colour.

  from engine import captions
  caps = captions.build(cfg, pdir, build)      # list per scene, None for scenes without captions
"""
import json, re, wave
from pathlib import Path

MAX_WORDS = 6          # style.json max_words_per_phrase: a longer phrase is split inside its own window

# Where a caption line may break. Only punctuation: a break at a space chosen by length cuts a spoken sentence in half
# and drops what follows it, and a dropped tail is invisible to every metadata check (measured 2026-12-07 on the Ergo
# build: a question beat shipped as "...الذكاء الاصطناعي بيبني" with the rest gone and no ؟).
BREAK = ('؟', '!', '.', '…', ':', '،', ',', '؛', '?')
# A second break is allowed in front of a word that opens a clause - never in front of any other word.
CLAUSE_OPENERS = ('اللي', 'بدل', 'لكن', 'لأن', 'عشان', 'يعني', 'وده', 'وهو', 'إن')


def _is_break(ch):
    return ch in BREAK


def chunk_line(text, max_chars=46, max_lines=3):
    """Split a spoken line into caption chunks. Returns the chunks, in order; joined with a space they are the line.

    A chunk ends at punctuation, always: the first break is the first sentence end that fills a line. Only when a
    sentence would still run past max_lines does it take one more break, and only in front of a clause opener. A line
    with no punctuation and no opener is returned as one long chunk rather than cut at a space, because a cut at a
    space is the bug this function exists to prevent.
    """
    text = ' '.join(str(text).split())
    if not text:
        return []
    words = text.split(' ')
    limit = max(1, int(max_chars)) * max(1, int(max_lines))
    chunks, cur = [], ''
    for w in words:
        cand = (cur + ' ' + w).strip()
        if cur and (len(cand) > limit or len(cur) > limit / 2 and _is_break(cur[-1]) and len(cand) > max_chars):
            # a chunk closes here: at punctuation, or (only if the sentence is already past its line budget) in front of
            # a clause opener. Any other word joins the chunk it is in.
            if _is_break(cur[-1]) or w.strip('.,،؛:') in CLAUSE_OPENERS or w in CLAUSE_OPENERS:
                chunks.append(cur); cur = w; continue
        cur = cand
    if cur:
        chunks.append(cur)
    return chunks


def wav_len(p):
    try:
        w = wave.open(str(p)); n = w.getnframes() / w.getframerate(); w.close(); return n
    except Exception:
        return None


def words_of(html):
    """Caption html -> [(word, is_term)]. <b>...</b> marks the term; <br> and other tags are separators, not text."""
    s = html.replace('<br>', ' ').replace('<br/>', ' ').replace('&nbsp;', ' ').replace('&amp;', '&')
    out, buf, term, depth, i = [], '', False, 0, 0
    while i < len(s):
        if s[i] == '<':
            j = s.find('>', i)
            if j < 0: break
            tag = s[i:j + 1].lower().replace(' ', '')
            if tag.startswith('<b') and not tag.startswith('<br'): depth += 1
            elif tag.startswith('</b'): depth = max(0, depth - 1)
            if buf.strip(): out.append((buf.strip(), term)); buf = ''
            term = depth > 0
            i = j + 1; continue
        if s[i].isspace():
            if buf.strip(): out.append((buf.strip(), term)); buf = ''
        else:
            buf += s[i]
        i += 1
    if buf.strip(): out.append((buf.strip(), term))
    return out


def _spread(words, t0, t1):
    """Character-weighted arrival times across [t0, t1], leaving a short tail after the last word."""
    span = max(0.5, (t1 - t0) - 0.12)
    wts = [max(1.0, len(w) + 0.6 * len(re.findall(r'[اويتىاأإآ]', w))) for w, _ in words]
    tot = sum(wts)
    out, acc = [], 0.0
    for k, (w, term) in enumerate(words):
        out.append({'text': w, 't0': round(t0 + 0.06 + span * acc / tot, 3), 'term': bool(term)})
        acc += wts[k]
    return out


def _chunk(phrases, max_words):
    """Split a phrase longer than the style's max_words_per_phrase into chunks, each starting on its own first word."""
    out = []
    for p in phrases:
        ws = p['words']
        if len(ws) <= max_words:
            out.append(p); continue
        for j in range(0, len(ws), max_words):
            part = ws[j:j + max_words]
            tin = part[0]['t0'] if j else p['tin']
            nxt = ws[j + max_words]['t0'] if j + max_words < len(ws) else p['tout']
            out.append({'tin': round(min(tin, p['tout'] - 0.1), 3), 'tout': round(max(nxt, tin + 0.4), 3), 'words': part})
    return out


def build(cfg, pdir, build, max_words=MAX_WORDS):
    pdir, build = Path(pdir), Path(build)
    scenes, any_caps = cfg.get('scenes') or [], False
    caps = []
    for i, s in enumerate(scenes):
        entries = s.get('caption') or []
        if not entries:
            caps.append(None); continue
        any_caps = True
        alen = wav_len(build / 'audio' / f'a{i + 1}.wav')
        if alen is None:
            alen = max(t for t, _ in entries) + 2.0
        tins = [float(t) for t, _ in entries]
        touts = tins[1:] + [max(tins[-1] + 0.8, alen - 0.15)]
        whisper = None
        wf = build / 'words' / f'a{i + 1}.json'
        if wf.exists():
            try: whisper = json.loads(wf.read_text(encoding='utf-8')) or None
            except Exception: whisper = None
        phrases, used = [], 0
        total_words = sum(len(words_of(h)) for _, h in entries)
        # Recogniser tokenisation of Arabic rarely matches the caption text word for word, so map caption word k to the
        # recogniser token at the same fraction of the sentence instead of requiring an exact count: the arrival times
        # then follow his voice. A word's time is never earlier than its phrase start and never goes backwards.
        times = None
        if whisper and total_words:
            n = len(whisper)
            times = [max(0.0, float(whisper[min(n - 1, int(k * n / total_words))]['start'])) for k in range(total_words)]
            for k in range(1, len(times)): times[k] = max(times[k], times[k - 1])
        for k, (_, html) in enumerate(entries):
            ws = words_of(html)
            if not ws: continue
            tin, tout = tins[k], touts[k]
            if times:
                chunk = times[used:used + len(ws)]
                phrases.append({'tin': round(tin, 3), 'tout': round(tout, 3),
                                'words': [{'text': w, 't0': round(max(tin, min(float(c), tout - 0.08)), 3), 'term': bool(tm)}
                                          for (w, tm), c in zip(ws, chunk)]})
                used += len(ws); continue
            # split a long phrase into <=max_words chunks, each with its own sub-window weighted by characters
            n = len(ws)
            parts = [ws[j:j + max_words] for j in range(0, n, max_words)]
            weights = [sum(len(w) for w, _ in p) for p in parts]
            tot = sum(weights) or 1
            cur = tin
            for p, wt in zip(parts, weights):
                share = (tout - tin) * wt / tot
                phrases.append({'tin': round(cur, 3), 'tout': round(cur + share, 3), 'words': _spread(p, cur, cur + share)})
                cur += share
        caps.append(_chunk(phrases, max_words) or None)
    return caps if any_caps else None


# ── where a caption line may end ────────────────────────────────────────────────────────────────────────────────────
# The owner's rule (2026-12-13): «المفروض ميبقاش في كلام بيتكلم مش بيتشرح على الشاشة» and, for the caption itself, a
# line ends on a content word. A line that ends on a word pointing forward («مع», «من خلال», «زي») leaves the viewer
# waiting for the rest of a sentence that has already been spoken, and reads as a mistake.
DANGLING = ("من", "على", "في", "أو", "و", "اللي", "ولا", "خلال", "ما", "لو", "مع", "زي", "بين", "لحد",
            "كما", "قد", "عشان", "علشان", "لأن", "إن", "أن")
DANGLING_PAIRS = ("من خلال", "بدل ما")
# A name and the number after it are one word to the viewer: «Live 1» is not two tokens, and no line may cut through
# it, nor through a number and the noun it counts.
ATOMS = (("Live", "1"), ("Transcribe", "1"), ("AI", "Studio"), ("Gemini", "API"), ("8", "ساعات"),
         ("ألف", "مصطلح"), ("Google", "AI"))
_STRIP = re.compile("[\u060c.,\u061f!\u2026:\u061b\u0640\"'\u00ab\u00bb\u064B-\u0652\u0670]")


def bare(word):
    return _STRIP.sub("", str(word)).strip()


def dangling_ending(text):
    """The forward-pointing word a caption line ends on, or None."""
    w = [bare(x) for x in str(text).split() if bare(x)]
    if not w:
        return None
    if w[-1] in DANGLING:
        return w[-1]
    if len(w) >= 2 and ("%s %s" % (w[-2], w[-1])) in DANGLING_PAIRS:
        return " ".join(w[-2:])
    return None


def _may_end(words, p):
    """May a caption line end after words[p-1]?"""
    last = bare(words[p - 1]["w"] if isinstance(words[p - 1], dict) else words[p - 1])
    if last in DANGLING:
        return False
    prev = bare(words[p - 2]["w"] if isinstance(words[p - 2], dict) else words[p - 2])
    return not (p >= 2 and ("%s %s" % (prev, last)) in DANGLING_PAIRS)


LATIN_TOKEN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.,%:+\-]*$")


def _inside_atom(words, p):
    """Is position p inside a run that has to stay on one line?"""
    txt = [bare(w["w"] if isinstance(w, dict) else w).lower() for w in words]
    # a Latin name or a number is one unit whatever it is called: "GPT 6.3 Astra" and "Persistent Mode" are never
    # split across two caption lines, and a line never opens on the second half of one (the owner read it as a
    # scrambled caption, which it was)
    if 0 < p < len(words) and LATIN_TOKEN.match(bare(words[p - 1]["w"] if isinstance(words[p - 1], dict) else words[p - 1])) \
            and LATIN_TOKEN.match(bare(words[p]["w"] if isinstance(words[p], dict) else words[p])):
        return True
    for atom in ATOMS:
        n = len(atom)
        for start in range(max(0, p - n + 1), min(p + 1, len(words) - n + 1)):
            if all(txt[start + k].lstrip("\u0648") == atom[k].lower().lstrip("\u0648") for k in range(n)):
                if start < p < start + n:
                    return True
    return False


def split_line(words, max_words=MAX_WORDS):
    """Split one spoken line into caption lines: as few as the word limit allows, cut at the widest measured pauses.

    Two rules, in this order. A line may not end on a word that points forward and may not cut through a name or a
    number - that is hard. Among the splits that satisfy it, the one chosen cuts where the take is actually silent.
    `words` is a list of {"w", "s", "e"} (times in seconds) or plain strings; a string list falls back to even cuts
    inside the rules, because with no measured gap there is nothing to prefer.
    """
    n = len(words)
    if n <= 1:
        return [(0, n)] if n else []
    timed = isinstance(words[0], dict)
    gap = (lambda p: words[p]["s"] - words[p - 1]["e"]) if timed else (lambda p: 0.0)
    for k in range(max(1, -(-n // max_words)), n + 1):
        NEG = -1e9
        best = [[NEG] * (n + 1) for _ in range(k + 1)]
        back = [[0] * (n + 1) for _ in range(k + 1)]
        best[0][0] = 0.0
        for j in range(1, k + 1):
            for i in range(1, n + 1):
                for p in range(max(0, i - max_words), i):
                    if best[j - 1][p] <= NEG / 2 or (p > 0 and (not _may_end(words, p) or _inside_atom(words, p))):
                        continue
                    score = best[j - 1][p] + (gap(p) if p > 0 else 0.0)
                    if score > best[j][i]:
                        best[j][i], back[j][i] = score, p
        if best[k][n] > NEG / 2:
            cuts, i = [], n
            for j in range(k, 0, -1):
                p = back[j][i]
                cuts.append((p, i))
                i = p
            return list(reversed(cuts))
    return [(0, n)]


def caption_lines(line_words, max_words=MAX_WORDS):
    """Every caption line of a film, from its spoken lines: [{"first", "start", "w"}] in order."""
    out, first = [], 0
    for words in line_words:
        for a, b in split_line(words, max_words):
            seg = words[a:b]
            start = round(seg[0]["s"], 3) if isinstance(seg[0], dict) else None
            out.append({"first": first + a, "start": start,
                        "w": [(w["w"] if isinstance(w, dict) else w) for w in seg]})
        first += len(words)
    return out


def measure_pauses(wav, floor=0.035, pause_min=0.25):
    """The pauses in a take, and its duration - measured in the audio, used as evidence for a line boundary."""
    sr, nch, nfr = None, None, None
    with wave.open(str(wav), "rb") as w:
        sr, nch, nfr = w.getframerate(), w.getnchannels(), w.getnframes()
        raw = w.readframes(nfr)
    import array as _array
    pcm = _array.array("h")
    pcm.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if nch > 1:
        pcm = _array.array("h", pcm[0::nch])
    dur = len(pcm) / sr
    hop = int(sr * 0.01)
    rms = []
    for k in range(0, len(pcm) - hop, hop):
        s = 0
        for v in pcm[k:k + hop]:
            s += v * v
        rms.append((s / hop) ** 0.5)
    peak = max(rms) or 1
    voiced = [r / peak > floor for r in rms]
    first = next((k for k, v in enumerate(voiced) if v), 0)
    last = len(voiced) - 1 - next((k for k, v in enumerate(reversed(voiced)) if v), 0)
    pauses, run = [], None
    for k in range(first, last + 1):
        if not voiced[k]:
            run = k if run is None else run
        elif run is not None:
            if (k - run) * 0.01 >= 0.20:
                pauses.append((round(run * 0.01, 3), round(k * 0.01, 3)))
            run = None
    if run is not None and (last + 1 - run) * 0.01 >= 0.20:
        pauses.append((round(run * 0.01, 3), round((last + 1) * 0.01, 3)))
    return dur, pauses, [p for p in pauses if (p[1] - p[0]) >= pause_min]
