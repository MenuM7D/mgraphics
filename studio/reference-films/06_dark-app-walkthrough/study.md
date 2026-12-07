# 06 · Dark app walkthrough, UI at readable scale

`video.mp4` · 30 fps · 35.20 s · source hash b8c56329 · studied 2026-12-07

## Beats (24 detected cuts)

| t | what changes |
|---|---|
| 1.0-4.75 | a dark phone screen with Arabic "مسار الموقع بمرحلتك", a red line of small type under it, an app bar |
| 6.75 | a light grey panel and a black sphere with "فيه شئ ازعجك؟" inside it |
| 9.5-12.0 | a dark browser mock filling the frame, four coloured app panels inside it, one labelled "Build" |
| 27.25 | a purple gradient end card, "واسم الموقع" centred |

## Palette

| role | hex | share |
|---|---|---|
| ground | #111111 / #000000 | 17.9% / 9.4% |
| UI panel blue | #1F273B | 0.5% |
| UI panel violet | #1F182C / #301837 | 0.5% / 0.2% |
| mint highlight | #D1E6D1 | 0.6% |

## Type

- Face: a UI sans for the interface, a light Arabic sans for the captions over it.
- Scale: the UI is drawn at its own scale and the frame is filled by it, so the interface's own type lands at 14-22 px (2.5-4% of width) and the caption lines at 30-40 px (5-7%).
- Entry/exit: screens cut in; captions fade in over 0.3 s and hold.

## Compositing

- All drawn: flat panels, 8 px radii, one soft shadow per screen, a dark blurred backdrop behind the device.
- Depth comes from stacked screens at different scales, each with a shadow, and from a very dark ground that lets the panels glow.
- Grain 2.9, sharpness 458: the flat panels carry a little noise so they do not band on the dark ground.

## Transitions

- 24 cuts in 35 s, most of them inside the interface (tab to tab, screen to screen), which reads as navigation rather than as editing.
- One gradient wipe into the end card, the only non-cut transition.

## What this teaches us

UI imagery has to be big enough that its own type is legible: here the browser mock is 90% of the frame width and we can still read the panels. We were shrinking screenshots into 430 px cards on a 1080 frame, which is why our Drive beat failed twice. The dark ground also does the work our fascia was doing badly: it lets the screen glow without a set behind it.

## Real imagery (second pass, 2026-12-07)

- **What appears:** real app screenshots at full width - a dark media app, an audio player, a settings panel, a
  profile page with real photos - and a real Instagram profile (@saker_hawk) with its photo grid.
- **Where and how big:** 80-90% of width. The phone is the frame; the interface is the hero.
- **Framed or cut out:** the screenshot is the object, in a phone shell or as a floating panel; the profile
  screenshot goes full-bleed.
- **How it enters:** panels slide and scale, screens change on the cut, and the profile screenshot slides up from
  below. The imagery is the motion.
- **Licence:** app screenshots and a real person's profile. Both need permission, and the profile needs consent.
