# Beat checklist

A beat enters a build only when every line passes. Measure on the frame at full size (1080 wide), not on a
thumbnail. Each line comes from `docs/MOTION_RULES.md`, with the measurement that produced it in brackets.
The numbers live in `projects/_starter/style.json`; where a line and the style file disagree, the style file wins.

**Two lines matter more than the rest: the beat has to move, and its edges have to be occupied.**

## Per beat, before it is built

| # | check | pass | fails |
|---|---|---|---|
| 1 | **What moves** | one sentence names what moves in this beat and what it does | a beat described by what is behind it |
| 2 | **Motion earns the beat** | the movement runs for most of the beat, not only an entrance followed by a still frame | an entrance, then nothing |
| 3 | **Hero scale** | type at 6-16.5% of frame width (65-178 px); product or interface at 75-90% (810-972 px) | anything else as the loudest thing |
| 4 | **Small type** | the quiet line at 3.5-5% of width (38-54 px), hero/small ratio at least 2.5x | a size between the two, or a ratio under 2.5x |
| 5 | **Real imagery** | every named product, brand or tool is its real image, icon or screenshot, credited in `CREDITS.md` | a drawn stand-in for a real thing |
| 6 | **Duration** | 1.5-2.5 s, or a declared hold in `style.json beat.holds` with something moving throughout | 3 s of a still frame |
| 7 | **Transition out** | named: cut (default), match cut on the action, dissolve (closing beat only) | "it just ends" |
| 8 | **Edges occupied** | the empty-region check passes for this beat: no dead edge strip wider than 96 px, empty columns under 60%, or `empty_region_ok` with a written reason | a frame with a dead band at an edge |
| 9 | **Transform-only motion** | every tween is on x/y/scale/rotation/opacity/clipPath | `letterSpacing`, `width`, `padding` or any layout property |
| 10 | **Logical sides** | `margin-inline`, `padding-inline`, `inset-inline`; no physical left/right | `margin-left`, `padding-left`, `left` in an RTL beat |

## Per film, before it renders

| # | check | pass | fails |
|---|---|---|---|
| 11 | **One light** | one rig, one direction, one grade, one accent across every beat; the place changes, the light does not | a new key light, or a fixed set held across beats |
| 12 | **Own world** | its own opening beat and its own closing beat, no shared stage, no brand sting | a bookend borrowed from another video |
| 13 | **No middle size** | every frame has exactly the two sizes from line 4, film-wide | a third size appearing in some beats |
| 14 | **Empty region, all beats** | the mandatory check passed or each exception declared, with the numbers printed in the run | a build that rendered without the check |
| 15 | **Cut versus motion** | the number is published in `docs/STYLE_LOG.md`; a ratio in the tens means the cuts are carrying the film | not measured |

## How a beat gets checked

1. Write the beat as one composition in `scenes/scene-NN.html`, and write lines 1, 2 and 7 down in `gen_config.py`.
2. `python3 make_video.py projects/<name> --snapshots <times>` to see it and measure it before any render.
3. Walk lines 1-10. A fail sends the beat back to design, not to the render queue.
4. Lines 11-15 are checked on the whole film, by the render and post steps, which print the numbers.
