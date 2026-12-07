"""Card/gesture sync anchors: where in the audio is a given script word spoken?
align_tokens(script_text, asr_words) -> for every script token the ASR word (start,end) it was spoken as (Needleman-Wunsch on normalised Arabic-letter similarity;
Latin tool names that ASR spells in Arabic still land on the right ASR word because the neighbouring Arabic words anchor the alignment).
find_anchor(script_text, asr_words, name) -> narration-local start (s) of the word where `name` (Latin) is spoken, or None."""
import re
from difflib import SequenceMatcher
_DIA = re.compile('[\u064b-\u0652\u0670\u0640]')
def norm(w):
    w = _DIA.sub('', w).lower(); w = re.sub(r'[^\w]', '', w)
    return w
def _core(w):
    w = norm(w); return w[1:] if len(w) > 3 and w[0] == 'و' else w
def tokens(text): return [t for t in re.split(r'\s+', text.strip()) if norm(t)]
def _sim(a, b):
    a, b = _core(a), _core(b)
    la = bool(re.search('[a-z]', a)); lb = bool(re.search('[a-z]', b))
    if la or lb: return 0.25 if la != lb else SequenceMatcher(None, a, b).ratio()
    return SequenceMatcher(None, a, b).ratio()
def align_tokens(text, words):
    A = tokens(text); B = words; n, m = len(A), len(B); G = -0.45
    S = [[0.0] * (m + 1) for _ in range(n + 1)]; P = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): S[i][0] = i * G; P[i][0] = 1
    for j in range(1, m + 1): S[0][j] = j * G; P[0][j] = 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            d = S[i - 1][j - 1] + _sim(A[i - 1], B[j - 1]['word']) - 0.3; u = S[i - 1][j] + G; l = S[i][j - 1] + G
            S[i][j] = max(d, u, l); P[i][j] = 0 if S[i][j] == d else (1 if S[i][j] == u else 2)
    i, j, out = n, m, {}
    while i > 0 and j > 0:
        if P[i][j] == 0: out[i - 1] = B[j - 1]; i -= 1; j -= 1
        elif P[i][j] == 1: i -= 1
        else: j -= 1
    return A, out
def find_anchor(text, words, name):
    A, mp = align_tokens(text, words)
    toks = [re.sub(r'[^a-z0-9]', '', t.lower()) for t in re.split(r'[ ._\-]+', name)]; toks = [t for t in toks if t]
    if not toks: return None
    for idx, t in enumerate(A):
        if toks[0] in re.sub(r'[^a-z0-9]', '', t.lower()):
            if idx in mp: return mp[idx]['start']
            for k in range(idx - 1, -1, -1):          # ASR dropped the word (e.g. short names like Veo): sit right after the previous heard word
                if k in mp: return mp[k]['end']
            for k in range(idx + 1, len(A)):
                if k in mp: return max(0.0, mp[k]['start'] - 0.3)
    return None
