# The full film: plan

Status: plan, measured. Nothing is built. Main asked for this on 20 Dec 2026 after the owner watched the object test
and named one defect: a delay between the speech and the picture. The style he called "beautiful"; the defect is the
cut timing; he asked for the whole film in this style, not another test.

## 1. The clock: one table, generated from the voice

The test film had two timelines: shots placed by the build, cues placed by hand. It cut at 2.58 / 7.05 / 10.15 s
while the sentences began at 0.00 / 2.34 / 4.33 / 5.63, so every cut landed late inside the line it was meant to
open. That is the delay the owner saw, and it cannot be fixed by tuning numbers on two tables.

The full film has one table. The take goes through `engine/alignment.py` (CTC over the script, whisper as the second
opinion, 20 ms frame). The build derives the cut list, the caption in/out and the cue list from those word times.
Picture and sound read the same numbers, so a cut cannot lag the word, because it is the word.

Smooth at the cut: the outgoing shot is still moving on the frame the incoming one arrives, and the incoming shot is
already in motion on its first frame. No static side, no pop. `gates/cut_overlap_gate.py` (proposed, not written)
reads the two frames either side of every cut and fails a static side.

## 2. The take

Two takes were generated from the same text (Achird, Egyptian, no post-processing). Measured on take A
(`speech-20261220-024800-68e6ff0a.wav`, 46.68 s):

* 115 words aligned in 5 lines, frame 0.020 s, model `jonatasgrosman/wav2vec2-large-xlsr-53-arabic`;
* whisper against the measured times: mean 0.139 s, median 0.060 s, p95 0.542 s, max 1.060 s;
* onset agreement (share of word starts landing on a rise in the take's own energy): measured 45.2 %, whisper 32.2 %.

Pronunciation, three recognizers plus targeted 1 s crops: every Latin term and every number is said correctly in take
A. In take B one recognizer wrote "GPT-4o" where the other two wrote "Live", and a forced-English crop on the same
window gave "GPT Live 1.2", so B is not wrong either; the difference is the recognizer, not the voice. Take A is the
more even read (25 gaps / 10.92 s against 23 / 11.36 s, longest 0.76 s against 1.18 s) and it is the take the table
below is measured from.

## 3. Script, sentence by sentence: the object, and the word the cut lands on

| shot | start | dur | anchor word | the object it is drawn from | new or existing |
|---|---|---|---|---|---|
| 1 | 0.24 | 2.44 | شات جي بي تي بقى بيتكلم مصري بشري | the waveform that turns Egyptian | existing |
| 2 | 3.46 | 1.66 | وبيقدر يشوف اللي إنت واقف قصاده | the room photo held in a phone frame | existing |
| 3 | 5.24 | 1.40 | بكاميرا موبايلك | same frame, the viewfinder corners tighten | existing |
| 4 | 6.64 | 1.68 | في نفس اللحظة | waveform and viewfinder side by side, one second | existing |
| 5 | 8.80 | 2.04 | الموديل اسمه GPT-Live-1.2 | the identity strip, the name set in it | existing |
| 6 | 10.92 | 1.38 | ونزل يوم 18 ديسمبر | same strip, the date stamped on it | existing |
| 7 | 12.84 | 1.68 | ومعمارية full-duplex معناها إنه | three channels: listen, speak, see, open together | new |
| 8 | 14.52 | 2.62 | بيسمع | same three channels, the take-and-give shown as one loop | new |
| 9 | 17.62 | 1.48 | من غير ما يستنى دوره | the turn-taking gap closed, nothing to wait for | new |
| 10 | 19.30 | 2.28 | جاب 15 صوت جديد منهم صوت مصري | a row of 15 voice chips, the Egyptian one marked | new |
| 11 | 22.34 | 2.44 | والعدد الكلي بقى 41 صوت في 11 لغة | 41 chips in 11 groups, the translated-English line struck through | new |
| 12 | 25.36 | 2.62 | وده اللي بيخلي التجربة مختلفة عن أي إنجليزي مترجم | native Egyptian against translated English, side by side | new |
| 13 | 28.56 | 1.06 | لو إنت على Free أو Go | the tier table, Free and Go lit, Quip named | new |
| 14 | 29.62 | 2.06 | اللي وصلك | same table, the name lands on the Free row | new |
| 15 | 31.70 | 1.32 | وبيشتغل أخف | the same table, 'lighter' shown as one shorter bar | new |
| 16 | 33.86 | 1.72 | والـPlus والـPro والـBusiness | same table, the paid rows lit | new |
| 17 | 35.58 | 1.04 | عليهم النسخة | the full version, camera and screen-share marks | new |
| 18 | 36.62 | 2.04 | بالكاميرا | the two marks held, the table settles | new |
| 19 | 38.62 | 1.28 | افتح Voice mode | the menu, Voice mode opening | new |
| 20 | 39.96 | 1.18 | دوّر على الصوت المصري في القائمة | same menu, the Egyptian voice highlighted | new |
| 21 | 41.52 | 1.56 | وري الكاميرا أي حاجة قصادك | the viewfinder over the room photo again | existing asset |
| 22 | 43.52 | 1.36 | وبعدها ابعتلي النتيجة في كومنت | the comment box, the line typed into it | new |
| 23 | 45.32 | 1.06 | عشان نعمل حلقة تانية عليها | the comment becomes the next film's first frame | new |

Every row is one shot and its anchor word is the word the cut lands on. A row whose object repeats the row above is
the same object moved, not a second object: the shot changes, the subject does not.

## 4. What the measurement changed

The plan estimated 33 s and 17 shots from the previous take's act timings. The real read is 46.68 s, so:

* length: 46.7 s, not 33 s;
* shots: 23, not 17. Four clauses run past the style's 3.0 s ceiling and are split at a word boundary inside them:
  clause 3 (3.08 s) at «في نفس اللحظة» 6.64 s; clause 6 (4.30 s) at «بيسمع» 14.52 s; clause 11 (3.12 s) at
  «اللي وصلك» 29.62 s; clause 13 (4.80 s) at «عليهم النسخة» 35.58 s and «بالكاميرا» 36.62 s;
* average shot 1.71 s, shortest 1.04 s, longest 2.62 s, closest two cuts 1.04 s apart, at most two cuts in any 2 s
  window: every pacing rule in `docs/STYLE.md` 10.3 holds;
* the opening rules hold on the measured take: first word at 0.24 s (inside 1.0 s), first cut at 3.46 s (the 3.5 s
  target).

Silence inside the film: 17 clause gaps between 0.02 and 0.84 s, 6.78 s in total. The longest are 0.84 s before the
tier table (33.02 to 33.86), 0.78 s before the room shot (2.68 to 3.46) and 0.76 s before the counter (21.58 to
22.34). Because the cut lands on the next word, the outgoing shot carries the pause; a still frame there would be
the same defect in another place.

## 5. Length, objects, real against drawn

* 23 shots, 11 distinct objects. Four exist in the repo (waveform, room in a phone frame, the simultaneity pair,
  the identity strip). Seven are new (three channels, the voice chips, the counter, the tier table, the voice menu,
  the comment box, the closing frame). The extra shots are states of the same object, not new subjects.
* Real images: one, the room photograph in shots 2, 3, 4 and 21 (CC BY 2.0, Shixart1985, Wikimedia Commons; recorded
  in `projects/wa_tg_senses/SOURCES.md` with its manifest row). Everything else is drawn in the cream world.

## 6. New work against what is already in the repo

Reusable as it stands: the four existing objects and their drawing code; the caption band and the lock that nothing
sits under the words; the safe-area band; the frame gates (19 pass with counts on the test film); fill with beat
kinds and the edge clause; the shared declaration reader; `engine/alignment.py`; `engine/motion_sound.py` and the cue
families; `tools/encode_film.py` at 60 fps with the hole check.

New: the seven new objects; the cut/caption/cue table generated from `alignment.json` (section 1, the actual fix);
the cut-overlap rule and its gate; the mix built from the plan; the project directory and its `projects/status.json`
entry.

## 7. Where this film starts (the sound debt)

`docs/SOUND.md` records that a hand-placed mix is an unverified mix: variety, sync, motion-cue, cue-family,
cue-offset and palette have never run on a real film because no film has been built from a motion-sound plan. This
film is built from one, so those six gates are part of its done, not an optional pass.

## 8. State

The take is chosen and measured; `alignment.json` exists for take A in `projects/wa_tg_full/`. Nothing is drawn,
nothing is rendered. The length moved from the planned 33 s to 46.7 s, which is the owner's call, not main's or mine.
