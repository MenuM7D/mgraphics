# The full film: plan

Status: plan only. Nothing here is built. This is the plan main asked for on 20 Dec 2026 after the owner watched
the object test and named one defect: a delay between the speech and the picture. His verdict on the style was
"beautiful"; the defect is the cut timing, and he asked for the whole film in this style, not another test.

## 1. The clock: one table, generated from the voice

The test film had two timelines: picture shots placed by the build, and cues placed by hand. The picture cut at
2.58 / 7.05 / 10.15 s while the sentences began at 0.00 / 2.34 / 4.33 / 5.63 s, so every cut landed late in the
line it was supposed to open. That is the delay the owner saw, and it cannot be fixed by tuning numbers on two
tables.

The full film has one table. The take goes through `engine/alignment.py` (CTC over the script, whisper as the
second opinion, 20 ms frame), which returns the measured start of every word. From that table the build derives:

* the cut list: every shot starts on the first word of the clause it serves (`cut_on_word`);
* the caption in/out times, from the same word times;
* the cue list, from the same word times, through `engine/motion_sound.py`.

Picture and sound then read the same numbers. A cut cannot lag the word, because it is the word.

Smooth at the cut: the outgoing shot is still moving on the frame the incoming shot arrives, and the incoming shot
is already in motion on its first frame. No static frame on either side of a cut, no pop.

## 2. Script, sentence by sentence: the object, and the word the cut lands on

The script is the approved five-sentence script (`projects/wa_tg_v2/script/s1.txt`, archived project, read only).

| # | clause | anchor word | the object it is drawn from | real / drawn | new or existing |
|---|---|---|---|---|---|
| 1 | 0.00 | 2.34 | شات جي بي تي بقى بيتكلم مصري بشري | شات جي بي تي | the waveform that turns Egyptian (bars + the word مصري in the accent) | drawn | existing |
| 2 | 2.34 | 1.99 | وبيقدر يشوف اللي إنت واقف قصاده | وبيقدر يشوف | the room photo held in a phone frame | real | existing |
| 3 | 4.33 | 1.30 | بكاميرا موبايلك | بكاميرا | same frame, the viewfinder corners tighten | real | existing |
| 4 | 5.63 | 2.03 | في نفس اللحظة اللي بيتكلم فيها | في نفس اللحظة | waveform and viewfinder side by side, one second | real+drawn | existing |
| 5 | 7.66 | 1.74 | الموديل اسمه GPT-Live-1.2 | الموديل اسمه | the identity strip, the name set in it | drawn | existing |
| 6 | 9.40 | 1.74 | ونزل يوم 18 ديسمبر | ونزل | the same strip, the date stamped on it | drawn | existing |
| 7 | 11.14 | 2.22 | ومعمارية full-duplex معناها إنه بيسمع ويتكلم ويشوف الفيديو في نفس الثانية | ومعمارية | three channels: listen, speak, see, open together | drawn | new |
| 8 | 13.36 | 0.86 | من غير ما يستنى دوره | من غير | the same three channels, the turn-taking gap closed | drawn | new |
| 9 | 14.22 | 0.86 | جاب 15 صوت جديد منهم صوت مصري | جاب | a row of 15 voice chips, the Egyptian one marked | drawn | new |
| 10 | 15.08 | 1.64 | والعدد الكلي بقى 41 صوت في 11 لغة، وده اللي بيخلي التجربة مختلفة عن أي إنجليزي مترجم | والعدد الكلي | 41 chips in 11 groups, the translated-English line struck through | drawn | new |
| 11 | 16.72 | 1.86 | لو إنت على Free أو Go، اللي وصلك اسمه GPT-Live-1.2 Quip وبيشتغل أخف | لو إنت على | the tier table, Free and Go lit, Quip named | drawn | new |
| 12 | 18.58 | 2.70 | والـPlus والـPro والـBusiness عليهم النسخة الكاملة بالكاميرا ومشاركة الشاشة | والـPlus | same table, the paid rows lit, camera and screen-share marks | drawn | new |
| 13 | 21.28 | 1.32 | افتح Voice mode | افتح | the menu, Voice mode opening | drawn | new |
| 14 | 22.60 | 2.30 | دوّر على الصوت المصري في القائمة | دوّر | same menu, the Egyptian voice highlighted | drawn | new |
| 15 | 24.90 | 2.36 | وري الكاميرا أي حاجة قصادك | وري | the viewfinder over the room photo again | real | existing asset |
| 16 | 27.26 | 2.04 | وبعدها ابعتلي النتيجة في كومنت | ابعتلي | the comment box, the line typed into it | drawn | new |
| 17 | 29.30 | 2.38 | عشان نعمل حلقة تانية عليها | عشان | the comment becomes the next film's first frame | drawn | new |

Every row is one shot, and its anchor word is the word the cut lands on. A row marked `state change` is the same
object moved, not a second object: the shot changes, the subject does not.

## 3. Beat list and timings

Clause times below are measured in the previous take of this same script (`projects/wa_tg_v2/content/acts.json`,
speech 0.00 to 31.68 s, 15 acts). They are the shape of the film, not its final clock: the times that fall inside a
clause are proportional estimates and are the ones the aligner will replace. When the new take exists,
`engine/alignment.py` writes `alignment.json`, the build regenerates the table from it, and this document's timing
column is overwritten by generated numbers, not by hand.

| 1 | 0.00 | 2.34 | شات جي بي تي بقى بيتكلم مصري بشري | شات جي بي تي | the waveform that turns Egyptian (bars + the word مصري in the accent) | drawn | existing |
| 2 | 2.34 | 1.99 | وبيقدر يشوف اللي إنت واقف قصاده | وبيقدر يشوف | the room photo held in a phone frame | real | existing |
| 3 | 4.33 | 1.30 | بكاميرا موبايلك | بكاميرا | same frame, the viewfinder corners tighten | real | existing |
| 4 | 5.63 | 2.03 | في نفس اللحظة اللي بيتكلم فيها | في نفس اللحظة | waveform and viewfinder side by side, one second | real+drawn | existing |
| 5 | 7.66 | 1.74 | الموديل اسمه GPT-Live-1.2 | الموديل اسمه | the identity strip, the name set in it | drawn | existing |
| 6 | 9.40 | 1.74 | ونزل يوم 18 ديسمبر | ونزل | the same strip, the date stamped on it | drawn | existing |
| 7 | 11.14 | 2.22 | ومعمارية full-duplex معناها إنه بيسمع ويتكلم ويشوف الفيديو في نفس الثانية | ومعمارية | three channels: listen, speak, see, open together | drawn | new |
| 8 | 13.36 | 0.86 | من غير ما يستنى دوره | من غير | the same three channels, the turn-taking gap closed | drawn | new |
| 9 | 14.22 | 0.86 | جاب 15 صوت جديد منهم صوت مصري | جاب | a row of 15 voice chips, the Egyptian one marked | drawn | new |
| 10 | 15.08 | 1.64 | والعدد الكلي بقى 41 صوت في 11 لغة، وده اللي بيخلي التجربة مختلفة عن أي إنجليزي مترجم | والعدد الكلي | 41 chips in 11 groups, the translated-English line struck through | drawn | new |
| 11 | 16.72 | 1.86 | لو إنت على Free أو Go، اللي وصلك اسمه GPT-Live-1.2 Quip وبيشتغل أخف | لو إنت على | the tier table, Free and Go lit, Quip named | drawn | new |
| 12 | 18.58 | 2.70 | والـPlus والـPro والـBusiness عليهم النسخة الكاملة بالكاميرا ومشاركة الشاشة | والـPlus | same table, the paid rows lit, camera and screen-share marks | drawn | new |
| 13 | 21.28 | 1.32 | افتح Voice mode | افتح | the menu, Voice mode opening | drawn | new |
| 14 | 22.60 | 2.30 | دوّر على الصوت المصري في القائمة | دوّر | same menu, the Egyptian voice highlighted | drawn | new |
| 15 | 24.90 | 2.36 | وري الكاميرا أي حاجة قصادك | وري | the viewfinder over the room photo again | real | existing asset |
| 16 | 27.26 | 2.04 | وبعدها ابعتلي النتيجة في كومنت | ابعتلي | the comment box, the line typed into it | drawn | new |
| 17 | 29.30 | 2.38 | عشان نعمل حلقة تانية عليها | عشان | the comment becomes the next film's first frame | drawn | new |

Totals: 17 shots, 31.68 s of speech, average shot 1.86 s, longest 2.70 s, shortest 0.86 s. Every shot is inside the
style's 0.8 to 3.0 s band, no two cuts are closer than 0.4 s, and no 2 s window holds more than three cuts.

## 4. Length, objects, real against drawn

* Length: about 33 s finished (31.7 s of speech plus head and tail). The final length is whatever the take measures;
  the cut table follows the take, not the other way round.
* Distinct objects: 11. Four exist in the repo already (waveform, room in a phone frame, the simultaneity pair,
  the identity strip). Seven are new (three channels, the voice chips, the counter, the tier table, the voice menu,
  the comment box, the closing frame).
* Real images: one, the room photograph used in shots 2, 3, 4 and 15 (CC BY 2.0, Shixart1985, Wikimedia Commons;
  recorded in `projects/wa_tg_senses/SOURCES.md` with its manifest row). If this film publishes, the credit travels
  with the post package. Everything else is drawn in the cream world.

## 5. New work against what is already in the repo

Already in the repo, and reusable as it stands:

* the four existing objects and their drawing code (`projects/wa_tg_senses/mk_senses.py`);
* the caption band and the lock that nothing sits under the words, the safe-area band, the frame gates (19 pass
  with counts on the test film), fill with beat kinds and the edge clause, the shared declaration reader;
* `engine/alignment.py` (the aligner is written and takes a take and a script);
* `engine/motion_sound.py`, the cue families, and the six sound gates that could not run on a hand-placed mix;
* `tools/encode_film.py` at 60 fps with the hole check.

New work:

1. The full take: five sentences, one take, Achird Egyptian raw, the same voice as the test.
2. The alignment run, and the cut/caption/cue table generated from it (section 1). This is the actual fix.
3. Seven new objects, each with the sentence's own subject, each stopping on a clean edge above the caption band.
4. The overlap rule at every cut, as a build rule plus a measurement: `gates/cut_overlap_gate.py`, which reads the
   two frames on each side of every cut and fails a static side. Proposed, not written.
5. The mix from the plan, so the six sound gates run for the first time on a film that was built for them.
6. A new project directory for the film, declared in `projects/status.json` when it is created.

## 6. Where this film starts (the sound debt)

`docs/SOUND.md` records that a hand-placed mix is an unverified mix: variety, sync, motion-cue, cue-family,
cue-offset and palette have never run on a real film because no film has been built from a motion-sound plan. This
film is built from one. Those six gates are part of this film's definition of done, not an optional pass.

## 7. The one thing blocking the build

`tools speak` is main-agent only, so the full take cannot be generated from here. The plan above is complete
without it; the aligner, the cut table and the build need it. Send the take (or a path to it) and the next step is
the alignment run.
