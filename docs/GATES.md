# Gates

Every gate is a program that exits non-zero when the film breaks a rule, and prints which beat, which element and which
pixel. No gate passes by skipping: a condition that cannot be checked prints a named `SKIP` line with its reason.

One command runs the whole set:

```bash
python3 engine/build.py fixtures/two_beats            # build the subject first
python3 gates/run_all.py                              # the fast set, no browser, no render
python3 gates/run_all.py --heavy                      # adds the gates that need Chrome and the layout
python3 gates/run_all.py --project projects/mesh3arf_reel_achird   # measure the live film
python3 gates/run_all.py --only keyword_gate.py rail_gate.py
python3 gates/preflight.py --project projects/reel_ref_clone   # every gate, on a real film
```

`run_all.py` prints one line per gate and a summary, and exits non-zero if any gate failed.

## What the gates measure

A gate takes one project directory: `--project <dir>`, else `$MG_PROJECT`, else the fixture. `gates/_project.py` owns
that rule, so every gate is pointed at a real project and none of them hardcode a film's name.

The default subject is `fixtures/two_beats`: two beats, two seconds each, with its own assets, approved strings, cue
map, declared inversion and a real raster subject. It exists so CI always has something real to measure, and so a gate
cannot go green by having nothing to look at. `engine/build.py <project>` builds any project end to end in the same
order the film uses: cue map, audio timeline and mix, then the compositions.

## The fast set (every push and pull request)

| gate | what it proves | how it fails |
|---|---|---|
| `assets_gate.py` | every asset is registered, present, at the size the registry says, above the resolution floor, and not upscaled | names the asset and the measured size |
| `manifest_gate.py` | every file in `assets/` has a row in `assets/SOURCES.md` with a source, a licence and a native size; and every row names a real file | lists the unrecorded files and the phantom rows |
| `codedraw_gate.py` | no beat substitutes drawn shapes for real imagery | names the element that draws its own art |
| `strings_gate.py` | every on-screen Arabic string was reviewed | lists each unreviewed string with its beat |
| `keyword_gate.py` | each beat has exactly one accent keyword | names the beat with none, or with more than one |
| `inversion_gate.py` | a declared chapter inversion really inverts the ground, and nothing inverts undeclared | names the beat |
| `timing_gate.py` | every beat starts on its word, at the project's fps | prints the beat's audio time, expected time and frame delta |
| `defects_gate.py` | every defect in `docs/defects/register.json` is closed, its guard still exists, and `docs/DEFECTS.md` matches the register | names the open row, the missing guard file, or the drift |
| `encode_gate.py` | `tools/encode_film.py` still pins yuv420p / High and probes its output, and nothing else in the pipeline starts a video encoder | names the file that can encode |
| `icon_gate.py` | every inline icon is a vendored file, matched by shape, and every shape has the geometry it needs to draw | names the icon that was drawn by hand or cannot draw |
| `library_gate.py` | every component kind in the film is in `library/registry.json` or declared new in `gates/motion.json` | names the kind that was invented in a corner |
| `trigger_gate.py` | nothing animates between a beat's start and its declared trigger | names the beat and the first frame that moved |
| `phrase_gate.py` | a meter moves across the whole phrase it belongs to, not at its end | names the beat and how many distinct states it measured |
| `sfx_gate.py` | every declared cue carries its event, source and licence, and sits clear of the head, the tail and its neighbours; and the delivered film's audio is the mix, not the voice | names the cue and the field, or the film that ships something other than its mix |
| `motion_cue_gate.py` | every declared motion has its cue and every cue its motion, in both directions | names the motion with no cue, or the cue with no motion |
| `cue_family_gate.py` | a cue's family is the one the motion table names for its motion type | names the motion, the family it used and the family the table names |
| `cue_offset_gate.py` | each cue starts inside its family's window, and its level on its own stem is the table's | prints the offset in ms against the window, or the level against the table |
| `palette_gate.py` | the film's palette reproduces from `sha256(slug:version)` and is not the last film's (over 30% shared fails) | names the field that did not reproduce, or the film it repeats |
| `variety_gate.py` | no sample over three cues, no family over 40% of the cues, and eight seconds between two uses of one sample | names the sample, the count and the gap |
| `sync_gate.py` | each cue's own measured onset lands inside its family's window, within two frames | prints the cue, its onset and the window it missed |
| `ingest_gate.py` | every file in the repo library has a registry row with its sha256, and every external library is recorded in `sound/manifest.json` | names the unsigned file, the stale hash or the phantom row |
| `loudness_gate.py` | the delivered file measures -15..-13 LUFS and at most -1 dBTP on `ebur128` | prints the measured integrated loudness and true peak |

## The heavy set (manual dispatch and tags)

| gate | what it proves | how it fails |
|---|---|---|
| `centering_gate.py` | samples five moments per beat in Chrome, measures the ink box of every text block, and checks the safe area, pairwise overlap, and clipping by any ancestor with non-visible overflow | prints the beat, the element, the edge and the pixel overflow |
| `presence_gate.py` | measures each beat 70% in: the content's width share, its height share, its optical centre and its block count. Measures the encoded master when the project has `out/master.mp4`, otherwise Chrome snapshots, and says which | prints the beat and the measured value against the rule |
| `subject_gate.py` | every beat shows a raster asset covering at least 15% of the frame, drawn no larger than its native size | names the beat with no subject, or the asset drawn above native |
| `camera_gate.py` | every beat declares a non-zero camera transform | names the beat that only fades |
| `loudness_gate.py` | measures the audio of the delivered film: mean within 1.5 dB of the reference film's -13.8 dB, peak at or under -1.0 dB | prints the measured mean, the distance from the reference and the peak |

## Why the split

The fast set reads files only, so it runs in seconds on every push and catches the mistakes that are cheap to make: an
unrecorded asset, a second accent word, a rail that prints the wrong number. The heavy set needs a browser, so it runs
where that is affordable and it is the one that measures layout and pixels.

## What replaced `sound_gate.py`

`sound_gate.py` was deleted on 2026-12-11. It required a fixed nine-family cue vocabulary and a library manifest the
repo never contained, which is the opposite of the owner's rule: no canonical cue set, no base layer, every film picks
its own sounds and records the source and licence. `gates/sfx_gate.py` enforces the declaration, and the row is in
`docs/defects/register.json` as the reason the guard changed.

## Current state

On the fixture, `python3 gates/run_all.py --heavy` is 13 green. On the live film the fast set is red where the film is
not finished: `strings_gate` holds the beats whose copy is unreviewed and `keyword_gate` names the beats whose line has
no accent word yet, and the heavy gates are red on every beat that is still type-only. A red gate is the work list.

## Known limitation: the renderer lint and layout-property tweens

`hyperframes render --strict` runs its own lint (`gsap_non_transform_motion`) and **refuses to render** a composition
whose tweens animate `left`, `top`, `width` or `height`. Layout properties snap to integer device pixels, so slow
motion and ease-out tails stutter under the seek-by-frame capture engine.

The v3 carrier design animates exactly those properties, because a carrier has to change its box (a card that becomes
a window changes width and height, not just scale). So this film renders without `--strict`.

This is a recorded gap, not a fix. The gate that covers the same class of defect is **`seek-purity`** (`gates/seek_gate.py`):
it renders sampled frames of every scene twice, ascending and descending, and fails when a frame depends on the order
it was reached in. A stutter or a stale state from a layout-property tween shows up there as a pixel difference. Any
scene that fails `seek-purity` must be fixed by moving the tween onto transforms, not by dropping `--strict`.

Next step for the engine: give carriers a transform-only path (scale a wrapper and re-lay out the contents once), so
`--strict` can be turned back on.

## Two gates added 2026-12-09 (warning-level until the system sheet lands)

Both are warning-only on purpose: the tokens they measure against are still the film's own rows, so a miss is
information, not yet a defect. `--strict` makes either one fail the build.

- **`grid_gate.py`** (with `grid_measure.mjs`). Reads real boxes out of the rendered DOM at 70% of each beat and asks
  whether every placed block sits on the column grid (both edges within 1px of a column boundary) and the baseline,
  and whether every text box's size is a token from `style.json`'s type scale. It measures placed blocks only (an
  element with an id, not a full-bleed ground): text flows inside its block, and a ground is not a placement.
  Current reading: 41 of 99 blocks on the grid, 55 off; 16 text boxes at 88px against tokens of 44/60/132.
- **`empty_region.py`**. Runs the rule `style.json` has always carried (`checks.empty_region`: at most 60% of columns
  without content, at most a 96px dead strip at either edge) on the rendered master, one frame at 70% of each beat,
  ground colour taken from the frame. It honours a beat's `empty_region_ok` waiver and reports how many beats are over
  the rule with and without one. Current reading: 11 of 16 beats over the strip limit, all waived until now.

The strip number needs a decision, not a fix: on every beat the dead strip measures 96-103px, which is the film's own
safe margin. So the rule as written says content must reach the frame edge, which contradicts a 96px margin. Either
the margin or the limit has to move; the system sheet should settle it.

## Rule changes, and why

A gate that measures the wrong policy is worse than no gate: it goes green on the film it was written for and red on
the film the owner actually asked for. So every change to a rule is recorded here with the reason, and the reason is
the owner's decision, not a preference of whoever was passing through.

**`subject_gate.py` — was: every beat needs a raster asset covering 15% of the frame.**
Now: only a beat that declares a real raster subject (`SCREENSHOT`, `PRODUCT`, `PHOTO` in its `subjects`) must show it,
at the same 15%. A beat whose subjects are all `DESIGNED` is exempt and the gate prints it as exempt.
Reason: the owner's smart image decision (11 Dec 2026, `docs/SOURCING.md`) makes design the default and a real image
the exception for the thing itself. The old rule was the blanket policy written as code, so it failed every designed
film by design. A vendored brand mark is still checked - by `icon_gate.py`, which is where a drawn logo is caught.

**`assets_gate.py` — was: an empty registry always fails ("a pass over nothing is not a pass").**
Now: an empty registry passes, with a named line, when the project's `config.json` declares no raster subject; it
still fails if the film does declare a captured page or a product shot and registers nothing.
Reason: same decision. Zero rasters is the honest state of a designed film and a lie for a film that shows pages, so
the gate now reads which film it is looking at instead of assuming one. `tools/registry.py` writes the registry from
the files that are actually there, so the numbers are measured rather than kept by hand.

**`strings_gate.py` — was: one flat approved list.**
Now: two states in `content/strings.json` - `approved` (signed off for publishing) and `experiment` (ran in a film the
owner has seen, but not signed off). Both are reviewed; the gate prints how many are only experimental, and refuses
anything in neither.
Reason: the owner asked for exactly that distinction. A flat list could not say whether a line had been cleared for
publishing, and clearing it by omission is how an unreviewed string ships.

**`timing_gate.py` — no rule change.**
The rule is unchanged; what changed is that the `mk.py` route now writes `build/timeline.json` and
`content/acts.json` itself, so the gate can measure a film that was never built by `engine/build.py`. A film that
declares no timeline is still a film that cannot be checked.

## What an `mk.py` film has to declare

A project that generates its own `film.html` writes these next to it, in the same run (`write_config` and
`write_declarations` in those projects):

| file | who reads it |
|---|---|
| `config.json` | `tools/sourcing.py` - one scene per beat with its subjects and the image decision for each |
| `scenes/beat_N.html` | `strings_gate.py`, `assets_gate.py`, `subject_gate.py` - the copy and the assets in use |
| `build/timeline.json` | `timing_gate.py` - `fps`, `starts`, `durs`, `lead` |
| `content/acts.json` | `timing_gate.py` - one act per beat, the same count as the timeline |
| `content/strings.json` | `strings_gate.py` - `approved` and `experiment` |
| `assets/registry.json` | `assets_gate.py` - written by `tools/registry.py`, measured from the files |

## 2026-12-12: an unsourced pick is a gate failure, and the strip is not chrome

Two rules changed, both on the owner's word, both recorded here so neither reads as a rogue edit.

**A subject the owner asked for but nobody has yet fails the build.** The owner's decision (12 Dec 2026): «هو بيختار
إيه اللي يدخل، وأنا اللي أضمن إن الأصل من المصدر الرسمي والرخصة سليمة.» So `tools/sourcing.py` now refuses a
subject whose `status` is `requested`: a pick is a promise to the viewer, and a promise with no file behind it is a
designed placeholder wearing a real image's clothes. The build clears when `apply_choice.py --sourced` writes the
file, source, licence and date. The library adds a second check of the same kind: 2 MB per asset, images only, a
record with sha256 for every file.

**The top strip is identity, never browser chrome.** The owner chose option أ (12 Dec 2026): the handle in the
channel's font with a short accent dash, and the dash takes each film's own `--accent`, «متتثبتش على الأخضر». The
engine hides `#dots` outright, and `film12.html` is the only place the strip is defined. Why it is a gate-level rule
and not a taste: three dots read as "this is a screenshot of a browser", which is the one thing the frame must never
say. The full statement lives in `docs/STYLE_LOCK.md`.
## 2026-12-12: the delivery review, and 60 fps measured instead of reported

Two steps join the gates. Neither replaces a gate: they catch what a gate cannot.

**A second pair of eyes on the finished file.** The film is opened cold and asked one question: what are the first three
things you would fix? Not a design review - a finishing review. Its answers are recorded in `projects/<name>/REVIEW.md`
with timecodes, next to the film, and quoted in the report that delivers it. The reason is in the record: the shopping
film passed 22 green gates and still had a headline crossing into a card and a grey line on black. The gates measure the
rules we wrote; the reviewer measures the film.

**60 fps is a measurement, not a metadata field.** `gates/motion_rate_gate.py` decodes the delivered mp4 and asks whether
the picture is new on every consecutive frame in the band where the film moves. A clip authored at 24 and saved into a
60 fps container reports `60/1` to ffprobe, passes every codec gate, and stutters in the hand. Measured on the shopping
film: 57.8 pictures a second (pass); the same film re-timed to 24 and held in 60: 36.5 (fail), with ffprobe still
reporting 60/1.


## 2026-12-12: no progress bar, measured on the frames

The owner stopped the shopping film with «كلو تمام بس شريط التقدم الي ف كل المشاهد م عايزو». He was looking at the
accent rule that crossed every object: a 4 px flat bar whose length grew from 184 px to 800 px through the first beat.
On a screen that is a progress bar, whatever the file calls it. The answer is not a restyle: the device is removed
from the films and from the template, and `gates/no_progress_gate.py` keeps it out.

**What it measures.** The delivered mp4, sampled at 10 frames a second, beat by beat from `build/timeline.json`. A bar
is a flat run of one colour standing at least 15 away from the colour above and below it (a band that is merely the
blend of its two neighbours is a surface transition, not a bar), 2-8 px tall, at least 120 px long. It is a progress
device when it is present in at least half the beat's samples and its length grows by at least 30% **monotonically**
— on 70% or more of the samples it appears in. The monotone clause is the discriminator: the caption's current-word
mark is thin and its length changes, but it jumps from word to word, so it is not this device. A row of separate
segments is never joined into one bar for the same reason.

**Proved both ways.** The shopping film with the rail (`shopping3_v3_60fps.mp4`): **fail**, 5 bars, the worst at y=1256
growing 127 px to 814 px, 94% of its steps going up. The same film without it (`shopping3_v4_60fps.mp4`): **pass**, no
bar grows past 1.05x. `fixtures/negative/progress_rail/rail.mp4` is a rendered clip with nothing in it but a growing
bar, and the workflow fails the build if this gate ever passes it.

**The template side.** A film whose html still declares the device (`id="chapter"`, `chapter-rule`, or a `progress`
class) fails before anything is rendered. `gates/rail_gate.py` — which required a numbered rail in every beat and
would have argued for the opposite — is deleted, `docs/MOTION_DEVICES.md` retires D04, and the fixture's two beats no
longer carry it.


## 2026-12-12: the sound follows the motion, and the table is the only source of it

The owner on the v4 sound: «الSFX م ماشي مع الصوت ولا الحركات... عايز نظام SFX بيمشي مع كل حركة ليها علاقة بالفيديو،
مش عشوائي. حرفيا كل حركة لها SFX والSFX متماشي مع الحركات بالميلي سلك». The measurement he was reacting to says the
problem is not amount or sharpness: the reference reel runs 2.96 sounds a second, the film ran 3.67, and it still felt
unrelated. What was wrong is which sound sat on which motion.

**`sound/motion_sound.json` is the table.** Eight motion types, six sound families, and for each type: the family it may
take, the offset window in milliseconds, the layer count, and a cue target in dBFS before mix-bus and delivery
normalization. A film declares what its elements are (`build/motions.json`); `engine/motion_sound.py` turns each declaration into
the cue the table names and nothing else. A hand-picked cue cannot get into a film any more: `projects/shopping3/sound/
gen.py` no longer contains a sound for any element, only the motion type each element is.

**The four gates, each proved on a real negative:**

| gate | what it holds | its negative |
|---|---|---|
| `motion_cue_gate.py` | every declared motion has exactly the layers the table names; no cue sits on no motion; silent motions are counted and printed | `fixtures/negative/cue_missing` - a motion with no sound |
| `cue_family_gate.py` | the family is the one the table names for that motion type | `fixtures/negative/cue_family` - an appear voiced with a tick |
| `cue_offset_gate.py` | the offset sits inside the table window, and the actual mixer log matches the plan | `fixtures/negative/cue_offset` - a swish 400 ms late |
| ~~`cue_order_gate.py`~~ | withdrawn the same day: it failed a family serving two different motion types in a row. The owner rejected it - «لي ممنوع نفس العائلة تخدم نوعين حركة مختلفين؟ شوف الفيديو جزء جزء وابني القاعدة على أساسه» - and he was right: the rule came from me, not from the reel. `docs/SFX_MATRIX.md` is what replaced it. | - |

**Actual mix.** `build/mix-events.json` records each mixed cue and its motion ID, time and engine kind, including
repeated layers. The comparison uses multiplicities, so an extra or missing copy fails. A missing WAV or event log
stands down and does not count toward coverage. CI generates both without rendering video. A current MP4, when
present, is compared with the normalized `mix.wav` for decoded-audio duration and RMS; an old or missing delivery
is reported separately as not measured. The first caption and caption cues within 50 ms of a non-caption cue are
recorded as suppressed in the plan. The mixer never moves cues, and the six-frame floor still applies between
unrelated events.

**Silence is declared.** A camera push (the object growing 100% to 102% inside its beat) is a motion with family
`null`; the gates count it and the report names it, so "silent" is a decision that shows up rather than a gap.


## 2026-12-12 (later): the table is what the reel measured

The clustering in `docs/SFX_MATRIX.md` settled the table. Every one of the reel's 72 motion events got a +-300 ms audio
window and six measured features; k-means grouped them into five families, and the matrix says no motion type has a
dominant family (best 44%, appears 5%). So `sound/motion_sound.json` records every type as **undetermined**, the film
names the family for each motion, and the gates check the name is one the reel measured.

**The level is measured on each cue's own stem.** `engine/sfx.py` now writes `build/sfx.wav` and the film's `gen.py`
writes one rendered stem per cue (`build/stems/cue_NN.wav`). `cue_offset_gate.py` reads the peak of each of those files
and requires it within 1.5 dB of the table's absolute value. Cues 50 ms apart used to share a measurement window, and
the voice used to sit on top of the measurement; neither can reach this number. Measured on the shopping film: 25 cues,
worst miss 0.00 dB.


## 2026-12-14: the delivered file is the thing that ships, so the delivered file is what is measured

The owner caught this one in the shipped film, not in the plan: «الفيلم المسلَّم هيتشال ويتسلّم بدله». Three things
followed.

**`sfx_gate.py` opens the film now.** It passed a delivery whose audio was the voice alone, because it read
`sound/cues.json` and never decoded anything. It still checks the declaration (six fields, the clean head and tail,
the six-frame floor, the two-kind rule), and then it decodes ten seconds of the delivered mp4 and compares them with
`sound/master.wav`: a peak difference over 0.08 fails, and so does a mix that is the bare voice. Proved on the film
that shipped voice-only: peak difference 0.266.

**`loudness_gate.py` is new.** The reference film reads mean -13.8 dB and peak -1.0 dB on volumedetect. A delivery has
to sit within 1.5 dB of that mean with its peak at or under -1.0. The old film read -20.5 dB, 6.7 dB under the
reference, which is the half-volume playback the owner heard. The pilot passes at mean -14.0 and peak -1.2, and CI
builds a copy of it 8 dB down and requires the gate to refuse that copy, so the gate is proved both ways on the proof
film itself.

The pilot's own audio moved with it. `make.py` normalised pink noise to -14 LUFS integrated, and the same noise reads
-16.4 dB mean on volumedetect, so the proof film failed the gate it exists to prove. It is normalised on the gate's
meter now: mean -13.8, with the limiter at -1.5 dBFS so the AAC overshoot still lands under the -1.0 ceiling.

**`word_shot_sync_gate.py` names the direction.** The owner's demand: «البوابة لازم ترفضه وتطلّع الإزاحة في الاتجاه الصح
(+250 مش −250)». A failure now searches the band over 600 ms either side and prints the signed offset it found
(`+240 ms late`, `-260 ms early`), instead of only saying that nothing changed inside the tolerance. The controlled
case is `fixtures/negative/caption_delay/make_delay.py`: the golden pilot with every caption line moved and the
declaration left on the words, so the film is late and the declaration is right. Built at +250 ms, all three lines
read +240 ms late (the band is sampled at 50 fps, so the grid is 20 ms). Built at -250 ms, all three read -260 ms
early. The pilot and the delivered film both still pass, and CI runs both directions.

The caption floor moved from 0.25 to 0.50 for the same reason: the delayed pilot slipped one line through on a 0.35
background change that happened to fall inside the tolerance window. The reference film's 199 caption changes read
0.58 at p10 and 0.90 at the median, so 0.50 still sits under its quietest real swap and six times its background.

**CI may not depend on a file under `projects/*`.** The repo carries improvements, not films: a project's voice, its
media and its renders stay out of git, so the steps that rebuild a project's mix or run its `mk.py` used to die on a
fresh checkout for want of a file that was never going to be there. A project now declares the sources it needs and
git cannot carry in `sources.json` beside its config (`projects/shopping3/sources.json` is `{"sources": ["voice.wav"]}`),
`tools/project_sources.py` answers whether they are here, and every step that builds a project skips a project whose
sources are missing and records it as **skipped: missing source**. Nothing is reported as a pass that was not measured,
and nothing fails because a film is not in the repo. The golden pilot is the only contract that can fail the run.

**A gate that cannot run on a checkout is not a gate.** Three of them were in exactly that state:
`motion_cue_gate`, `cue_family_gate` and `cue_offset_gate` read `build/motions.json`, the per-cue stems,
`build/mix-events.json` and `build/mix.wav`, all of which are build output and never committed, so on a fresh checkout
they measured nothing anywhere and the coverage run failed saying so. `fixtures/motion_sound/make_mix.py` builds those
files out of the engine and the sound table alone: seven motions over eight seconds, no project, no voice, no picture,
per-cue stems corrected to the table's dBFS (worst miss 0.00 dB). The three gates run on it in CI, and the same
fixture with one cue moved 400 ms past its family's window has to be refused - `+520 ms from its motion, the table
allows +120..+250 ms` - so the gates are proved both ways on a film that exists on every run.

**The project is recorded, the pilot fails.** `preflight` used to make a verdict on `projects/*` fatal for two gates
only; the rule now covers every gate and every project, because the repo carries improvements and not films. A project's
failure is printed and written to the job summary as **FAIL (recorded)**, and the run stays green. The golden pilot is
the only subject whose verdict can fail the build.

**The no-progress negative was drawing its bar in the wrong place.** `fixtures/negative/progress_rail/rail.mp4` put its
growing bar at y=1500, inside the caption band the gate deliberately ignores (caption type grows word by word and
reading that as a progress bar would be the gate punishing something natural). So the "negative" proved nothing and CI
was red for it. The bar is at y=700 now and the gate refuses it again: a 4 px bar growing 140 px to 988 px through the
beat, 100% of its steps going up.

`needed_by` in a project's `sources.json` says which build step needs which source: shopping3 needs `voice.wav` to
rebuild its mix, and does not need it to rebuild `film.html` from the timing file that is committed. So the mix step
skips and records, and the reproducibility check still runs.
