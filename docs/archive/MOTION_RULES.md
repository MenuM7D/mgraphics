# Motion rules

> **Archived 2026-12-10.** Superseded by `docs/STYLE_LOCK.md`, which is the style: this page's M2, M11 and M14 assume a cut is a legal default, and in the locked style no beat boundary is hard-cut. Kept for the measurement behind each line, which STYLE_LOCK cites. Not part of the reading path.

**Two things decide whether a film works, and they come before everything else here.**

1. **The cut and the beat are the product.** Motion graphics lives on the cut and on the beat, not on
   backgrounds. Every beat is 1.5-2.5 s and ends on a deliberate transition, and the film is judged on one
   question: does the motion inside each beat earn that beat?
2. **The background is an outcome, not a subject.** No beat is designed by choosing a backdrop. A beat is
   designed by choosing what moves and what it does; whatever ends up behind it is what those moves left there.

Everything below serves those two sentences. Where a rule and a number in `projects/_starter/style.json`
disagree, the style file wins and the rule is the explanation.

**Where the numbers come from:** `projects/_starter/style.json` is the channel file every build reads (fonts and
sizes, palette, captions, frame, export, checks), and every number in it traces to a study in
`studio/reference-films/` that measured it. The studies are the evidence; this file is the argument.

## M1 · One dominant element per frame, at the scale the references use

The hero type runs **6% to 16.5% of frame width** (03 paper-ink 16.5%, 02 dark-glow 13.5%, 07 cream-dark 6%);
where the hero is a product or an interface it fills **80-90% of frame width** (01 floating-ui, 06
app-walkthrough). Everything that is not the hero sits at 3-7%.

**A frame that cannot name its hero in one sentence is not designed yet.**

## M2 · Beat 1.5-2.5 s, cut as the default transition, motion must earn the beat

04 red-black cuts 32 times in 55.5 s (**1.7 s** average); 06 app-walkthrough cuts 24 times in 35.2 s (**1.5 s**).
The two films that barely cut pay for it with continuous motion: 01 moves the camera and slides cards for 16.8 s on
one cut, and 07 has **zero** cuts with frame-to-frame motion measured at 5.3 against a set mean near 20.

A long beat is allowed only when something inside it is moving the whole time, and the build says so: `beat.holds`
in `style.json` names the beats that hold. The render step prints every beat length and flags the ones outside the
range, so the argument happens with numbers.

## M3 · Continuity is carried by light, not by a set

05 studio-3d puts a different object in every beat on an infinite floor and holds the film together with one light
rig. 04 holds many photographs together with one grade. 03 holds three unrelated worlds together with one accent
colour. None of the eight uses a recurring room.

**Fix the light across beats and let the place change.** A shared stage is not continuity, it is a template.

## M4 · Depth is built by a named device, never by a painted wall

Each of the eight builds depth explicitly: a drop shadow per card (01, 08), a warm glow behind the type (02), a
giant ghost word behind everything at 12% contrast (07), a 3D floor with a contact shadow (05), stacked screens at
different scales (06). **"The background is a wall" is not a depth device.**

## M5 · No unfilled region, and it is measured

Ground share across the eight runs from **1% (02) to 69% (08)**, so the rule is not "no background". In every one
of the eight, something crosses the frame edge in every beat.

This one is a number now, not an opinion. `tools/empty_region_check.py` runs on snapshots before every render:
a pixel is content when its luminance Sobel is over 20, a column is empty when it holds fewer than 10 content
pixels, and the tool reports the empty column share plus the widest empty strip at each edge. It caught a 26.5%
empty-column frame with 99 px dead strips on both sides that looked fine to the eye; after the fix the same frames
measured 0.0%. The check is mandatory: a beat outside the limits in `style.json` (`checks.empty_region`) fails the
build. A beat that is legitimately sparser carries `empty_region_ok` with a written reason in `gen_config.py`, so
the exception is visible in the config and argued in words, not hidden by turning the check off.

## M6 · Every named thing gets its real picture, not a drawn stand-in

The eight rely on external images and icons of the actual things being talked about: a real product, a real logo,
a real interface, a real screenshot. A viewer recognises a product, a logo or a tool **by its real shape**; a
substitute that merely represents it costs the recognition that makes the frame feel professional.

- A named product, app, brand or tool appears as its real image, icon or screenshot. Never a hand-drawn
  approximation of a logo, never a generic glyph standing in for a named app.
- Sources, in order of preference: the brand's own press or media kit, the product's own site, the app's own
  store listing, then a licensed icon set. A screenshot we took ourselves is the strongest source of all.
- **A real image carries a licence, and that is not optional.** Every asset that ships in a film is recorded in
  the project's `CREDITS.md` with its source URL, its licence and the attribution line the licence requires.
  Assets whose licence forbids commercial use, or requires a link we cannot carry on a video, do not ship.
- An icon from an icon set is fine for a generic idea ("a phone", "a chart"). It is not fine for a named product.

## M7 · Type discipline: two sizes far apart, never a middle size

04 uses only two: headlines at 10-14% of frame width and small lines at 3.5-4.5%, with nothing between them; 02
does the same at 13.5% and 4-5%. **No third size competing with the hero.** If a label needs a middle size, it is
not a label, it is a second hero.

## M8 · Motion is transform and opacity only

The renderer captures frame by frame by seeking the timeline, and layout properties snap to whole pixels when it
does: `letterSpacing`, `width`, `padding` and friends stutter under the capture even when they look smooth in a
live browser. The renderer's own lint rejects them.

**Animate `x`, `y`, `scale`, `scaleX`, `scaleY`, `rotation`, `opacity`, `clipPath` and `visibility`.** If a design
needs letters to spread, split the text into per-character elements and move each one on `x`; never animate
`letterSpacing`. No `Date.now()`, no `Math.random()`: every frame has to be the same frame on every render.

## M9 · Right-to-left: logical properties only

In an RTL composition `margin-left` and `padding-left` are **physical**. They silently clip or misplace content:
the other agent lost the "C" off a Latin label that way inside an RTL composition.

**Use `margin-inline`, `padding-inline`, `inset-inline` and `inset-inline-start/end` everywhere.** The channel
stylesheet (`hyperframes/css/base.css`) already does; a beat that writes a physical side property is a bug even
when it happens to look right in one language.

## H · The HyperFrames contract (how a beat is written)

- One beat is one HTML composition in `projects/<name>/scenes/scene-NN.html`, in beat order, with
  `data-composition-id="scene-NN"` on its root.
- Every timed element carries `class="clip"` plus `data-start` and `data-duration`; `{{DUR}}` in the file is
  replaced by the beat's own length at build time, and `window.SCENE_DUR` carries the same number to the script.
- One paused GSAP timeline per composition, registered on `window.__timelines["scene-NN"]`, then `tl.seek(0)`.
  Timelines added to the root timeline must not be paused.
- Styles: the channel reaches every beat through `index.html`, which links `css/base.css` and `css/channel.css`. A
  `<link>` on a composition itself is inert - measured three ways on 2026-12-07 (`../css/x.css`, `/css/x.css`,
  `css/x.css`), none applied - so a beat never links extra CSS. Beat-local rules go in the beat's own `<style>`
  block, which applies and stays inside its own composition. A beat uses the channel variables.
- A `<link>` in a composition written in the `<template>` shape must sit **inside** the `<template>`; outside it,
  mounting keeps only the template's content and nothing applies (lint: `subcomposition_style_outside_template`).
  Our own composition shape is a plain document with the links injected into its `<head>`, where they do apply -
  measured, not assumed: linked and inlined CSS rendered byte-identical mp4s.
- **Namespace every selector per composition.** All mounted stylesheets share one scope and the last mounted one
  wins for an identical selector, so a bare `.title` or `:root` in one beat can repaint every other beat in the film.
  Shared channel rules are safe because they are identical; anything a beat adds is not.
- Sizes and colours come from the channel variables (`--hero-px`, `--ink`, `--accent`), which come from
  `style.json`. A beat that hard-codes a hex or a font size has left the channel.

## M10 · Consequence, not choreography

An element's motion is the effect of another element's motion, and a beat ends when the consequence has settled.
Elements that animate on their own schedules in the same frame are choreography, and it does not read as weight.

Measured in `studio/reference-films/09_cream-flat-ui-story/study.md`: a badge falls 0.44-0.73 s and lands on a row of
cards, the middle card tilts at 1.32 under it and the row collapses by 2.0 s, and the caption extends with the chain.
The fall accelerates (gravity, settling on the last frame), the reaction starts 0.06-0.6 s after the impact and takes
0.5-0.7 s, and the beat is as long as the chain: fall + slowest reaction + 0.12 s settle.

A scene declares the chain as JSON and the build sizes the beat from it - the beat length is not written down first:

```html
<script type="application/json" id="chain">
{"actor": "#badge", "shadow": "#badge-shadow", "fall": {"from": -820, "duration": 0.30},
 "targets": [{"el": "#card-m", "reaction": "tilt", "delay": 0.06, "duration": 0.50}]}
</script>
```

`hyperframes/js/chain.js` builds the timeline, and `engine/hfbuild.py` wires it: every composition loads chain.js and a
beat that declares a block gets a binding appended after its own script, so the scene writes no animation code at all.
`engine/chain.py` gives the beat its length in the timeline step. A declared chain that nobody builds is a still frame
with every metadata check green - measured 2026-12-07 on this repo's own demo, which is why `tools/probe_render.py`
now takes `--expect-motion T0:T1` and `tools/test_builder.py` asserts the wiring.
Reactions: `tilt`, `knock`, `collapse`, `squash`. The contact shadow is part of the primitive, not decoration: it
tightens as the object approaches and releases on the impact frame, which is what makes the fall read as weight.

Two things this does not do yet, said plainly: the reactions are timed from geometry, not collision-tested, so a
fast target can pass through its neighbour's corner; and the actor stops dead at contact instead of transferring
momentum. `projects/chain-demo` is the one-beat proof.

## M11 · The world stays, the card hands off

The default world is the cream one measured from `studio/reference-films/09_cream-flat-ui-story`: cream paper, ink
navy that is never black, one accent under 2% of pixels, and a drawn ground layer - a faint grid, outlined clouds,
small dots, a squiggle - with something to read at the edges in every frame. That layer is in `index.html` and never
animates. What holds a viewer is a world that does not change under them, not a background with a life of its own.

`palette.dark_world` keeps the night ground as a named alternative: the eight earlier films are still the evidence for
how light and type behave on dark, and a film may want it. It is not the default any more.

The handoff between beats is the build's, not the beat's: over the last 0.22 s of a beat its layer shrinks to a point
at frame centre, and the next grows out of that point over 0.23 s. The world does not move, so the fixation point and
the world are continuous and the viewer never re-enters a place. A beat never writes its own transition, and there is
no cut between beats in the default grammar.

## M12 · An interaction has a consequence that shows

A thing that falls is not an interaction. An interaction is: this hits that, and because of it that changes in a way the
viewer reads afterwards. The engine refuses the first kind (`engine/interact.py`), and the post step measures the
second: the beat names the region where the consequence reads, and the delivered file has to move there after contact
(`projects/interaction-demo`: peak 23.45 in beat 1, 16.10 in beat 2, 0.00 on an empty region). A reaction with no
relation to the hit is what made the old chain read as random; film 09's argument, measured in its study, is that each
element's motion is the effect of the one before it.

## M13 · The screen follows the voice, never the other way round

Every scene boundary and every element that moves is anchored to the word that says it,
measured with Whisper on the delivered voiceover (word-level start and end for every word).

- The anchor table lives in `ref/timing.json`, generated by `engine/timing_vo.py` from the
  transcript. No scene time is typed into the engine.
- A scene may start at most **2 frames** away from its anchor word; the `timing-word-sync`
  gate fails the build past that.
- If the voiceover is re-recorded, re-run the transcriber and the manifest; nothing else changes.
- No element appears before its word. Anticipation of one frame is allowed, never more.

## M14 · The moves this channel uses, measured

These are the moves that carry a beat. Each is measured on a reference film and each is a
default, not a template: a film may use a different move as long as it names the reason.

| Move | Measurement | Where it earns a beat |
| --- | --- | --- |
| Card build-in | the card rises 36 px over 0.30 s | a card arriving with its content already in place |
| Row fill | elements appear one by one, 0.30-0.50 s apart, in reading order of the spoken line | a list being read out loud |
| Type-on | 2-4 characters per step | text a human would actually type |
| Step badge | a numbered chip (١ ٢ ٣ ٤) that stays for the whole scene | any scene that is a step of a process |
| Scene change | a 0.35-0.40 s cross-fade, never a hard cut | every scene change |
| Number chips | Arabic-Indic numerals, always | any count on screen |

Variety is a rule, not a preference: two scenes in one film may not share the same entry move,
and two films may not share the same background.
