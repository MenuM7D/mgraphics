# Motion devices: what the five reference reels actually do

Built from five reels the user sent (576x1024, 30 fps, 34 / 40 / 65 / 54 / 20 s). Each was sampled on a 4x4 grid at
even intervals (every 1.2-4.1 s) and its per-frame luma was traced at 30 fps to find the inversions. Timestamps are
approximate to the sampling step, and every device below was seen on a frame, not inferred.

The five files, as they were delivered:

| # | file | length | look |
|---|------|--------|------|
| R1 | `video-4a23f582.mp4` | 34.4 s | dark navy, red-orange accent, glow and light beams |
| R2 | `video-f4b80fd3.mp4` | 40.5 s | cream, soft grey, orange accent, real app UI |
| R3 | `video-59aeecf5.mp4` | 65.2 s | cream/black inversions, red accent, numbered steps, device mocks |
| R4 | `video-5f6c5382.mp4` | 54.0 s | studio light cones, glowing monitors, glass chips, halftone |
| R5 | `video-3a2b8bd1.mp4` | 19.9 s | pure motion on black: bloom, typing, cursor, image reveal |

## The devices

**D01 Typewriter with a live caret.** R5 2-8 s, R3 0-4 s. The words are typed into a real input bar, a caret
blinking, the line building word by word. It is how a beat shows a sentence *happening* instead of stating it.
Gate: the caret must be present for the whole beat and the text must be complete by the last 15% of the beat.

**D02 Accent keyword swap.** R1 0-8 s (`وحدة` → `كامل`), R2 every headline, R3 every step title. One word of a 3-6
word line is orange/red, the rest navy. It is the only colour in the line, so the eye lands on the keyword.
Gate: exactly one accent-coloured run per text block, never zero, never two.

**D03 Subject on screen (real imagery).** R2 0-20 s (app chat card, code panel, icon row, profile card), R3 8-40 s
(Claude desktop window, folder, phone with waveform), R4 8-30 s (real monitor frames, a real face, a real photo),
R5 12-18 s (generated images blooming). Every reel shows the thing itself, framed in a card or a device.
Gate: every beat must contain at least one raster asset (screenshot or photo), measured on the rendered frame as a
non-typographic region larger than 15% of the frame.

**D04 Numbered step rail. RETIRED 2026-12-12 by the owner.** R3 0-65 s, top of frame: six segments, the current one filled, plus `STEP 02 / 06 · ONE
FOLDER`. It persists across every beat and accumulates, so the viewer always knows where they are.
Gate: the rail must be visible in every beat, its active index must equal the beat's chapter, and it may never jump
backwards.

**D05 Chapter chip.** R3 every beat: a red pill with the step number beside the keyword (`1 تطبيق Claude`). The chip
is the beat's title, and it enters with a small scale + slide.
Gate: one chip per beat, its numeral equals the chapter number.

**D06 Device mock.** R2 4-20 s, R3 8-40 s, R4 8-30 s: a phone or a desktop window with real UI inside, tilted a few
degrees, casting a soft shadow. This is the main "subject" carrier for a tool film.
Gate: the mock's frame must be drawn as a real asset, and the UI inside it must be a raster capture, not code.

**D07 Light cone and glow.** R4 4-20 s: a bulb, a cone of light, a monitor lit inside the cone; R1 0-8 s: a red glow
behind the headline; R5 0-6 s: a blue orb blooming in the dark.
Gate: glow is a blurred shape behind the subject, never a text shadow; its peak opacity is measured per beat.

**D08 Stacked cards in perspective.** R1 20-28 s (a tilted phone card), R3 0-4 s (a pile of magazine covers), R5 16-18 s
(a card growing out of the dark). Depth comes from a 3D transform plus a shadow, not from a drop shadow alone.
Gate: cards in a stack must have distinct z, and their shadows must scale with z.

**D09 Camera push and pull.** R3 4-8 s pushes into the desktop window; R2 12-16 s pushes into the editor; R4 12-16 s
pulls out of the monitor. The beat is a camera move, not a slide.
Gate: each beat declares a camera move (push, pull, whip, tilt) and the gate fails a beat whose transform range is
zero across its duration.

**D10 Blur whip / focus pull.** R2 8-10 s (the wordmark blurs and whips), R4 44-48 s (`بلوجنات` blurred), R5 18-20 s
(`Just imagine it` blurring into `imagining`). Used between states, on the beat, never as decoration.
Gate: blur is allowed only inside a transition window, and its peak must coincide with the beat boundary.

**D11 Orbit counter.** R3 20-24 s: a large numeral in a ring with steps 1-6 orbiting it, the current one filled.
Gate: numerals must animate as a count (no frame jumps by more than one step).

**D12 Before/after pair.** R4 16-24 s: two monitors side by side, captions under each (`انقطع المشهد` / `دائرية`).
Gate: both frames must be real assets, and the two captions must not overlap their neighbours.

**D13 Progress accumulation (chips filling).** R1 8-16 s: a list of steps on the right, each getting a check as it is
passed. The list is the story of the beat.
Gate: the count of filled chips must be monotonic across the beat.

**D14 Full-scene inversion.** R3 0-65 s: cream → black at step 4 and back; R5 ends on a hard cut to black; R1 goes
dark at 17-19 s (luma 160 → 28). Inversion marks a chapter change, not a mood.
Gate: the number of inversions must equal the number of declared chapter changes, and each must land within 0.2 s of
its beat boundary.

**D15 Logo end card.** R3 60-65 s: black, a large wordmark, a red rule. R1 30-34 s: a bracket frame around `لقطة`
with an orange CTA pill `رابط بالبايو`. The end card is a hard inversion with the mark, and it holds for 2 s+.
Gate: the last beat must be an inversion and must hold the mark for at least 1.5 s.

**D16 Cut on the sound.** All five reels: cuts and device entrances land on the voiceover's words or on the SFX
transient, not on a fixed grid. R3's step changes sit exactly on the spoken step numbers.
Gate: every device entrance must be within 80 ms of a word onset or an SFX cue in `build/cues.json`.

## What our film is missing, in one line

We have D02 (partly) and nothing else: no subject, no rail, no camera, no depth, no inversion, no end card. The
rebuild is the storyboard in `projects/mesh3arf_reel_achird/docs/STORYBOARD.md`, mapped device by device.
