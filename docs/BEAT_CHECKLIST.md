# Beat checklist

A beat enters a build only when every line passes. Measure on the frame at full size (1080 wide), not on a
thumbnail. Each line comes from `docs/MOTION_RULES.md`, with the measurement that produced it in brackets.

**The numbers live in `projects/_starter/style.json`** (fonts and sizes, palette, caption, effects, frame,
export). If a line below and the style file disagree, the style file wins and the line explains why it exists.

## Per beat, before it is built

| # | check | pass | fails |
|---|---|---|---|
| 1 | **Hero named** | one sentence names the beat's single dominant element | two candidates, or none |
| 2 | **Hero scale** | type at 6-16.5% of frame width (65-178 px); product or interface at 75-90% (810-972 px) | anything else as the loudest thing |
| 3 | **Small type** | the quiet line at 3.5-5% of width (38-54 px), hero/small ratio at least 2.5x | a size between the two, or a ratio under 2.5x |
| 4 | **Depth device** | one named: drop shadow, glow behind the subject, ghost word behind, 3D floor contact shadow, stacked scale | "the background is a wall" |
| 5 | **Edges occupied** | something crosses at least two opposing frame edges, and no region on both sides is empty | empty space left and right of the subject |
| 6 | **Duration** | 1.5-2.5 s, or a cut, a camera move, or a new element arriving inside it | 3 s of a still frame |
| 7 | **Transition out** | named: cut (default), match cut on the action, dissolve (closing beat only) | "it just ends" |
| 8 | **Material** | the beat's object is one material, and it is not the previous beat's material | same material two beats running |

## Per film, before it renders

| # | check | pass | fails |
|---|---|---|---|
| 9 | **One light** | one rig, one direction, one grade, one accent across every beat; the place changes, the light does not | a new key light, or a fixed set held across beats |
| 10 | **Own world** | its own opening beat and its own closing beat, no shared stage, no brand sting | a bookend borrowed from another video |
| 11 | **No middle size** | every frame has exactly the two sizes from line 3, film-wide | a third size appearing in some beats |
| 12 | **Materials list** | every beat's material written down, none adjacent to itself | two neighbouring beats in the same material |

## How a beat gets checked

1. Design the beat as one still at 1080x1920.
2. Measure the hero and the small type on that still in pixels, and write the two numbers beside the beat.
3. Walk lines 1-8. A fail sends the beat back to design, not to the render queue.
4. Lines 9-12 are checked once on the whole film, before the encode.
