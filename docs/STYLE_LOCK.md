# The locked style (2026-12-10, revised 2026-12-11)

The owner approved the voice-note film on 2026-12-10 («جامد جداً») and asked for this style to become the project's
style: future films start here. Every number below was measured on that film or on the reference reel it was cloned
from (`video-9a1c4e18.mp4`, 576x1024, 30 fps, 85.97 s), not chosen. Where a number and `projects/starter/style.json`
disagree, `style.json` wins and this file explains why it is that number.

**The 2026-12-11 revision is the current baseline.** The owner approved the corrected film with «كدا بيرفكت يلا بقا
بينا عايزك تحدث المشروع علي الاحداثيات دي كاخر اصدار بلظبط حرفيا» and then «فيديوهاتنا القايمه باستخدام المشروع تبقا
كدا ونطورها اكتر واكثر مع الوقت»: this file plus `library/` is what every film built from now on starts from, and a
film adds to it instead of forking a look. Four clauses changed on his notes: the container rule (2.4), the caption
change is a cut (2.5), the trigger and phrase rules (2.6), and the object replacing the fixed card (1b).

What this replaces: the eight-reference-film grammar this repo was built on. That grammar cut on the beat and put
captions at the top; this one puts the caption in a pill at 71.5% and cuts only on a beat boundary (amended
2026-12-23, section 2). Anything in the repo that still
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

### 1b. The object replaces the fixed card (2026-12-11)

The card shell of the 2026-12-10 film is not the layout any more. Each beat brings an object whose form comes from its
own sentence, and the band above is the constraint that object obeys, not a shell it is poured into. Two boxes are
fixed by their CSS and measured here as a share of frame height: the voice-note pill at 41.67-54.69% (top 800 px,
250 px tall) and the convert card at 40.10-63.65% (top 770 px, 452 px tall). The other five objects take their height
from their content (the choice tray, the chat window, the clean sheet, the timestamp rows, the strike rows), so their
band is measured on the rendered frame by `gates/presence_gate.py` and `gates/centering_gate.py`, not read off a
stylesheet. What holds for all seven: none of them enters the caption band at 71.46%, and none leaves the upper area
of the frame empty.

Palette, measured off the approved film: ground `#FEFAF4` to `#F8DFCB` (168 deg linear gradient plus three warm
radial washes), ink `#171211`, accent `#7C28E4`, card `#FEFBFA`, chip `#F7F0E7`, tick `#2E7D32`, unspoken caption
word `rgb(201,190,180)`.

## 2. Cuts and transitions

**Amended 2026-12-23: a cut at a beat boundary is legal.** Asked whether the film should cut at all, the owner said
«ايوا انا اصلا مطلبتش نلغي الكاتات» - he never asked for cuts to be removed. The 2026-12-10 rejection this section
was written from was of a build that cut and then held a frozen frame; the frozen frame is what he rejected, not the
cut. The rule is now:

- A beat boundary may be a **cut**: the picture changes on the cut frame itself, with no fade, dissolve or morph.
- A cut must land as a visible change **within 200 ms** of the boundary, measured by `gates/cut_overlap_gate.py`.
- **Nothing freezes beside a cut.** The three frames either side must each move (the gate's FROZEN clause). A shot
  that has already stopped moving when the next one arrives is the defect.
- The room may take a new light state on the cut frame. Whole-frame luminance is not a target: a composition change
  that moves luminance (a dark panel to a light wall) is what a cut looks like, and is not a flash.
- Where a beat boundary is **not** a cut, the continuity rule measured below still applies exactly as written.

Measured on the Muse film (2026-12-23), eleven beat boundaries as cuts: every one changes the picture within 200 ms
(200 ms window 6.3-9.2 against a film median of 0.25) and no side freezes; frame-to-frame change across each cut
6.0-9.3, against 0.003-0.11 before the cuts existed.

Measured on the reference first: across its 86 s the largest single-frame change is 2.96% of pixels and the four
biggest scene changes run 9-14 frames at 30 fps, which is 0.30-0.47 s with a median of 0.40 s. There are no cuts in
it at all. Our first build cut at every beat (2.5-3.2% of the frame in one 60 fps frame) and then held a frozen
frame; the frozen frame is what the owner rejected (see the 2026-12-23 amendment above).

The rule, and how it is built:

1. **A scene change is a 0.36 s window centred on the beat boundary** (0.18 s either side).
2. **The headline changes sequentially, never simultaneously.** The outgoing line fades out over 0.18 s and is gone
   at the boundary; there is a near-empty frame; the incoming line fades in over the next 0.18 s. No frame anywhere
   has two different sentences both readable in the same box. A dissolve between two sentences is a double
   exposure, not a transition.
3. **The content follows the same curve, and the outgoing content scales to 90%** about its centre while it leaves.
   The frame itself never moves, shrinks or fades; only what is inside it changes.
4. **No container ever sits empty, on any frame.** A container enters with its first content on the same frame it
   appears, and a beat's first element may land on the word that names it rather than on the beat boundary: the
   corrected film's convert card enters on «سبيس», not at 4.37 s, and that is right because the card is what the word
   is about. What is forbidden is the container arriving first and the content arriving later: that shipped once and
   the owner caught it as a card standing empty on screen. Counted frame by frame on the corrected film: zero frames
   with a container and no content in it.
5. **A caption change is a cut, not a cross-fade.** The previous chunk is gone on the frame the next one appears;
   the pill's width still interpolates over 0.16 s with an ease-out, and during a pause between sentences the last
   chunk holds rather than the pill collapsing to zero width. The 2026-12-10 film cross-faded the text over 0.12 s
   and showed two captions at once; counted on the corrected film, no frame in 2161 carries more than one caption.
6. **Nothing animates before its trigger, and a meter spans its phrase.** A control cannot act before its activation:
   the voice-note waveform is still until the play press, then it rides the voice. A thing that stands for a phrase
   moves across the whole phrase, not at its end: the record tile's meter starts on «وتتكلم» and keeps moving until
   the line is over. Both are gates (`gates/trigger_gate.py`, `gates/phrase_gate.py`), declared per element in
   `<project>/gates/motion.json`.

Measured on the approved film after the fix: at each of the six boundaries the whole change is spread across 33
frames with a largest single-frame step of 1.6-2.6%, for a total change of 2.1-3.2%. Same total change as the
rejected version, distributed the way the reference distributes it.

Motion cause rule, which the transitions obey and every other move must too: **nothing moves without a cause in the
voice or in new information on screen.** The owner rejected an earlier film with «كل حاجة في الفيديو بتتحرك بدون
فايدة حرفيًا».

## 3. Captions: one static line, no punctuation

The owner's rule, quoted from `/memory/knowledge/preferences/instinct/instinct-video-production.md`:

> «On-screen captions use the original engine style - one wide line with a dark shadow/outline, no boxes, **not word
> by word**»

and the word-by-word caption system was removed from the engine (`/memory/knowledge/decisions/kinetic-captions-removed.md`),
and the caption style library was deleted from the project on his word
(`/memory/knowledge/decisions/caption-styles-library.md`).

- One wide line of ink `#171211` with a shadow. **No box, no pill.**
- The whole line arrives at once and stays still: no word takes the accent, no unspoken word is greyed. Colouring a
  word, in any colour, is word-by-word and is not this style.
- No punctuation on any on-screen text. Commas, full stops, question marks, colons and ellipses are stripped before
  layout, not hidden with colour. The voice carries the punctuation.
- A line breaks where the meaning ends, never mid-phrase; six words is the ceiling, not a place to cut.
- A technical or product name stays in Latin inside the Arabic line and is isolated LTR, so `GPT-Live-1.2` and
  `@mesh3arf.official` keep their order and their dot.
- Font: Noto Kufi Arabic Bold 700 at 45 px, centred at 71.5% of the frame height.

*What this section said before 2026-12-19 - a white pill, the spoken word turning accent over 0.15 s and unspoken
words in grey - came from the rejected `upgrade/attention-standard` branch, not from the owner. It is replaced above
with his own words.*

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
line is checked at final pixel size, never at thumbnail size. `tools/check_font_traps.py` is a build step: it reads
the project's strings, flags every word with either join, and fails the build unless that word is marked to be set
in Noto Kufi. Two real catches from the approved film: مجاني read as مجاتي, and الميزانية read as الميزاتية.

## 5. Beats are cut on real pauses in the voice, not on equal thirds

A beat boundary is the midpoint of the silence between the last word of one sentence and the first word of the next,
taken from the voiceover's own segment list. The approved film's seven beats land on the pauses at 4.370, 10.160,
15.920, 19.750, 26.370 and 31.940 s, with the gaps they came from measuring 1.18, 0.76, 0.84, 0.90, 0.86 and 0.80 s.
Word times inside a sentence are distributed by character weight across the measured speech span, so a caption
never leads or lags the voice.

The film ends on the last spoken sentence and holds it; there is no call to action, no follow line and no wordmark
outro. The owner deleted that beat («امسح الاوترو الي بيقول تابعنا») and it does not come back without his word.

## 6. The voiceover

Achird, natural, unslowed. Master: **-14 LUFS integrated and a -1 dBTP ceiling**, read with `ffmpeg -af
ebur128=peak=true` - ebur128 is the reference and `loudnorm` in measurement mode is not used to decide anything. The
chain is loudnorm two-pass, then gain into a limiter, with the headroom added before the limiter and never a wider
gate. The two films that ship measure -13.40 LUFS / -1.20 dBTP (chat_apps) and -13.50 / -1.00 (shopping3). Word
timings come from the voice file itself, never from a guess.

## 7. The mix has a hierarchy, and it is measured

Which sounds a film uses is still its own choice - there is no canonical cue set and no base layer
(«مفيش حاجة اسمها هما الاساس»). What is not open is the shape of the mix, and it comes from the owner directly
(2026-12-11): «الانتقالات والكاتات بيبقا ليها ساوند ايفكت وكل حاجه تستدعي الساوند ايفكت بيبقا ليها ساوند ايفكت
والموسيقي بتبقا واطيه علي قد متقدر والساوند ايفكت اعلي منها عشان يبقا واضح والصوت ف اعلي لاير».

1. **Voice on top, at unity.** The voice is never re-timed, re-levelled or processed to make room.
2. **Effects clearly above the bed**, so each one reads as an event.
3. **The bed as low as it can be while still felt**, ducked under speech.
4. **Every transition and every caption change carries a cue**, and so does anything else that calls for one. A cue on
   every one of them is the rule; leaving them silent because the film already has "enough" sounds is the mistake that
   was caught twice.

The numbers are not invented. They are measured off film12, the mix he approved, and kept in
`projects/*/sound/reference_mix.json` for the film being built and in this table for the project:

| measured on film12 (`projects/reel_ref_clone/out/film12.mp4`) | value |
| --- | --- |
| voice peak / rms | -0.9 dBFS / -16.4 dBFS |
| bed in the gaps between lines | -34.7 dBFS |
| bed under speech | -38.1 dBFS (ducked 3.4 dB) |
| bed peak | -18.9 dBFS |
| effects at the six cut times | 0.2-2.9 dB above the bed, i.e. nothing there |
| effects elsewhere | not separable: no voice stem exists for film12, so its effects cannot be taken out of its voice |

`gates/sound_gate.py` holds a film to that shape: the bed at -34.7 +/-3 dBFS in the gaps, ducked 2-6 dB under speech,
every cue at least 8 dB above the bed at its own moment, the voice peak at least 10 dB above the loudest cue, a cue
within 0.30 s of every cut and within 0.20 s of every caption change. A film that means to ship silent declares
`{"silent": true, "why": "..."}` in its own `sound/cues.json`; silence is a decision, never a default.

## 8. How to check a film against this file

1. Bands: card top and bottom within 36.46-56.41% of frame height on every beat, pill top at 71.46% and 97 px tall,
   nothing crossing the 15.05% gap between them.
2. Transitions: at every boundary, no single frame changes more than 3% of pixels, the change is spread over at
   least 24 frames, and no frame has two headlines legible.
3. Cards: no frame in a beat shows a card with nothing in it.
4. Captions: no punctuation in any on-screen string, the current word is the only accent-coloured word, the pill
   never collapses to zero width between chunks.
5. Type: every line passes `tools/check_font_traps.py` at final size.
6. Beats: every boundary sits inside a measured pause in the voice.
7. Motion: nothing animates before its trigger, and every meter spans the phrase it belongs to
   (`gates/trigger_gate.py`, `gates/phrase_gate.py`, from the declarations in `gates/motion.json`).
8. Icons: every icon is a vendored file and every shape in it has the geometry it needs (`gates/icon_gate.py`).
9. Library: every component in the film is in `library/` or declared as a new addition (`gates/library_gate.py`).
10. Delivery: the file is yuv420p / High, written by `tools/encode_film.py` and nothing else (`gates/encode_gate.py`).
11. Defects: `docs/DEFECTS.md` has no open row (`gates/defects_gate.py`).

All of it in one command: `python3 gates/preflight.py --project <project>`.

## Bed degree (locked 2026-12-11)

The music bed sits **18 dB under the film12 hierarchy**: -52.8 dBFS in the pauses, -46.8 dBFS under the voice, while
the voice stays untouched at -4.5 dBFS peak. The owner picked it by ear from three rendered degrees (-6, -12, -18 dB);
`music_bed18dB.m4a` is the one he chose. Every later film uses -18 dB as the default bed degree unless he says
otherwise.

## WhatsApp bubble direction (locked 2026-12-11)

The Arabic WhatsApp interface is mirrored: an incoming message sits on the **right** of the chat, a sent message on
the **left**, and the time with its state mark sits in the **bottom-left** corner of the bubble in both cases, with
the mark (clock, or the checks) on the outer left edge. The text inside the bubble still runs right to left. The
owner confirmed this on his own phone and approved the still of beat 7.

This replaces the earlier right-side placement of the sent bubble.

## The headline turns over with the caption (locked 2026-12-11)

The new beat's headline appears at the **end of the cross-fade**, not at the boundary. On every beat boundary the
first caption line of the new beat starts 0.31-0.355 s after the boundary, and the new composition arrives with it,
so a headline that switched at the boundary ran ahead of both the caption and the picture for about a third of a
second. The handover now happens at `ph >= 0.98`, which puts it within a frame of the caption change and the new
composition. Measured: beat 5 boundary 16.110, headline 16.410, caption change 16.420, dialog arrives 16.420.

## A container and its content arrive together (locked 2026-12-11)

No frame shows a container without its content. The scheduled-message card carries its message from the moment the
card is visible: the bubble arrives at the beat's start + 0.25 s, behind the card's own 0.40 s fade, so the window
where a visible card holds no message is 170 ms and the card is under 40% opacity for all of it. The clock and the
time on that bubble stay keyed to the word «جدولة», because they are the state change, not the content.

## Every surface arrives full (locked 2026-12-11)

Clause 2.4 says no container ever sits empty. The owner pushed the same rule one level in on the trial build
(2026-12-11, six numbered points): **no surface in the picture may appear empty or near-empty, on any frame.** A
surface is anything the frame shows as an object with an inside - a player, a card, a window, a sheet, a row. It
arrives carrying its own content, and the content is part of its arrival, not something that lands after it.

Per surface, what "full" means - the checklist the owner gave, one line per surface:

1. **Video screen:** a thumbnail with a title, a length and a play mark, plus a progress line. An ad state adds the
   ad strip and the skip chip over that same thumbnail; it never replaces the content.
2. **App card:** icon, name, size, and the action button. The accent colour the beat is about sits in the headline,
   not on the card alone.
3. **Browser window:** an address bar with a path in it, then the file name and its size, then the download button.
4. **Account sheet:** a real account row - avatar, account name, the line that says which account it is - and the
   button under it. "Real" means a name and a state, not a grey placeholder bar.
5. **Library row:** a thumbnail, a name, a length and a size on every row, and the row's own progress where the row
   is a download.
6. **A state that lands** (a chip, a badge, a confirmation) lands over content that is already there. The media is
   present from the surface's first frame; the state is what moves.

Two consequences. A surface that cannot be filled is not shown at all - a decorative empty card is a defect, not
neutral space. And the surface's content is decided when the beat is designed, not at render time: if the copy for
its content does not exist, the surface is the wrong form for that beat.

Measured on the trial build: all six beats, one surface each, zero frames with a visible surface and no content.

## The take is used as it came out (locked 2026-12-11)

The voiceover is **Achird, raw**: no speed-up, no slow-down, no time-stretch, no cutting, no splicing two takes. The
take is used exactly as it came out of the generator, and the film is built to the take's length - never the other
way round. If the read is 20.40 s, the film is 20.40 s; the beats, the pauses and the last held frame come from that
file.

What this rules out, all of which were tempting and all of which are forbidden: shortening a pause to make a beat
tighter, trimming a breath, `atempo`, `rubberband`, speeding the file up by 2% to land a boundary, and re-recording
so the read fits a planned duration. A read that runs long is the read; a beat that does not fit is the beat that
changes.

Word and beat times are still measured from the file itself (section 6), and the only processing the voice ever gets
is the master chain: unity gain into the mix, then the ceiling.

## A real image or a design: the line is what the viewer does (locked 2026-12-11)

The question is not "which looks better". It is: **will the viewer do this step themselves after the film?** If yes,
the frame shows the real thing. If the frame is making a point rather than showing a step, it is designed.

**Real image** - a screenshot of the app screen, the download page, the sign-in sheet, the settings row: anything the
viewer is about to open on their own phone. And every brand icon and logo, which rule 2 below covers without
exception. A drawn stand-in for anything else needs a written reason that no real source exists (`docs/SOURCING.md`,
the sourcing gate).

**Design** - a pre-roll ad strip, a feeling, a promise, a dramatised scene, a card that stands for an idea: a beat that
is an argument rather than a step. Designed surfaces still follow "Every surface arrives full": the form carries real
content, never a grey placeholder.

**Four rules for the image itself.** They apply whatever the answer above was, and they are the difference between a
frame that shows something and a frame that decorates.

1. **A real image lives inside a designed card.** A screenshot is never the whole frame: it sits in the frame's own
   card, at the band and the size the style already uses, and it appears **at the moment the voice names it**. One
   image, in the second the line about it is spoken - not a wall of screenshots, and not one that arrives early and
   waits.
2. **A logo and an icon are always real, from the official source.** Never drawn, traced, re-lettered, recoloured or
   approximated, and never lifted from a screenshot at low resolution when a clean mark exists (`docs/SOURCING.md`).
3. **An application screen keeps its real form and drops its fake content.** The shell is real - the title bar, the
   rows, the buttons, the spacing - while the inside is masked or schematic: bars for names, dots for numbers, a
   blurred or blanked field where a real person's data would be. Invented text that looks like a real screen makes a
   fake screenshot, and a fake screenshot is worse than a designed card.
4. **An accent-colour highlight marks the exact place the viewer will press** - the field, the button, the tab - and
   nothing else. It is a pointer to the step, not a decoration: one highlight, on the thing the line is talking about,
   in the accent the style already owns.

**A screenshot ships only if it is clean.** Three things make it a defect rather than an image: an editor artifact in
it (a selected element, a bounding box, a cursor, a browser extension badge, a notification), a partial crop of a
surface the beat names (half a page, a cut-off dialog, a truncated row), and dead empty space inside the card where the
content should be. A screenshot with any of the three is fixed or replaced, never shipped as neutral.

What this rules out: drawing an app screen because a clean screenshot is inconvenient, designing a card to stand in
for a page the viewer is about to visit, and keeping a screenshot whose only problem is that it was captured badly.

How it is checked: the real-image half is a gate (`docs/SOURCING.md`, `tools/sourcing.py` runs for every project, and
a named thing without a real image and a provenance line fails the build). The clean-screenshot half is a review step
on the beat, and the reviewer is whoever assembles the frame.

## The top strip is identity, never browser chrome

The owner chose this on 12 Dec 2026 (option أ of three shown): the handle set in the channel's own font, with a
short accent dash beside it. The three dots are gone for good.

1. **No browser chrome, ever.** No three dots, no window shape, no address bar, no traffic lights, no tab. The top
   of the frame says "this is the channel", not "this is a screenshot of a phone".
2. **The handle is the channel's handle, in the channel's font.** Kufi 700, right-aligned, `direction: ltr` so the
   Latin handle never reverses.
3. **The dash takes the film's accent colour, from the film's own `--accent`.** Never a fixed green: a violet film
   gets a violet dash. The engine declares the default on `html, body` and each project overrides it in `mk.py` with
   `html, body { --accent: #XXXXXX; }`. It must be set on `body` as well as `html`, because the strip inherits from
   `body`, so an `html`-only override loses to the engine's `html, body` default.
4. **The block is defined once, in the engine.** `engine/locked/template.html` carries the whole strip: it no
   longer draws the three dots at all, it hides `#dots` outright (`display: none !important`) so markup that still
   carries them cannot show them, it sets the handle in Kufi 700 at 30 px, right-aligned with `direction: ltr`, and
   it draws the 46×3 dash from `var(--accent)`. A project's `mk.py` copies that block into the film it writes,
   because each `film.html` is standalone and carries its own CSS, but it does not define it any other way: the
   engine is the source of truth, so a change to the strip is a change to the engine first and the copies follow.
## No progress bar, in any form (locked 2026-12-12)

The owner stopped the shopping film on 12 Dec 2026 with «كلو تمام بس شريط التقدم الي ف كل المشاهد م عايزو». What he
stopped on was the accent rule that crossed every object: a thin flat bar whose length grew through the beat. A viewer
reads that as a progress bar, so it is not a styling question and it does not get restyled.

**ممنوع أي شريط تقدم أو مؤشر طول في أي فيلم، بأي شكل.** No progress bar, no length indicator, in any film, in any
form. Not a rule that travels across the object, not a fill, not a segment count, not a track under a caption, not a
bar at the edge of the object. The film's progress is told by the voice and by the beats, never by a device.

1. A thin flat bar whose length grows through a beat is banned, whether it is drawn as an element or animated with
   `width` or `scaleX`. `gates/no_progress_gate.py` measures the delivered frames for it and fails the film.
2. The device is gone from the template as well as the films: the numbered step rail is retired (D04 in
   `docs/MOTION_DEVICES.md`), the fixture's beats no longer carry it, and `gates/rail_gate.py` — which required it in
   every beat — is deleted rather than left to contradict this rule.
3. What is allowed: the object moving under its own beat (the 100% to 102% push), the caption's current-word mark,
   and static rules that are part of a surface. None of them is a length that advances.

## Every spoken line is drawn (locked 2026-12-13)

The owner reviewed the Gemini Transcribe film on 13 Dec 2026 and stopped it with:

«هو تمام جدا التصميم والموشن جرافيك حلو بس ليه مش كل الكلام اللي بيتكلم بيبتشرح بالموشن جرافيك، يعني كاتم معين
بس اللي بيتشرح، وده بيسبب وجود فريمات ثابتة لوقت طويل. المفروض ميبقاش في كلام بيتكلم مش بيتشرحش على الشاشة، من
أقل تفصيلة لأكبر تفصيلة.»

**كل جملة في الفويس ليها عنصر على الشاشة بيشرحها، وكل تفصيلة جوه الجملة ليها تمثيل بصري. مفيش فريم ثابت، ومفيش
جملة صوت شغالة والكادر ساكن.** Every line the voice speaks has an element on screen that explains it, and every
detail inside the line — a number, a name, a comparison, a verb — has a visual representation. There is no still
frame, and no line of narration runs while the frame sits still.

1. The unit is the line, not the beat. A beat that carries six spoken lines owes six things to look at; one object
   that arrives on the first word and holds is the defect this rule names, however good the object is.
2. A detail is not explained by the sentence's subject. "8 ساعات" is the number on screen, not a card that says
   recording; "وتكتب وراه" is a hand or a line being written, not the same wave that was already there.
3. An element that has done its job hands the frame on: it transforms into what the next line needs, or it leaves
   as the next one arrives. Nothing holds the frame alone for more than a line.
4. The build order changes with this rule: the line map comes first — every caption line, its timecode, the element
   that explains it and the motion it makes — and the film is built from that map. A beat is not designed and then
   narrated over; `projects/gemini_transcribe/docs/LINE_MAP.md` is the first one written this way.
5. What a still frame is measured against: `gates/no_progress_gate.py` and `gates/presence_gate.py` already measure
   the frame, but neither of them can see a sentence with nothing happening. The map is the check for that until a
   gate measures motion per caption chunk.

## No shot holds an empty middle (locked 2026-12-19)

A stage object is bound to the shot, never to a word deep inside it. The Plus/Pro/Business shot opened at 31.68 s and
its card entered at 35.58 s, so the film showed a headline on an empty background for 3.9 s — the longest dead run in
the whole reel, and the only one the density measurement caught as a single block.

**Every beat's stage object is on screen within 0.35 s of the shot opening.** `gates/shot_enter_gate.py` fails the
render otherwise, reading the film's own `BEATS` table — the list the renderer draws from, so a shot cannot pass the
gate and still enter late on the frames. In `mk.py` this is the clamp that binds every `class="el"` to `t0 + 0.35`
however deep in the beat its `data-w` anchor sits; the stagger belongs inside the shot, never before it.

## A palette starts above the measured floor (locked 2026-12-21)

Film 2 (`projects/wa_tg_sketch2`) shipped with three text elements the owner could not read, and every one of them was
a palette decision rather than a layout one: the handle was a grey (`#8C8681`, 3.46:1 on the cream ground), the search
placeholder was the ink colour at 34% opacity (2.16:1 even as pure black at that opacity), and the chat-list timestamps
were the ink at 40% (2.59:1). None of them looked wrong in a stylesheet. All three were found by measuring the render.

The floor is WCAG 1.4.3 and it does not move: **4.5:1 for body text, 3.0:1 for large text** (40 px and up, or 28 px
bold and up), measured against the colour actually behind the words at their effective opacity, best reading per shot.
What this clause adds is where a new palette has to start, so the floor is met by design instead of discovered late:

| carrier | film 2 value | measured |
| --- | --- | --- |
| body ink `#171211` on ground `#FEFAF4` | as declared | 17.85:1 |
| secondary grey (handle) `#74706B` on ground | the darkened value | 4.73:1 |
| placeholder, ink at opacity | 0.62 | 4.91:1 on the chip `#F3ECE0` |
| de-emphasised timestamp (chat list) | 0.62 | 5.19:1 |
| white `#FFFDF9` on accent `#7C28E4` | full | 6.30:1 |
| white on accent, bubble text at 0.61 | as drawn in beat 8 | 3.21:1 (large text, floor 3.0 — the film's tightest reading) |

1. **A secondary grey is chosen by its ratio, not by its look.** On this ground `#74706B` is the lightest grey that
   clears 4.5:1; `#78746F` measures 4.46 and does not.
2. **De-emphasis is opacity on the ink, never a paler ink.** A pale grey at low opacity stacks two reductions and lands
   near 2:1. The ink at 0.62 keeps the hue and clears the floor.
3. **Every de-emphasised element is measured, not assumed.** The handle, the placeholder and the timestamps were three
   separate failures of the same idea, so a new palette checks all three classes before the first render.
4. **The accent is a surface, not a text colour.** White on `#7C28E4` is 6.30:1 and fine; the accent itself on the
   cream ground is 6.16:1, so accent-coloured type is allowed but leaves little room, and accent type at reduced
   opacity is not.

## Display numerals are chosen by the shape of their zero (locked 2026-12-21)

Film 3 closed on «١٠٠٪» at 104 px and the last thing on screen did not read as a number: the two zeros drew as filled
squares, so the line read as a percent sign, a bar, and two boxes. Earlier in the same film «١٠» read as a Latin I and
a Latin O. Nothing was missing. **The glyph coverage check passed** - every character existed in the declared face,
`gates/glyph_gate.py` proved it, 903 cmap entries across the three weights - and the numeral was still unreadable.

The cause was the shape, not the coverage: Noto Kufi Arabic draws U+0660 as a closed solid square. At caption size that
is the traditional dot and it reads correctly; at 104 px it has no numeral shape left.

1. **Display numerals use the display-numeral face.** The rule is not "avoid this font". The rule is that a face is
   chosen for a zero that reads as a zero at the final pixel size the film will use, checked by rendering ٠١٢٣٤٥٦٧٨٩ at
   that size before the face is adopted.
2. **A closed solid zero disqualifies a face at display size.** Round, diamond and open shapes read as numerals; a
   filled square does not, whatever its coverage says.
3. **Coverage and legibility are two different checks, and a film needs both.** A glyph gate answers "does this
   character exist in a face I declared". It cannot answer "is this character the right shape at this size", and it
   says so in its own output rather than implying otherwise. The second question is answered by looking at the
   rendered string, which is what caught this.
4. **The boundary is the size, not the element.** Display numerals - the number that IS the message - take the display
   face. Every number at text size takes the text face, because at text size a square zero reads in context and is the
   same numeral the captions have been showing all film, and at display size it stops being a numeral at all. Film 3:
   the two 104 px numbers and the closing readout are in IBM Plex Sans Arabic 700; the 64 px badge, the year, the 497
   and the axis value are in Noto Kufi. The badge was moved to the display face and put back - at 64 px a badge matching
   the display face matched nothing else on screen, while a badge matching the captions looked like part of the film.
   A second lesson from the same badge: a lone Arabic-Indic zero has no numeral shape in any face. Two zeros and a bar
   make a number; one zero is a dot in the display face and a square in the text face, at every size. A number that has
   to stand alone needs context - a neighbour, a bar, a unit - and no face supplies it.

### Two failure modes the next film will meet (locked 2026-12-21)

Neither is hypothetical; the first is what film 3 actually hit, and both are cheap to check before a face is adopted.

1. **The zero is a size-dependent choice.** The same square zero was invisible in this film's captions at 38 px, where it
   reads as the traditional dot, and fatal in the readout at 104 px, where it reads as a box. A face that is right for
   caption type is therefore not thereby right for display type, and the check belongs at the size the numeral is
   actually drawn, not at the size the family was chosen at. Render ٠١٢٣٤٥٦٧٨٩ at every size the film uses and look at
   each one.
2. **The numeral face may not cover every character the numerals need.** A display-numeral face is often a subset: the
   Plex file used here carries the Arabic-Indic digits and not the Latin ones, so a numeral like «−0.15» falls back to
   the text face character by character, and one numeral is then drawn in two faces at once. Before adopting a face,
   list every character the numerals actually use - Arabic-Indic digits, the percent sign, the thousands separator, the
   minus, any Latin digit a mixed string needs - and confirm the face carries all of them, or decide deliberately that
   the fallback is acceptable and say which characters take it.


## A numeral face is a density decision (locked 2026-12-21)

Changing the numeral face cost film 3 density, and the cost was measured rather than argued:

| build | moving frames/s at 1.00 | at 1.70 | static |
| --- | --- | --- | --- |
| before the face change | 1.50 | 1.02 | 85.0% |
| after the face change | 1.38 | 0.96 | 86.2% |
| after the motion work | 1.63 | 0.97 | 83.7% |

The reference the gate scores against is 1.42/s at 1.00 and 0.86/s at 1.70.

1. **A lighter face moves fewer pixels.** Plex's strokes are thinner than Kufi Black's, so a rolling counter changes
   less of the frame per tick and more of those frames fall under the gate's per-frame difference threshold. About
   0.12 moving frames a second, on this film, for this reason.
2. **The bar is the reference's own number, at every threshold the declaration records.** `gates/visual_density.json`
   carries both 1.00 and 1.70 with the reference scored at each, so a film is held to the same numbers the approved
   film was, and a stricter threshold cannot be used to fail work the reference itself would fail. It is not licence
   to report only the threshold that passes: film 3 failed 1.00 at 1.38 and that was a breach, not a margin note.
3. **Budget the motion; never lower the threshold.** The 1.38 was recovered by giving three beats real motion from
   their own ideas - the studies taking their places behind the citation in beat 17, the field gathering into one line
   under the number in beat 20, and the 98,000 counter landing inside the beat whose caption names it - and by nothing
   else. No threshold moved and no gate was exempted.
4. **A move that repeats to fill time is not motion.** The grid in beats 19-20 was swept by a sine wave: every cell
   moved, every frame, for no reason but that the beat needed movement. It was replaced, not retuned. If the reason
   cannot be said in one line, the move is decoration.

### The measurements behind it, film 3, 2026-12-21

| what | film 3 |
| --- | --- |
| beats / shots | 39 |
| motions in the plan | 86 |
| sound cues | 88 |
| moving frames at 1.00 | 1.63/s of 719 sampled (reference 1.42) |
| longest held picture | 2.60 s (reference 4.20 s) |
| beats that had to be given motion | 3 - beat 17, beat 20, and the closing beat |

What the three looked like before they were fixed, because each is a shape a later film will repeat:

- **beat 17** brightened its grid from 0.18 to 0.55 over 2.6 s. Every cell changed, slowly, evenly, and the beat read
  as a held picture because nothing on it moved. A gradual opacity ramp is not motion.
- **beats 19-20** swept the same grid with a sine wave. Every cell moved every frame, which satisfied the measurement
  and meant nothing: it is a loop, and a loop is how a film fills time it has not earned.
- **the closing beat** held the mark and the number from the first frame to the last. Sequencing the two arrivals -
  the check lands, then the readout rises into place - gave the beat an order instead of a hold.

`docs/MOTION_DEVICES.md` owns what the devices are; this clause owns what a device has to earn. The test is one line:
if the move cannot be stated as something the beat is arguing, it is decoration, whatever the density reads.


## Arabic captions need three checks a Latin caption never does (locked 2026-12-21)

`gates/caption_line_gate.py` measures the first question - does the caption fit its band on one line, in its own face at
its own size - and these are the three it cannot see:

1. **A line breaks on a word boundary, never inside one.** Arabic letters join; a break inside a word does not look like
   a wrap, it looks like two words or a broken glyph run. The break opportunity is the space and nothing else: neither a
   kashida (U+0640) nor a zero-width non-joiner creates one, so a caption being fitted loses words to a second line or
   loses a word, and never gains a break.
2. **Punctuation sits at the logical end of the line, which is the visual left.** The full stop, comma and question mark
   of an Arabic sentence belong on the left of its last line. A mark at the visual right of a line is a leading mark and
   reads as a mistake. Brackets and quotes mirror: the opening mark is on the right.
3. **A Latin run inside an Arabic line is isolated.** Names the script keeps in Latin - BBC, JEP, Microsoft Canada,
   Psychological Bulletin - are embedded in right-to-left text, and without isolation the bidi algorithm reorders the
   punctuation and any digits that touch them. The run is wrapped (dir="ltr", or U+2066 ... U+2069), and the caption
   order gate checks the rendered order, not the source string.

## Kashida is measured, not felt (locked 2026-12-21)

Kashida is the only legal way to widen an Arabic word - letter-spacing disconnects the letters - and how much it widens
is a number, measured in Noto Kufi Arabic Black on 2026-12-21 on the word «انتباه»:

| size | width at k=0 | per kashida | width at k=20 |
| --- | --- | --- | --- |
| 38 px (caption) | 96.6 px | 6.7 px | 228.1 px |
| 86 px | 236 px | 14.9 px | 533 px |
| 104 px (display) | 285.4 px | 18.3 px | 645.1 px |

One kashida is about 0.17 em at every size, so a word's width is predictable before it is drawn.

1. **Only between letters that connect forward.** Not after ا د ذ ر ز و ة ء.
2. **Up to about k=8-10 a word still reads as a stretched word.** At k=12 it reads as stretched. From k=16 the word is
   a bar: the strip rendered at 86 px is unreadable as a word by k=16 and is a picture by k=20. Stretching past about
   ten kashidas is a texture decision, not a type decision, and should be made deliberately.
3. **A kashida is not a break opportunity.** It does not license a line break and it does not count as a space for the
   caption line gate.
