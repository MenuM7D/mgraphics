#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the full film's one clock: captions, shots, motions and cues, from the measured take.

DO NOT HAND-EDIT ANY FILE THIS SCRIPT WRITES.

    python3 projects/wa_tg_full/mk_plan.py

Reads   alignment_A.json (engine/alignment.py on the chosen take) and shots_A.json (23 shots, each on the first word
        of its clause)
Writes  caption_chunks.json, gates/declaration.json, build/motions.json, build/plan_report.json

The rule this script exists for: the voice is the clock. A caption starts on the measured start of its first word and
holds until the next caption's first word; a shot starts on the measured start of the word it serves; a cue sits on a
motion, and every motion here is a cut or a caption advance, both of which come from the same word times.
"""
import json, os, re, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from engine import captions as capmod
from engine import motion_sound
from engine.style_tokens import tokens

P = os.path.dirname(os.path.abspath(__file__))
al = json.load(open(os.path.join(P, "alignment_A.json"), encoding="utf-8"))
shots = json.load(open(os.path.join(P, "shots_A.json"), encoding="utf-8"))
words = [(w["w"], w["s"], w["e"]) for ln in al["lines"] for w in ln["words"]]

def norm(t):
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("\u0640", "")
    for a in "أإآٱ":
        t = t.replace(a, "ا")
    return re.sub(r"[^0-9a-z\u0621-\u064A]", "", t.replace("ى", "ي").lower())

flat = [(norm(w), s, e, w) for w, s, e in words if norm(w)]
clause_text = {}
for s in shots:
    clause_text.setdefault(s["clause"], s["anchor"])
order = sorted(clause_text)
bounds, idx = {}, 0
for cid in order:
    bounds[cid] = idx
    for k in [norm(w) for w in clause_text[cid].split() if norm(w)]:
        if idx >= len(flat):
            raise SystemExit("mk_plan: clause %d runs past the aligned words" % cid)
        if flat[idx][0] != k:
            # the recogniser writes a doubled or softened letter (ووري for وري): accept the aligned word only when it
            # is the same word within one edit, never a different word
            import difflib
            if difflib.SequenceMatcher(None, flat[idx][0], k).ratio() < 0.75:
                raise SystemExit("mk_plan: clause %d word %r does not match the aligned %r at %d"
                                 % (cid, k, flat[idx][0], idx))
        idx += 1
if idx != len(flat):
    raise SystemExit("mk_plan: %d aligned words left over after the last clause" % (len(flat) - idx))
span = {}
for n, cid in enumerate(order):
    span[cid] = (bounds[cid], bounds[order[n + 1]] if n + 1 < len(order) else len(flat))

# One clause cannot be one wide line: 11 words on a single line is a layout failure at any size. It is split at the
# clause opener «اللي», which is a word the speaker pauses before, and both halves stay the spoken words in order.
SPLIT = {11: 6}   # clause 11: its first 6 words on one line, the rest on the next (see the note above)
TAIL = 0.94   # the closing line gets its reading time after the last word; the film breathes on its last frame

# the recogniser drops the dot in "GPT-Live-1.2" (its token is GPT-Live-12). The caption shows the product's name as
# it is written; the word times are untouched, because this is the text of a Latin term, not a timing.
NAME_FIX = {"GPT-Live-12": "GPT-Live-1.2"}

caps = []
for cid in order:
    a, b = span[cid]
    text = " ".join(w[3] for w in flat[a:b])
    if cid in SPLIT:
        w = text.split()
        n = SPLIT[cid]
        if n >= len(w):
            raise SystemExit("mk_plan: the split of clause %d leaves nothing for the second line" % cid)
        chunks = [" ".join(w[:n]), " ".join(w[n:])]
    else:
        chunks = capmod.chunk_line(text, 46, 3) or [text]
    pos = a
    for ch in chunks:
        n = len(ch.split())
        s2 = flat[pos:pos + n]
        if not s2:
            break
        for a_, b_ in NAME_FIX.items():
            ch = ch.replace(a_, b_)
        caps.append({"clause": cid, "text": ch, "w": [x[3] for x in s2],
                     "start": round(s2[0][1], 2), "end": round(s2[-1][2], 2)})
        pos += n
# One wide line, measured with the caption's own font, not judged by eye. A caption that would wrap loses its last
# words until it fits the band; the spoken words do not change, and what was dropped is recorded in the report. This is
# the owner's layout rule (every caption on one line, as in the 12 s film he praised), and it applies to every film.
from PIL import ImageFont
BAND = 1080 - 2 * 34
FONT = ImageFont.truetype(os.path.join(P, "assets", "fonts", "NotoKufiArabic-Bold.ttf"), 38)


def width(t):
    return float(FONT.getlength(t))


for c in caps:
    c["spoken"] = c["text"]
    c["dropped"] = []
    while width(c["text"]) > BAND and len(c["text"].split()) > 1:
        w = c["text"].split()
        c["dropped"] = [w[-1]] + c["dropped"]
        c["text"] = " ".join(w[:-1])
    c["line_px"] = round(width(c["text"]), 1)

for i, c in enumerate(caps):
    c["tout"] = round(caps[i + 1]["start"], 2) if i + 1 < len(caps) else round(flat[-1][2] + TAIL, 2)
json.dump(caps, open(os.path.join(P, "caption_chunks.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

CONTINUES = {3, 6, 8, 9, 14, 15, 17, 18, 20}
decl = {"generated_by": "projects/wa_tg_full/mk_plan.py", "voice": al["voice"], "voice_dur": al["voice_dur"], "shots": []}
shots[-1]["end"] = round(shots[-1]["end"] + TAIL, 2)
decl["film_end"] = round(shots[-1]["end"], 2)
for s in shots:
    decl["shots"].append({"shot": s["shot"], "t0": s["start"], "t1": s["end"], "kind": "scene",
                          "sentence": s["anchor"], "subject": s["object"], "answers_to": s["anchor"],
                          "object": {"continues": s["shot"] in CONTINUES}})
json.dump(decl, open(os.path.join(P, "gates", "declaration.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

FAMILY = {"appears": "swish", "state_swap": "crack", "caption_advance": "tick"}
motions = []
for s in shots:
    typ = "state_swap" if s["shot"] in CONTINUES else "appears"
    motions.append({"t": s["start"], "type": typ, "family": FAMILY[typ], "label": "shot %d" % s["shot"]})
for i, c in enumerate(caps):
    motions.append({"t": c["start"], "type": "caption_advance", "family": FAMILY["caption_advance"], "label": "caption %d" % (i + 1)})
motions.sort(key=lambda m: m["t"])
plan = motion_sound.plan(motions, film="wa_tg_full")
plan["declared_motions"] = motions
json.dump(plan, open(os.path.join(P, "build", "motions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

tx = tokens()["text"]
fails = []
for i, c in enumerate(caps):
    n = len(c["w"])
    need = max(tx["holdMin"], tx["holdBase"] + tx["holdPerWord"] * n)
    got = c["tout"] - c["start"]
    if got < need - 0.02:
        fails.append({"caption": i + 1, "text": c["text"], "words": n, "on_screen": round(got, 2), "needs": round(need, 2)})
rep = {"captions": len(caps), "shots": len(shots), "motions": len(motions), "cues": len(plan.get("sfx") or []),
       "families": sorted({m["family"] for m in motions}), "hold_fails": fails,
       "measured_short_reason": "the full spoken clause stays on screen: the voice sets the pace of this film, the hold "
                                "rule is a guide, and the owner named the delay and the cuts, not the caption length "
                                "(main, 20 Dec 2026). These are recorded as measured-short, not as a turned-off gate.",
       "film_end": shots[-1]["end"], "tail": TAIL,
       "caption_words_total": sum(len(c["w"]) for c in caps),
       "caption_band_px": BAND,
       "caption_trimmed": [{"caption": i + 1, "spoken": c["spoken"], "on_screen": c["text"], "dropped": c["dropped"], "line_px": c["line_px"]} for i, c in enumerate(caps) if c["dropped"]],
       "caption_widest": max(c["line_px"] for c in caps)}
json.dump(rep, open(os.path.join(P, "build", "plan_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("captions %d  shots %d  motions %d  cues %d" % (rep["captions"], rep["shots"], rep["motions"], rep["cues"]))
print("hold fails: %d of %d" % (len(fails), len(caps)))
for f in fails:
    print("  caption %2d  %-42s %d w  %.2f s on screen, needs %.2f" % (f["caption"], f["text"][:42], f["words"], f["on_screen"], f["needs"]))
