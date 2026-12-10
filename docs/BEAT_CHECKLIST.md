# Beat checklist

A beat enters a build only when every line passes. Measure on the frame at full size (1080 wide), not on a
thumbnail. Each line's measurement is recorded in `docs/STYLE_LOCK.md`, which is the only rule document here.
The numbers live in `projects/starter/style.json`; where a line and the style file disagree, the style file wins.

**2026-12-10: `docs/STYLE_LOCK.md` is the style. Lines 3, 4 and 7 below are the old eight-reference-film grammar and
are superseded by it: the loudest thing is now the 85 px headline over the 728 px card (not a 132 px hero), and the
transition out of a beat is a sequential cross-fade, never a cut.**

**Two lines matter more than the rest: the beat has to move, and its edges have to be occupied.**

## Per beat, before it is built

| # | check | pass | fails |
|---|---|---|---|
| 1 | **What moves** | one sentence names what moves in this beat and what it does | a beat described by what is behind it |
| 2 | **Motion earns the beat** | the movement runs for most of the beat, not only an entrance followed by a still frame | an entrance, then nothing |
| 3 | **Hero scale** | headline 85 px inside a 760 px box, card 728 px wide on the 36.5-56.4% band (STYLE_LOCK 1) | a 132 px hero line, or a card off the band |
| 4 | **Small type** | caption 45 px, mono chrome 30 px, handle 44 px; the sizes are fixed by STYLE_LOCK 4 | a size outside the locked four |
| 5 | **Real imagery** | every named product, brand or tool is its real image, icon or screenshot, credited in `CREDITS.md` | a drawn stand-in for a real thing |
| 6 | **Duration** | 1.5-2.5 s, or a declared hold in `style.json beat.holds` with something moving throughout | 3 s of a still frame |
| 7 | **Transition out** | sequential cross-fade: out 0.18 s, one near-empty frame, in 0.18 s, outgoing card at 90%, no frame with two headlines legible | a cut, or a dissolve that leaves both sentences readable |
| 8 | **Edges occupied** | the empty-region check passes for this beat: no dead edge strip wider than 96 px, empty columns under 60%, or `empty_region_ok` with a written reason | a frame with a dead band at an edge |
| 9 | **Every move is heard** | every moving element has a cue at its start (`tools/motion_sound_check.py` passes), or the beat declares in writing why it is silent | a sweep, a fall or a reaction travelling in silence |
| 10 | **Transform-only motion** | every tween is on x/y/scale/rotation/opacity/clipPath | `letterSpacing`, `width`, `padding` or any layout property |
| 11 | **Logical sides** | `margin-inline`, `padding-inline`, `inset-inline`; no physical left/right | `margin-left`, `padding-left`, `left` in an RTL beat |

## Per film, before it renders

| # | check | pass | fails |
|---|---|---|---|
| 11 | **One light** | one rig, one direction, one grade, one accent across every beat; the place changes, the light does not | a new key light, or a fixed set held across beats |
| 12 | **Own world** | its own opening beat and its own closing beat, no shared stage, no brand sting | a bookend borrowed from another video |
| 13 | **No middle size** | every frame has exactly the two sizes from line 4, film-wide | a third size appearing in some beats |
| 14 | **Empty region, all beats** | the mandatory check passed or each exception declared, with the numbers printed in the run | a build that rendered without the check |
| 15 | **Change versus motion** | the per-boundary single-frame change is published (STYLE_LOCK 8): under 3% and spread over 24+ frames | a boundary that lands in one frame |

## How a beat gets checked

1. Write the beat as one composition in `scenes/scene-NN.html`, and write lines 1, 2 and 7 down in `gen_config.py`.
2. `python3 make_video.py projects/<name> --snapshots <times>` to see it and measure it before any render.
3. Walk lines 1-10. A fail sends the beat back to design, not to the render queue.
4. Lines 11-15 are checked on the whole film, by the render and post steps, which print the numbers.
