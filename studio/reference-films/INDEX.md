# Learning library: nine motion-graphics references

Nine vertical shorts (576x1024) from different makers, studied frame by frame with ffmpeg: beats taken from
scene-cut and motion-peak detection, colours sampled from the decoded frames, sharpness and grain measured per
video, and every frame looked at. One folder per style, each with the source `video.mp4` and a `study.md`.
Filed 2026-12-07. The ninth was added the same day, on the owner's request. Nothing here is built into the video config yet.

| # | slug | length | cuts | what it is |
|---|---|---|---|---|
| 01 | floating-ui-widgets | 16.8 s | 1 | light grey ground, iOS-style widgets as the whole frame |
| 02 | dark-glow-arabic-cards | 34.5 s | 2 | warm near-black, red glow, Arabic headline over UI cards |
| 03 | paper-ink-display-type | 14.7 s | 4 | white paper, huge Arabic display type with an echo trail, one green accent |
| 04 | red-black-product-editorial | 55.5 s | 32 | photographed products on a graded red-black world, fast cuts |
| 05 | studio-3d-surreal | 24.5 s | 6 | one object per beat on an infinite studio floor, red and bone white |
| 06 | dark-app-walkthrough | 35.2 s | 24 | a real interface filling the frame on a dark ground |
| 07 | cream-dark-ghost-type | 32.9 s | 0 | cream and black alternating, a giant ghost word as the world |
| 08 | light-brand-kinetic | 18.3 s | 2 | white ground, brand cards sliding, photo cut-outs, dotted path transitions |
| 09 | cream-flat-ui-story | 33.1 s | 3 | cream paper, flat vector UI cards, entities that fall on each other |

## Synthesis: what the set has in common, and what we were getting wrong

**Every frame is full-bleed, and that is not the same as "no background".** The measured ground share runs from
1% (02) to 69% (08), so it is not the absence of a ground that makes these work. What is true of all eight is that
no frame has an unfilled region: whatever the ground is, something crosses the frame edge in every beat, and the
eye never has a place to rest. Our cut had a painted wall that filled the frame and still read as empty, because
nothing in it was at the edge; the wall was the subject and the subject was grey.

**One dominant element per frame, at 4-6x the scale we used.** The dominant element is not always type: it is type
in 02, 03, 07 and 08 (hero cap heights 6% to 16.5% of frame width), and it is an object in 01, 05 and 06 (the
widget cluster, the 3D object, the interface at 80-90% of frame width). The invariant is that exactly one thing
owns the frame and everything else is at 3-7% of width. Our frames had no owner: the loudest thing was a 28 px
rail and the hero was a 40 px caption.

**Eight worlds, no shared stage.** Eight palettes, eight grounds, nothing reused between them. Two of them (02 and
03) share a family of Arabic display type but not a maker, a palette or a set. Nothing here has a recurring
backdrop, and nothing here has a fixed intro or outro.

**What ties the beats together is light, not the set.** 05 is the clearest: every beat is a different object, and
the film holds because the light rig never changes. 04 does it with a grade, 03 with one accent colour carried
across three unrelated worlds. We tried to hold our beats together with a single room, which is the one device
none of these eight uses.

**UI and product imagery is placed at 80-90% of frame width.** 01 and 06 both fill the frame with the interface
and let its own type land at 2.5-4% of width, which is legible at arm's length. Our screenshots sat in 430 px
cards on a 1080 frame (40%), which is why the Drive beat failed twice.

**Beat length is 1.5-2.5 s, and the cut is the default transition.** 04 cuts 32 times in 55 s; 06 cuts 24 times
in 35 s. The two that do not cut (01, 08) move the camera or the cards continuously instead. 07 has no cuts at
all and pays for it by keeping motion at a fifth of everyone else's. Our scenes ran 5-12 s with no cut and no
camera move, which is the slowest, stillest structure in this whole set.

**Every one of the eight builds depth explicitly.** A drop shadow (01, 08), a glow behind the type (02), a
ghost word behind everything (07), a floor with a contact shadow (05), stacked screens (06). None of them relies
on a flat painted wall for depth, which is exactly what ours did.

**Three things the set does not do**, worth saying because they are things we did: no video runs a separate caption
band under a hero line (where a line of type appears it is the hero of that beat; 06 is the one exception, a
caption at 5-7% of width sitting over the interface); no video has a fixed brand bookend at both ends (three of
them carry a small persistent handle or monogram in a corner instead, 02, 03 and 07); and no video explains a
concept with a diagram of boxes and lines. The explanation is carried by objects, products and type.

## Pick a reference for the beat you are stuck on

| if the problem is | watch | why |
|---|---|---|
| the frame feels empty | 01, then 08 | objects cropped by the edge, or cards sliding over a 69%-ground frame: both fill without a set |
| the type is too small or too timid | 03, then 04 | 16.5% of width with an echo trail; and the two-size discipline, nothing in the middle |
| I need a world per beat but one film | 05, then 04 | one light rig with a new object per beat; or one grade over many photographs |
| a screenshot or UI has to be readable | 06, then 01 | interface at 80-90% of width with its own type legible |
| I have no set and no budget | 07, then 02 | a ghost word at 12% contrast, or a single warm glow on a dark ground |
| the cut feels slow | 04 | 1.7 s average beat, bursts of four cuts in 0.4 s |
| I need a transition that is not a cut | 08, then 07 | a dotted path drawn between two cards; a full-frame dissolve |
| the beats do not feel like one film | 05 | fix the light, not the set |

## The two I would use as the model for a no-character explainer

**05_studio-3d-surreal** for the structure: one object per beat, one light rig, no set, type small and secondary.
It is the only reference that solves "how do I have eight worlds and still one film" without a character or a
recurring stage.

**01_floating-ui-widgets** for the surface: let the product be the frame, at 2-4x the scale we have been using,
cropped by the edges, with the ground existing only as the gap between objects. For an explainer about software,
that is the most direct replacement for the shop wall.

Third, if a third is allowed: **06_dark-app-walkthrough**, because a no-character explainer will keep needing a
real interface on screen, and it is the only one that shows the scale at which that stays legible.

## Real imagery: the second pass, and what the eight do in common

The first pass measured type, palette and timing and did not measure imagery. Each `study.md` now carries a
**Real imagery** section: what real imagery appears, where it sits and at what scale, whether it is cut out or
framed, how it enters, and what its licence costs. Read from the eight together, one rule falls out.

**Every film names real things and shows the real thing.** A Mercedes-Benz card with a photographed car (01), an
Instagram profile with a real photo grid (06), a store page with real listings and prices (04), a person's
photograph on a brand card (08), a phone running a real app screen (03, 06). The recognition is the point: a viewer
knows a product, a logo or an interface by its real shape, and a drawn stand-in costs exactly the thing that makes
the frame read as professional. None of the eight leans on drawn substitutes for named things.

**Imagery is either the hero or a supporting object, never in between.** It runs 75-90% of frame width when the
interface or product is the subject (06, 04's store page) and 15-55% when it supports the type (01, 02, 03, 05, 07,
08). Nothing sits at 5%.

**It is framed or cut out, almost never pasted.** Framed inside a card, a phone or a window in 01, 02, 03, 06 and 08;
cut out with a contact shadow in 03, 05, 07 and 08. Only 04 crops a photograph full-bleed by the frame edge, and it
pays for that by being the most photographic film in the set.

**It arrives on the cut and then holds.** The imagery lands with the beat, and the motion afterwards belongs to the
type, the light or a slow push, not to the picture. A photograph that keeps moving is the exception (04's push and
06's scroll), not the pattern.

**The licence is the cost of all of it.** Brand product photography, app screenshots, a third-party store page and a
person's likeness each need their own permission, and a film is not finished until every asset is recorded with its
source, its licence and its attribution in the project's `CREDITS.md`. `docs/MOTION_RULES.md` M6 is the rule this
paragraph proves.

## The ninth film, and what it adds (2026-12-07)

09 cream-flat-ui-story is a different genre from the first eight: a flat vector product explainer, cream paper ground,
line-art UI cards, a caption under every card, and a story told by objects landing on each other. It adds three things
the set did not have, and it contradicts two claims in the synthesis above.

**What it adds.**

- **Consequence instead of choreography.** The إنفيديا badge falls onto the كودكس and كلود cards, the middle card tilts
  under it and the row collapses. Every motion is the effect of the one before it; nothing animates on its own
  schedule. The beat ends when the consequence has settled, 0.5-0.7 s after the impact, and the caption extends with
  it. `style.json` now carries this as `story`, with the measured delays.
- **A handoff that is not a cut and not a dissolve.** The card layer shrinks to a point at frame centre and the next
  card grows out of that point, 0.3-0.5 s. The ground never moves, so the fixation point is continuous and the viewer
  never has to re-enter. Only 3 of its 21 beats are hard cuts, and those land at the instant the card layer is a dot.
- **A persistent drawn ground.** Cream paper, a faint grid and outlined doodles (clouds, dots, squiggles) at the edges,
  present before the first card and after the last, re-composed per beat and never animated on their own: over 33 s
  there is not one frame where the border moves while the centre is still. That is how the film holds the viewer
  without a set and without ambient motion.

**Where it contradicts the synthesis.**

- *"No video runs a separate caption band under a hero line."* 09 runs a caption under the card in every beat, at
  4.3-6.1% of frame width. It is not adopted as a rule here: one film whose caption is the narration is not a
  channel. The claim now has a recorded exception.
- *"The cut is the default transition."* 09 hands off by shrink-and-grow in 21 beats with 3 cuts. Added as a second
  allowed handoff, not as a replacement: a story film wants continuity, a beat film wants cuts.

**What not to copy:** the third-party marks (the NVIDIA eye, the OpenAI knot, the Claude starburst) and the cartoon
person. The film can use the marks because it is their ad; a brand logo is the one place we cannot use a drawn
stand-in. The cartoon person is the kind of character-shaped content this channel does not make, and the film does not
need it - the weight is carried by the objects.
