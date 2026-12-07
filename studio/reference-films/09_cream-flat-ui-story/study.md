# 09 · Cream paper, flat UI cards, and entities that fall on each other

`video.mp4` · 30 fps · 33.10 s · 576x1024 · source hash 759181d9 · studied 2026-12-07

An Arabic product explainer for a rebranded NVIDIA-style service. Flat vector line-art cards on a cream paper
ground, a caption line under every card, and a story told by things landing on other things.

## Beats (21 measured change events, mean gap 1.58 s)

| t | what happens | how it hands off |
|---|---|---|
| 0.2 | three cards pop onto empty cream: كودكس, كلود, and a third; an إنفيديا badge floats above them | pop, no transition |
| 0.67 | the badge drops and lands on the row; the middle card starts to tilt, the row collapses | the impact is the beat |
| 2.2 | a plate lands on the ground and the badge lands on the plate | the card layer was empty, new one grows |
| 2.8-5.3 | نيترويون card with a price bar, then a subscribe button | shrink to a dot, grow from the dot |
| 7.67 | card shrinks to a dot, the next grows from it | **the one moment a hard cut is invisible**: the frame is a dot on cream |
| 9.7-11.3 | a gauge draws, the needle sweeps, the bar fills | content changes inside a held card |
| 12.9-15.7 | letters row, تطبيق card with a person, وهي بنفسها card | shrink/grow at centre |
| 18.3 | a small card grows into a laptop, a person pops in beside it | grow from a small element's position |
| 20.3 | ٣ خطوات as a red heading | card layer clears |
| 21.8-25.5 | stepper 1-2-3-4; a cursor clicks تسجيل الدخول, the window changes, a green tick stamps in | state changes caused by the cursor |
| 27.4-27.9 | card shrinks away, الشرح الكامل end card grows | shrink/grow |
| 29.9-33.1 | phone mockups, chat bubbles, a subscription sheet | in-place swaps; ends on cream, no fade to black |

Only three of these register as hard cuts at a scene threshold of 0.12 (7.73, 18.27, 24.03). The film's grammar is
not the cut: it is the card layer shrinking to a point and the next growing out of that point, 0.3-0.5 s.

## Palette

| role | hex | share |
|---|---|---|
| cream paper ground | #F9F5ED | 11.8% |
| paper family (texture, doodles) | #F3EEE3 / #E8E1D6 / #E2DACF | ~9% together |
| card white | #FFFFFF | 1.8% |
| ink (navy, not black) | #1A2240 | 7.2% |
| brand green | #76B900 | 1.10% |
| warm orange accent | #DE764F | 0.25% |

The ink is a dark navy, and every outline is that navy at 1.5-2 px, never black. The accent budget matches the rest
of the library: under 2% of pixels for both accents combined.

## Type

- Face: a rounded Arabic sans for captions, and the same face at small size inside the cards. Latin appears only
  inside the UI mockups (file names, a price), in a plain grotesque.
- Caption line: 25-35 px of 576 = **4.3-6.1% of frame width**, one line, centred under the card, in navy. Same band
  as the channel's 5.6%.
- Inside the cards type runs at 2-3% of width, which is the UI's own scale, not a hero scale.
- No third size: the card is the dominant element at 93% of frame width, the caption is the only other type.

## Compositing

- Drawn ground: cream with a very faint square grid and doodle props (outlined clouds, small blue and pink dots, a
  squiggle), always at the edges, never behind the card.
- Cards: white fill, navy outline, 12-16 px radius, a soft shadow under the card only.
- Grain 2.09, sharpness 406 (variance of a 4-neighbour Laplacian at full res; grain is the mean difference against a
  half-res round-trip - the method is written here because the earlier studies' numbers used an unrecorded one).

## The three things he named (his words, 2026-12-07)

> "شايف التأثيرات والخلفية شداني وأنا بتفرج، ومتقفلش المشاهد من الفرجة، وتقاعل العناصر مع بعضها."

> "كل حاجة في الفيديو، خصوصا تفاعل الأشياء مع بعضها، زي ما إنفيديا وقع وحطم كوديكس وكلود وهكذا."

**1. The background is part of what holds him.** Measured, the doodle layer is *re-composed per beat*, not animated:
between beats the clouds and dots sit in different places (a cloud top-right at 1 s, top-left at 32 s), and within a
beat the ground is still - over 33 s there is not one frame where the border moves while the centre is still, and in
the quiet stretches the corner difference is 0.06-0.27. So what holds him is not ambient motion. It is that the
ground is a *persistent world*: the same paper, the same grid, the same drawn props are there before the first card
and after the last, and they change only when the beat changes. The eye always has something to read at the edge and
never re-enters a new place.

**2. It never closes the viewer out.** The mechanism is the handoff: the outgoing card shrinks to a dot at frame
centre, the incoming card grows out of the same dot, and the ground does not move. The fixation point and the world
are both continuous, so there is no moment where the frame is empty and the viewer has to start again. Where the film
does cut hard, it cuts at the one instant the card layer is at zero - a dot on cream - so the cut has nothing to
break.

**3. Elements interact, and the entities have weight.** The opening is the whole argument: the إنفيديا badge falls
from above the row (0.44 to 0.73, about 0.3 s, accelerating), lands on the كودكس and كلود cards, the middle card
tilts under it (1.32) and the row collapses flat (1.75-2.0). The caption narrates the consequence as it happens and
extends with it: إنفيديا نزلت, then إنفيديا نزلت على كلود, then إنفيديا نزلت على كلود وكودكس. Nothing here is
choreographed in parallel: each element's motion is the *effect* of the one before it.

## What it would take to build that

Our generator animates blocks into place on their own schedules; nothing in it declares a relationship, so nothing
can collide. To get this:

- An element needs a **mass** flag and a **fall** move whose easing is gravity (accelerate in, settle on the last
  frame), not an ease-out arrival.
- A **target** relation: element B reacts to A landing at A's impact time plus a small delay (measured: reaction
  starts 0.06-0.6 s after impact, and a topple takes 0.5-0.7 s).
- A **reaction** move: rotate and drop, or squash and settle, applied to the target rather than to the actor.
- The beat's length must come from the chain: impact + reaction + 0.1 s, which is what makes the cut land after the
  consequence has finished rather than on the impact.
- The caption has to be allowed to extend with the chain, which means a caption that can change inside one beat.

That is a new primitive, not a new effect: today `effects.allowed` has no entry whose timing depends on another
element.

## What this teaches us, and what not to copy

- A persistent drawn ground with props that change per beat is the cheapest continuity device in the library: it
  gives every beat the same world without a set, and it is why this film never feels like it restarts.
- The shrink-to-a-dot handoff is a transition we do not have, and it is stronger than our cut for a film that is
  telling a story rather than hitting beats.
- **Not to copy:** the third-party marks. The NVIDIA eye, the OpenAI knot and the Claude starburst are trademarks,
  and this film can use them because it is their ad. A drawn stand-in for a brand is the one place where a drawn
  stand-in is right - we cannot ship someone else's logo.
- **Not to copy:** the cartoon person with raised arms. Our channel has no character-shaped content, and the film
  does not need it: the weight is carried by the objects.
- The brand green #76B900 belongs to the brand in the film. Take the *idea* of one saturated accent under 2%, not
  the colour.

## Honest gaps

- The exact easing curves are not recoverable from a 30 fps, 249 kbps encode. The fall reads as gravity and the
  topple as a slow ease-out, but the curves are a guess from the frame positions, not a measurement.
- Whether the doodles move *within* a beat by a few pixels cannot be settled at this bitrate: the corner difference
  in quiet stretches is 0.06-0.27 mean, which is consistent with either a still image or a 1 px drift.
- The audio is 32 kbps AAC and was not analysed; the film's impact timing was read from the picture alone, so
  whether the impacts land on musical hits is unknown.
