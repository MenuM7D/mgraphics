# 01 · Floating UI widgets (light, product-as-frame)

`video.mp4` · 576x1024 · 30 fps · 16.83 s · source hash 04b38fbd · studied 2026-12-07

## Beats (frame-extracted at these timestamps)

| t | what changes |
|---|---|
| 0.0-1.5 | two white squircles and one black card on a light grey ground, already full-bleed and cropped by the frame edge |
| 1.5 | the black card becomes "Daily Activity" with a ring and three dots; a calendar tile slides in under it |
| 3.0 | clock face and a "57%" battery widget replace the calendar; the black card stays as the anchor |
| 6.0 | the whole cluster shifts up and left, a maps card with a route line enters from the right |
| 9.0 | "Next Flight / Stuttgart" and a "Mom" call card stack on the right; a Mercedes-Benz card with a photographed car enters below |
| 10.75-13.0 | the car card grows to the full width with a green charge bar, the dialer card slides under it |
| 15.5 | one cut (the only hard cut in the video): the cluster is replaced by a second arrangement of the same widgets |

## Palette (sampled from 12 frames, quantised to 14 colours)

| role | hex | share |
|---|---|---|
| ground | #CDCFCF → #EFEFEF | 5.4% / 4.2% of pixels |
| ink / dark card | #0F0F0F | 10.5% |
| accent green (charge bar, car card) | #79CE6D | 0.3% |
| accent orange (battery bars) | #E8642A (sampled from the 57% widget) | 0.1% |
| accent red (clock hand, call button) | #E24B3F (sampled) | 0.1% |

Neutral-dominant by design: the colour only ever appears inside a widget, never on the ground.

## Type

- Face: the platform UI face (SF-like grotesque), not a display face. Regular and semibold only.
- Scale: widget labels 18-26 px in a 576-wide frame (3-4.5% of width); the numbers inside widgets (57%, 27°) 60-90 px (10-15% of width). Nothing is set as a headline; the widgets are the type.
- Entry/exit: the whole widget card enters as a unit with a 12-20 px upward slide and a short ease, and the type inside does not animate separately. Nothing is typed on.

## Compositing

- 100% drawn: flat squircles, 1 px borders, one soft drop shadow per card (large radius, low opacity), no photographed background at all.
- Depth is shadow and overlap only: cards cross each other and the frame edge, which is what makes the flat ground read as a surface.
- One photographic element enters late (the car inside the Mercedes card), always framed by a card, never full-bleed.
- No grain, no blur on the cards. Measured sharpness 852 (highest of the set) and grain 3.7, i.e. clean vector edges.

## Transitions

- One hard cut in 16.8 s. Everything else is continuous motion: cards slide, scale and hand off, so the video is one long take of a surface rearranging.
- The camera itself moves (slow push and drift), which is what separates beats without a cut.

## What this teaches us

The "no empty wall" rule has a second solution besides a painted set: let the objects *be* the background. If the cards are big enough to be cropped by the frame edge, there is no wall to fill, and the composition problem disappears. We were shrinking screenshots and UI into a card on a set; here the UI is the set, at 2-4x the scale we use, and the ground only exists as the gap between cards.

## Real imagery (second pass, 2026-12-07)

- **What appears:** a photographed Mercedes-Benz car inside a "Mercedes-Benz" card; real map tiles inside the maps
  widget; and the OS widgets themselves (clock, calendar, activity rings, battery) which are drawn but reproduce a
  real product's visual language rather than inventing a shape.
- **Where and how big:** the car photo sits inside a card at 55-60% of frame width with its own label row and a
  green charge bar; the map fills its card at about 40%; widgets run 25-40%.
- **Framed or cut out:** framed, always. Nothing photographic is full-bleed in this film.
- **How it enters:** the card grows from about 40% to full width with the photo already inside it. The car never
  moves on its own; the card does.
- **Licence:** brand-owned product photography. A film using this has to carry the source and the permission.
