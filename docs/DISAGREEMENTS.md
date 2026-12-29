# Where the repo disagrees with itself

Recorded 2026-12-28 from a duplication pass. Nothing here is reconciled: six constants in the main engine are not
a tidy-up, and a caption that has been approved on delivered films is not a place to move a number by thirteen
pixels because two files disagree.

**The shape of every one of these is the same.** Two files, each internally consistent, each obeyed by a different
part of the pipeline, and nothing in the repo that can compare them. The precedence rule that exists
(`projects/starter/style.json` outranks a doc) only outranks a *doc*, and `style.tokens.json` is not a doc, so the
rule resolves none of them.

## 1. Hard cuts: three files forbid them, and the delivered films are not the judge

- `projects/starter/style.json` → `transitions.default.no_hard_cuts: true`, with
  `measured_reference.cuts_in_86s: 0`.
- `docs/STYLE_LOCK.md` §2 is headed "Transitions: continuity, never a cut".
- `AGENTS.md` says "never a cut (STYLE_LOCK 2)".

So the file that declares itself the winner, the doc it defers to and the agent guide all agree: no cuts. What I
could **not** confirm in this checkout: the 23 December amendment to §2 that would allow them, and the delivered
film with 11 cuts. `git log docs/STYLE_LOCK.md` shows no entry after 2026-12-21, and a frame-difference scan of
`projects/brainrot/out/wa_tg_brainrot.mp4` (4320 frames) finds no single-frame change above 25% of the frame.

That is why the boolean is still `true`. Flipping it while §2 still reads "never a cut" would create a seventh
disagreement instead of closing the first. What is needed is the amendment itself, with its date and its reason,
then the value and the reason changed together in `style.json` pointing at that section by number.

## 2. The caption: exemption and placement are keyed to different constants

- **Exemption:** `gates/safe_area_gate.py` skips a text box when `abs(y - 1385) <= 12`, reading
  `style.tokens.json` → `caption.y` with `caption.approvedOutsideBox`.
- **Placement in the delivered film:** measured on a delivered frame, the caption pill's top edge is at **y 1372**
  (three frames of `projects/brainrot/out/wa_tg_brainrot.mp4`, edge at 1372 in all three), which is
  `projects/starter/style.json` → `layout.caption_pill.top_px` (source: "measured on every beat of the approved
  film").
- **Placement in the starter build path:** `engine/hfbuild.py` emits `--caption-top` from the project style's
  **top-level** `caption.top_px`, defaulting to 270. No starter project has that key, so a film built from the
  starter lands its caption at 270 px, which is neither 1372 nor 1385.

So the two numbers are not the same kind of coordinate: 1372 is the top of a 97 px pill, and 1385 is a value the
gate compares a box's `y` against with a ±12 window. They are 13 px apart, which is exactly the window's edge:
a pill at 1372 is one pixel outside the exemption. Nothing in the repo says which one the gate is measuring.

## 3. Loudness: the file says -16, the gate carries -14

- `projects/starter/style.json` → `voiceover.master_lufs: -16` (and a reference measurement of -16.81).
- `gates/loudness_gate.py` → `TARGET_I = (-15.0, -13.0)`, i.e. -14 LUFS with 1 LU either side, from the sound
  identity report (the platform normalisation target).
- Delivered films measure about -14.6, and the gate passes them.

The gate does not read the file. Two numbers, two sources, one of them enforced.

## 4. Two type scales that share no numbers

- `style.tokens.json` → `text.sizes: [56, 64, 96, 140]`, `minSize: 44`.
- `projects/starter/style.json` → `type_scale`: headline 85, caption 45, mono 30, handle 44.

Not one value in common. Which scale a build uses depends on which path it takes, and neither file mentions the
other.

## 5. The identity strip: 100-108 px of reality against a 96 px constant

`style.tokens.json` → `safe.handleGap: 96`, which describes the band the channel's own strip occupies above the
content box. The strip in the delivered films sits 100 to 108 px above the safe top. The constant that exists to
describe that gap is 4 to 12 px short of what the films do.

## 6. Canvas and fps: they agree, and that is worth recording

`style.tokens.json` → `canvas` and `projects/starter/style.json` → `frame` are both 1080x1920 at 60 fps. This one
is listed because a record of disagreements that only lists failures cannot tell a reader whether the pair was
ever compared.

## Not a disagreement: an absence, in the stickman repo

The film repo has no safe-area constant at all. Its captions sit at y 1705 and every gate passes, because there is
no number to violate. A missing bound and a contradicted bound fail the same way, which is why it belongs in this
record.

## What would actually close these

One authority per number, and the other file **deriving from it or deferring to it by name**, not cross-referencing
it: two files pointing at each other with no winner is the state described above. Where the two sources were
produced differently, the one measured against delivered films wins over the one that reasoned about the outside
world, and the loser says so in its own text.

## The family these belong to: a number that is right for reasons nothing records

The six above are disagreements between files. There is a second pattern underneath them, and it is the one worth
naming because each of these constants was **correct when it was written**:

- `style.tokens.json`'s `caption.y: 1385` was the caption text's **ink top** as the gate measures it, not the pill's
  position: the pill sits at 1372 and its ink starts about 13 px inside. Right while the pill's height and the
  caption's type metrics held; it would have drifted silently the moment either changed, and the gate would have
  gone on passing films whose caption had moved.
- `style.json`'s `master_lufs: -16` was the master target until 2026-12-12, when the owner moved it to -14. Right for
  nine days after it stopped being the target, because nothing in the file recorded when it was set or by what.
- `transitions.default.no_hard_cuts: true` was the rule until 2026-12-23, when the lock changed. Right for five days
  after the delivered film started cutting, because the change landed on a branch that never reached main.

The shared shape is not "a number that is wrong". It is **a number that is right for reasons nothing records**: a
derived quantity written down as an absolute, a target with no date, a rule with no pointer to its amendment. Every
one of them passes its own check until the thing it was derived from moves, and then it keeps passing.

What prevents it, and what these fixes did:
- derive from the source of truth rather than restating it (`caption.y` became the pill's box plus a margin);
- date the value and name the revisit condition (`checked`, `revisit`, `master_lufs_reason`);
- keep the superseded value with a note rather than deleting it, so the change is visible in the file
  (`master_lufs_superseded`, `cuts_in_86s_note`);
- and make a missing input an error instead of a default (`--caption-top` with no pill now raises instead of
  emitting 270).

## The same family, fourth shape: a measure of quantity standing in for a measure of share

Recorded 2026-12-29 from the duplication pass. Not fixed: these are written down so the next person does not have to
rediscover them, and the first one needs a measurement against a rendered film before any constant moves.

**1. `gates/boundary_gate.py` decides "an entrance happened" from the mean absolute per-pixel difference between
consecutive frames over a window at each clip boundary, and requires a peak of at least 3 grey levels. The denominator
is the whole 1080x1920 frame.** Measured on a rendered frame of this style, the entire stick figure is 10,680 ink
pixels, **0.52% of the frame**, at 237 grey levels of contrast. If the whole figure appeared at once the mean frame
difference would be **1.22** against a threshold of 3, so a scene whose entrance *is* the figure appearing on empty
paper scores no entrance at all. To reach 3 an entrance would need about 2.4x the figure's area to change at once: a
background swap, a second figure, a full-width prop or a camera move. For scale, two frames of the same film five
seconds apart measure 15.83, and two frames of a walking figure an eighth of a second apart measure 1.17 to 1.35 - the
threshold sits almost exactly where a stick figure's own entrance sits.

The fix, when it is made: grade the changed **area** rather than the frame mean - the share of pixels changing by more
than 30 grey levels must exceed 0.3%, since a walking figure alone measures 0.54 to 0.62 and an entrance should beat
it. **Before changing the constant, verify against a real rendered film:** if the gate has never fired on a film whose
entrance is a figure appearing, that is the proof; if it has fired, the arithmetic above is missing something and that
matters more than the constant.

**2. `gates/similarity_gate.py`** takes a Jaccard over feature tokens, which makes a sparse film and a rich one
incomparable: the same shot vocabulary scores differently only because one film has more tokens to intersect.

**3. The caption gate's 48-character cap** stands in for a width test, so it does not change with font size: a line
that fits at 45 px can overflow at 85 px and still pass.

**4. The VO duration estimate** divides word count by 2.55 words per second, a constant that has never been calibrated
against the measured takes it is used to predict.

The shape is the same as the rest of this document: a quantity standing in for a share, a token count standing in for
a comparison, a character count standing in for a width, a words-per-second guess standing in for a measurement.
