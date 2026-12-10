# The locked style (2026-12-10)

The owner approved the voice-note film on 2026-12-10 («جامد جداً») and asked for this style to become the project's
style: future films start here. Every number below was measured on that film or on the reference reel it was cloned
from (a 576x1024, 30 fps, 85.97 s reel; the clip itself is not in this repo), not chosen. Where a number and `projects/starter/style.json`
disagree, `style.json` wins and this file explains why it is that number.

What this replaces: the eight-reference-film grammar this repo was built on. That grammar cut on the beat and put
captions at the top; this one never cuts and puts the caption in a pill at 71.5%. Anything in the repo that still
teaches the old grammar is listed as superseded in `docs/STYLE_LOCK_CHANGES.md`.

## 1. Layout, 1080x1920 at 60 fps

| band | value | measured on |
| --- | --- | --- |
| logo dots | left 150 px, top 169 px, three 24 px dots at 45 px pitch | film, every beat |
| handle | centred, top 161 px, 44 px DejaVu Sans bold, direction ltr | film, every beat |
| headline line 1 | top 412 px, right inset 209 px, 760 px box | film, every beat |
| headline line 2 | top 525 px, same box | film, every beat |
| card | top 700 px, right inset 176 px, 728 x 383 px, radius 38 px | film, every beat |
| caption pill | top 1372 px, height 97 px, radius 48.5 px | film, every beat |

In share of frame height, which is how the bands are checked: card top 36.46% and bottom 56.41%, caption pill top
71.46%. The card band must not move between beats and must never touch the caption band; the gap between them is
15.05% of the frame (289 px). This is the owner's recurring complaint ("dead space") turned into a number: the card
fills 36.5-56.4% on every beat, with 728 px of width on a 1080 px frame.

Palette, measured off the approved film: ground `#FEFAF4` to `#F8DFCB` (168 deg linear gradient plus three warm
radial washes), ink `#171211`, accent `#7C28E4`, card `#FEFBFA`, chip `#F7F0E7`, tick `#2E7D32`, unspoken caption
word `rgb(201,190,180)`.

Nothing in a film is ever cut by the frame edge by accident. This holds for every element, at every frame, in every
reaction: a card that tilts or collapses rotates about its own bottom centre and sweeps a corner outward, so a reaction
that looks fine at rest can put a corner past 1080 px. The bands above are not a suggestion and neither is the frame
edge. `hyperframes/js/chain.js` measures each target's transformed box against the frame and bounds the reaction to the
largest angle and translate that keeps the whole box inside; a reaction that had to be bounded says so in the console.
If an element is meant to leave the frame, that is a decision written on the beat, not an accident of geometry.

That bound is a design constraint, not a bug. A 364 px card on a 1080 px frame has 176 px of margin, so a large tilt
cannot fit: the collapse in the example beat is now bounded to a few degrees and reads as a small settle rather than a
topple. When a reaction needs to read bigger than the bound allows, the answer is a reaction that fits inside the frame -
a scale-down, a fade, a downward settle - not a looser bound. Bounding is what keeps the frame edge honest; choosing a
reaction that survives it is the author's job.

## 2. Transitions: continuity, never a cut

Measured on the reference first: across its 86 s the largest single-frame change is 2.96% of pixels and the four
biggest scene changes run 9-14 frames at 30 fps, which is 0.30-0.47 s with a median of 0.40 s. There are no cuts in
it at all. Our first build cut at every beat (2.5-3.2% of the frame in one 60 fps frame, then a frozen frame), and
that is what the owner rejected.

The rule, and how it is built:

1. **A scene change is a 0.36 s window centred on the beat boundary** (0.18 s either side).
2. **The headline changes sequentially, never simultaneously.** The outgoing line fades out over 0.18 s and is gone
   at the boundary; there is a near-empty frame; the incoming line fades in over the next 0.18 s. No frame anywhere
   has two different sentences both readable in the same box. A dissolve between two sentences is a double
   exposure, not a transition.
3. **The card content follows the same curve, and the outgoing content scales to 90%** about its centre while it
   leaves. The white card shell itself does not move, shrink or fade; only what is inside it changes.
4. **No card ever sits empty.** The first element of a beat starts at the beat itself (within 0.05 s), never on a
   later word. A card that arrives blank for a second reads as a bug.
5. **The caption pill resizes continuously.** Width is interpolated from the previous chunk's width over 0.16 s with
   an ease-out, the text cross-fades over 0.12 s, and during a pause between sentences the last chunk holds rather
   than the pill collapsing to zero width.

Measured on the approved film after the fix: at each of the six boundaries the whole change is spread across 33
frames with a largest single-frame step of 1.6-2.6%, for a total change of 2.1-3.2%. Same total change as the
rejected version, distributed the way the reference distributes it.

Motion cause rule, which the transitions obey and every other move must too: **nothing moves without a cause in the
voice or in new information on screen.** The owner rejected an earlier film with «كل حاجة في الفيديو بتتحرك بدون
فايدة حرفيًا».

## 3. Captions: karaoke, no punctuation

- The caption is the spoken words as spoken, in a white pill: the whole current chunk visible, spoken words in ink
  `#171211`, the word being spoken turning accent `#7C28E4` over 0.15 s, words not yet spoken in `rgb(201,190,180)`.
- **No punctuation on any on-screen text.** Commas, full stops, question marks, colons and ellipses are stripped
  before layout, not hidden with colour. The voice carries the punctuation.
- Chunks break at commas, and no chunk runs past 6 words.
- Technical words stay in Latin inside the Arabic line (`Record`, `Time stamp`, `Hugging Face`), in the Latin face.
- One pill, one line, centred; if a chunk is wider than 660 px the type scales down to fit rather than wrapping.
- Font: Noto Kufi Arabic Bold 700 at 45 px inside the pill, padding 41 px, word gap 12 px.

## 4. Type, and the two Cairo Black traps

| use | face | size |
| --- | --- | --- |
| headline | Cairo Black 900 | 85 px, line height 113 px |
| caption | Noto Kufi Arabic 700 | 45 px |
| handle | DejaVu Sans bold | 44 px |
| numbers, timestamps, latin chrome | DejaVu Sans Mono 700 | 30 px |

Two joins in Cairo Black are drawn wrong at final pixel size, and both have shipped before:

1. **ه draws as a loop that reads as م.** The word looks like a different word and the caption is wrong.
2. **A medial ن before ي with two dots reads as ت.**

Rule: any word containing either join is set in **Noto Kufi Bold inside the same line**, at the same size, and the
line is checked at final pixel size, never at thumbnail size. A build step reads the project's strings, flags every
word with either join, and fails the build unless that word is marked to be set in Noto Kufi. Two real catches from
the approved film: مجاني read as مجاتي, and الميزانية read as الميزاتية.

## 5. Beats are cut on real pauses in the voice, not on equal thirds

A beat boundary is the midpoint of the silence between the last word of one sentence and the first word of the next,
taken from the voiceover's own segment list. The approved film's seven beats land on the pauses at 4.370, 10.160,
15.920, 19.750, 26.370 and 31.940 s, with the gaps they came from measuring 1.18, 0.76, 0.84, 0.90, 0.86 and 0.80 s.
Word times inside a sentence are distributed by character weight across the measured speech span, so a caption
never leads or lags the voice.

The film ends on the last spoken sentence and holds it; there is no call to action, no follow line and no wordmark
outro. The owner deleted that beat («امسح الاوترو الي بيقول تابعنا») and it does not come back without his word.

## 6. The voiceover

Achird, natural, unslowed. Master: -16 LUFS integrated and a -1.5 dBTP ceiling (the approved film measures -16.81
LUFS and -0.82 dBTP after limiting). Word timings come from the voice file itself, never from a guess.

## 7. Sound: chosen per film, and every move has one

Two rules, both his, quoted in the order he said them. Music is still open: he has not settled a bed, so the project
ships no default bed and no cue library.

### 7.1 There is no house set of sounds

His words (2026-12-10): «مفيش حاجة اسمها هما الاساس، احنا بنستخدم SFX من كل حته على حسب الفيديو والي يتناسب».

Each film picks its own sounds for what happens in it, from wherever fits. There is no base layer, no default set, and
no cue library a film inherits. `docs/SFX_REGISTRY.md` is a record of what a film used, with its source and licence - not
a set to reuse; a later film may reuse a row, and nothing may assume it.

The project's own reading, not his words: the engine's structural cue plan (`engine/sfx.cue_plan`, which places a slide
at a beat start, a fall as something comes down, an impact at a contact, a card or a hit for each card a chain reaction
reaches, a tick at a caption change) is a floor, not the house set this rule forbids. A film with no opinion still gets
sounds that fit its structure; the film's own choices override them. Without that line the engine would be the default
set by another name. A chain and an interaction therefore arrive heard: a beat that declares one needs no hand-placed
cue to pass 7.2.

### 7.2 Every moving element has a fitting sound

His words (2026-12-10): «كل جزء بيحصل او معظم الاجزاء بيبقا ليه SFX وتفاعلات وحاجات تجذب العين».

A move that is visible is heard, at the same moment. A sweep that travels in silence is a defect, not a taste. One cue
serves one move; a cue covering two unrelated moves is two cues.

The project's own reading, not his words: "at the same moment" is checked as a cue within a small window of the move's
start, and that window is an implementation tolerance that lives in `tools/motion_sound_check.py` and is adjustable. It
is not a style number, he has never given one, and if it ever needs to be his we ask him.

The check runs in `make_video.py`'s gate list and in the CI lint job, so a silent move is caught before a render. It
reads the motion the project declares (a chain's fall and every reaction, an interaction's contact, sink, state and
topple, every element the config gives an `anim`, each caption line change, and the beat handoff the build adds at every
boundary) and the cues the mix will place, FAILs a move with no sound (beat, element, time, file), WARNs a cue with no
move behind it, and prints what it cannot judge: motion written inside a scene file and named nowhere in config is
invisible to it, so those elements are listed as unjudged rather than called clean. A move is compared with the cues of
its own beat, and the beat-start slide answers only for the handoff it marks, so a sound in the next beat or a boundary
slide cannot quietly cover a silent move. On a fresh clone, where neither the built timeline nor the generated audio
exists, each beat is compared on its own clock and the tool says so.

A cue with no move behind it is the same defect seen from the other side, and the demo films do not tolerate it: where a
cue had nothing moving under it, the cue went (`"no_final_riser": true` in `projects/*/config.json`) rather than the
sound staying on to fill a silence. A sound also has to land on the frame, not after it: a library file's dead lead is
trimmed in `engine/sfx.py` before it is placed, because 26-120 ms of air at the head of a cue is a cue that starts late.

What is recorded but not adopted: a track used by a future film must be free for commercial use on YouTube and TikTok,
need no attribution, and not be registered with a rights management service. That is a requirement on the licence, not
a decision to use music.

## 8. How to check a film against this file

1. Bands: card top and bottom within 36.46-56.41% of frame height on every beat, pill top at 71.46% and 97 px tall,
   nothing crossing the 15.05% gap between them.
2. Transitions: at every boundary, no single frame changes more than 3% of pixels, the change is spread over at
   least 24 frames, and no frame has two headlines legible.
3. Cards: no frame in a beat shows a card with nothing in it.
4. Captions: no punctuation in any on-screen string, the current word is the only accent-coloured word, the pill
   never collapses to zero width between chunks.
5. Type: every line is checked for the two joins at final size, and a word with either join is set in Noto Kufi.
6. Beats: every boundary sits inside a measured pause in the voice.
7. Anchoring: every scene starts within 2 frames of its anchor word, and no element appears before its word (9.1).
8. Moves: two scenes in the film do not share an entry move, and the film's background is not the previous film's (9.3).

## 9. The screen follows the voice, and the moves it uses

**9.1 Every scene boundary and every moving element is anchored to the word that says it.** Measured with Whisper on the
delivered voiceover: word-level start and end for every word. The anchor table is generated from the transcript itself,
so no scene time is typed into the engine by hand. A scene may start at most **2 frames** away from its anchor word, and
a build step fails the build past that. No element appears before its word; anticipation of one frame is allowed, never
more. If the voiceover is re-recorded, the transcriber and the manifest are re-run and nothing else changes.

**9.2 The moves this channel uses, measured.** Each is a default, not a template: a film may use a different move as
long as it names the reason.

| Move | Measurement | Where it earns a beat |
| --- | --- | --- |
| Card build-in | the card rises 36 px over 0.30 s | a card arriving with its content already in place |
| Row fill | elements appear one by one, 0.30-0.50 s apart, in reading order of the spoken line | a list being read out loud |
| Type-on | 2-4 characters per step | text a human would actually type |
| Step badge | a numbered chip (١ ٢ ٣ ٤) that stays for the whole scene | any scene that is a step of a process |
| Scene change | a 0.35-0.40 s cross-fade, never a hard cut | every scene change |
| Number chips | Arabic-Indic numerals, always | any count on screen |

**9.3 Variety is a rule, not a preference.** Two scenes in one film may not share the same entry move, and two films may
not share the same background.
