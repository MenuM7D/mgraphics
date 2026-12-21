# Motion Style Spec, v1

**Project:** mgraphics, explainer films for the channel
**Canvas:** 1080 x 1920, 60 fps final, H.264 yuv420p
**Status:** draft for the owner's approval. Nothing in the repo changes until he says go.
**Date:** 19 December 2026
**Written against:** his Telegram message of 19 Dec 2026 (style direction + study request), and the rules already recorded in `/memory/knowledge/preferences/instinct/instinct-video-production.md` and `/memory/knowledge/decisions/mgraphics-dec10-style-lock.md`.

This document replaces one thing: the card. Every shot used to be a rounded rectangle with the explanation inside it. From here the frame is open and the composition carries the meaning. Everything else he has already locked (9:16, 60 fps, Latin technical terms, one caption line with no punctuation, no progress bar, no element without a script reason, our own background per film, never copied from a reference) stays exactly as it is.

Every number below is a rule, not a mood. If a rule cannot be measured on a rendered frame, it is not in here.

---

## 0. The object rule (the first rule)

Everything below is craft. This is the rule the craft serves, and it is first because a frame that fails it cannot be rescued by any number in this document.

The owner, on a beat whose object was a circle inside a circle: *"what does the circle with a circle inside mean… give every frame a clear meaning the viewer understands… could have been delivered more elegantly and simpler."* (19 December 2026, relayed by main.)

In one line: **the thing on screen is the thing the sentence is about.**

The test, applied to every frame before it is sent anywhere:

1. **Name the object.** Say out loud what the thing on screen is, in the sentence's own words. If the answer is a shape, a decoration, or a diagram of the composition, the frame has no object.
2. **Name the word it answers to.** Point at the word in the line that the object is the answer to. If there is no such word, the object is not in the script and does not belong in the frame.
3. **Try to drop it.** If the frame could sit in another film, another beat, or another channel without changing, it is wrong: it is a template, not a statement. The frame must be unable to belong to anything but its own sentence.
4. **Then simplify.** With the object right, remove until removing more would take the meaning away. Fewer parts, one idea, no second shape explaining the first.

A frame that fails 1, 2 or 3 is rebuilt, never decorated. Adding a label to a meaningless shape is how the circle inside a circle happened.

**What counts as a distinct subject (20 December 2026).** A film needs four distinct *subjects*, not four distinct
rectangles. A camera move on the same subject does not make a new subject: pushing in on the same room is one subject
seen twice, and a declaration that lists the room in both frames is describing the background, not the thing the
sentence is about. In the object test, frame 3's subject is not the room pushed in, it is the simultaneity: two channels
and one playhead crossing both, with the room as its background. Declared that way the film has four subjects and the
check stays strict.

The corollary matters as much: if a frame's subject really is the same as the one before it, that is a real failure, and
no camera move rescues it. The rule is about meaning, so it is measured on the subject each frame declares, never on the
box the subject happens to occupy.

Rule 0 governs the rest: section 4 composes the object, section 5 cuts between objects, section 7 spends attention on it, section 8 sets words beside it.

---

## 1. What the study found

Five findings, each with the source that says it. Sources are numbered and listed in section 14.

**1. Easing is the one thing that is always right.** Every motion system I read agrees: nothing starts or stops instantly. Material, Carbon, Apple and the UX in Motion manifesto all build on acceleration and deceleration curves. Linear motion is the one thing every source calls wrong, except where the motion is genuinely mechanical (a scroll, a clock, a ticker) [S1, S3, S4, S6].

**2. Duration is a function of distance, not a taste.** Material scales duration with the area a transition covers so speed feels constant [S1]. Carbon says the same and gives a formula-based generator [S3]. Material's own pairs are: enter 400ms, exit 200ms, begin-and-end-on-screen 500ms for the expressive set, and 250/200/300 for the utility set [S1]. Exits are always shorter than entrances, because an exit needs less attention than what comes next [S1].

**3. One thing leads.** Every source that talks about choreography says the same thing in different words: one focal point per moment, one move that leads a beat, and everything else follows it. MotionWritten puts numbers on it: the secondary move travels half to two thirds as far and starts a moment later [S8]. Willenskomer calls the timing between related objects "offset and delay", and says grouping everything into one synchronized block tells the viewer the wrong thing about what is related [S4, S7].

**4. Irritation has a measurable floor.** Three independent limits: no more than three luminance flashes in any one second, where a flash is a pair of opposing changes of 10% or more of maximum relative luminance with the darker state below 0.80 (WCAG 2.3.1) [S10]; no sustained oscillation, especially near 0.2 Hz, and no motion in peripheral vision (Apple) [S2]; text contrast of at least 4.5:1, or 3:1 for large text (WCAG 1.4.3) [S11]. Those three give us an operational definition of "no visual irritation" instead of an opinion.

**5. Short-form is watched differently, and the first frame is the poster.** The hook is the first two seconds, and on Reels the first frame is the thumbnail by default, so a piece whose best moment is in the middle underperforms one whose first frame is already composed [S9]. Pacing is faster than broadcast, holds are shorter, and there is one attention point per frame [S9]. Text needs time to be read and must stay still while it is read [S8].

### 1.1 Where the sources disagree, and what we pick

**Springs or curves.** In May 2025 Material moved its components to a spring-based physics system and calls the easing and duration system legacy, though its own transitions page still uses the legacy system [S1]. MotionWritten argues for springs, "not curves", for the same reason: things speed up and settle [S8]. Carbon and Apple describe curves. **We pick curves as the default**, because our engine is deterministic HTML rendered frame by frame and every gate needs an exact frame count and a reproducible shape. We allow one spring, damping 1.0 (no bounce), only for objects that should feel physical: a card landing, something dropped, a toggle. One deliberate overshoot is allowed per film, at most 4% of the travel.

**How much may move at once.** Apple and Carbon both say: add motion purposefully, keep it unobtrusive, the best interface motion goes unnoticed [S2, S3]. Short-form practice says the opposite pressure: pace faster than broadcast, change something often, or the thumb moves [S9]. **We resolve it by separating count from amplitude**: few movers (never more than two), but frequent handoffs and cuts. Attention comes from change of subject, not from many things moving.

**Durations from UI or from film.** UI guidance tops out around 500ms, and film shots last 1 to 3 seconds. These answer different questions, so we keep both: motion inside a shot uses the UI tokens (100 to 700ms), and shot length is decided by the script and the beat (section 10).

**Linear motion.** Willenskomer says always ease [S4]. **We keep four linear exceptions only**: a scroll under a mask, a caret's steady travel while typing, a mechanical spinner or ticker, and a continuous ambient drift whose whole point is that it does not start or stop inside the shot.

**The safe area.** Meta's ads guide asks for 14% clear at the top, 35% at the bottom and 6% on each side of a 9:16 frame, which on 1080x1920 is 269px, 672px and 65px [S12, S13]. A looser box (bottom clear at 1480) circulates for organic Reels, where the interface is lighter. **We pick the conservative numbers for anything readable** and let motion and background use the full frame. See section 3.

### 1.2 The principles we take, and where each one lands

| Principle | What it means in our film | Rule |
|---|---|---|
| Easing [S4] | nothing starts or stops at full speed | 6.1 |
| Offset and delay [S4] | siblings start 2 frames apart, not together | 6.2 |
| Parenting [S4] | a dragged object follows its cursor with no lag | M3 |
| Transformation [S4] | a shape on screen becomes the next shot's shape | T2 |
| Masking [S4] | wipes reveal; elements do not fly in from nowhere | T3 |
| Cloning [S4] | repeating an element is a motif, and a motif has a limit | 10.5 |
| Parallax [S4] | three depth layers at 1.0 / 0.6 / 0.3 | 4.4 |
| Obscuration, dimensionality, dolly and zoom [S4] | depth and camera, and the camera is slower than the content | 4.4, 7.2 |
| Staging (Disney, via [S7]) | one focal point per shot, one idea per shot | 4.4 |
| Anticipation and follow-through (Disney, via [S7, S16]) | the 3-frame press before the reaction, the settle after the stop | 9 |
| Slow in, slow out (Disney, via [S16]) | the same thing easing already gives us | 6.1 |

---

## 2. Fixed identity, variable style

Fixed in every film, never varies:

- 9:16, 1080x1920, 60 fps final, H.264 yuv420p.
- Egyptian Arabic voice, Achird as generated, no speed change.
- One committed typeface, Arabic first, with Latin technical terms in the same line and in spoken order.
- Caption style: one wide line, dark shadow, no box, no punctuation.
- No progress bar, no yellow strip, no intro, no outro.
- No hand-drawn icons. Icons come from a library. Logos from the official source.
- No element on screen without a reason in the script.
- One background world per film, built in code from the film's idea, not from a reference.

Variable per film, and it must vary: the background world, the palette's two accents, the silhouette sequence, the transition mix, the micro-interaction set, the type sizes within the allowed scale.

---

## 3. Frame and safe area

Canvas is 1080 x 1920.

**Text box (hard).** Every readable element, every logo, every key object sits inside:

- x from 65 to 1015 (950 wide)
- y from 269 to 1248 (979 tall)

Those come from Meta's 14 / 35 / 6 percentages: 0.14 x 1920 = 269, 1920 - 0.35 x 1920 = 1248, 0.06 x 1080 = 65 [S12, S13].

**Motion box (soft).** Background, decorative shapes and travelling elements may use the whole frame, including the bands, because a band that is empty is a band that looks broken. Nothing that must be read or recognised may live below y 1248 or outside x 65 to 1015.

**Why the bottom is so tall.** Instagram stacks the profile row, the caption, the audio line and the action buttons over the bottom of a Reel. Anything important placed there is covered for most viewers. The same is true, worse, if the film is ever boosted as an ad, where the bottom band also carries the call to action.

**Frame 0 is the poster.** The first frame must be a finished composition: the primary line already on screen and readable at 25% scale, the focal object present, no empty band, no fade up from black, no half-built layout. This is also the thumbnail everywhere he posts it.

**No dead bands.** In any shot, no horizontal band taller than 288px (15% of the height) may be empty of content at the top or the bottom. If a shot has one, the composition is wrong, not the band.

---

## 4. Composition without the card

### 4.1 Banned

- A rounded rectangle, panel or fill behind a whole text block.
- A bordered frame of any kind.
- A translucent band spanning the full width behind text.
- A blurred "glass" card.
- Any shape whose edge the eye can find at 25% scale.

If you can see the scrim, it is a box with extra steps, and it fails.

### 4.2 Four contrast carriers, in order of preference

**C4, world contrast (use first).** Design the background so that a dark or light zone exists where the text will land. This costs nothing, never fails a frame, and is the only carrier that cannot look like a container.

**C1, glyph shadow.** Two layers on the type itself: `0 2px 6px rgba(0,0,0,0.45)` and `0 10px 32px rgba(0,0,0,0.30)`. For dark type on a light world, invert to a light halo. The shadow follows the letterforms, so it can never read as a box.

**C2, local glow.** A copy of the text, blurred 48px, at 30 to 40% opacity, in the film's key dark or key light, sitting behind the ink only. It lifts the letters off a busy background without drawing a shape.

**C3, local scrim (last resort).** A gradient, not a shape. Maximum opacity 0.45 at the centre of the text block, falling to 0 over at least 120px beyond the block's ink bounds. It follows the block's own shape: a radial ellipse for a two-line block, a linear gradient along the long axis for one line. No straight visible edge, no uniform rectangle.

### 4.3 Measurement

- Contrast is measured per frame, per word, against a 40px ring of background around that word's ink: worst case over the whole film must be at least 4.5:1.
- Type at 96px and above may go to 3:1, per WCAG's large-text allowance [S11]. Nothing smaller may.
- Aim for 7:1 on the primary line of each shot. That is the enhanced level in WCAG 1.4.6, and it is what makes type survive a moving background.
- Background luminance behind a text block must not swing more than 10% of maximum relative luminance while the text is held. That single rule keeps text legible and keeps the shot under the flash threshold at the same time.

### 4.4 Composition rules

- One focal point per shot, on a third intersection or the optical centre. Secondary elements take the opposite third.
- Minimum three depth layers: background field, mid object, type. Parallax between them: 1.0 / 0.6 / 0.3. The camera is slower than everything it watches.
- Every shot must touch or cross at least two of the four frame edges. Content that floats clear of every edge reads as a card even when there is no card.
- Symmetry when the idea is a statement, asymmetry when the idea is a process. Never symmetry by accident.

---

## 5. Transition grammar

Six transitions. Each has one job. The builder picks by the kind of change, not by taste.

| # | Name | Use when | Duration | Easing | What persists | SFX |
|---|---|---|---|---|---|---|
| T1 | Cut | New claim, no shared object or geometry | 0 frames | none | nothing | hard accent |
| T2 | Scale-through | The same object gains detail, or a shape on screen becomes the next scene | 24 to 30f (400 to 500ms) | INOUT | the shape | whoosh, rising |
| T3 | Mask wipe | Same idea, next clause, spatial progression | 18 to 24f (300 to 400ms) | INOUT | the edge | soft swipe |
| T4 | Lateral push | Peers: steps, options, list items, before/after | 20 to 24f (333 to 400ms) | INOUT | both layers, moving in unison, no fade | tick |
| T5 | Fade-through | Unrelated top-level change, no shared geometry | out 8f, hold 4f, in 12f | IN then OUT | the field colour | low swell |
| T6 | Handoff | One element continues across the change | 0f cut, the element keeps its velocity | inherits | the element | the same cue continues |

### 5.1 Rules on top of the table

- **At least one handoff (T6) in every four consecutive transitions.** Something must survive the cut: a shape, a colour field, a position, a moving object. This is what makes a film feel like one film instead of a slideshow of correct shots.
- **At most three scale-throughs (T2) per film.** It is the strongest move and it stops being strong if it is everywhere.
- **Never dissolve between unrelated ideas.** A slow crossfade between two unconnected thoughts reads as a mistake, not as smoothness. Cut, or find the shared element and hand off.
- **Never cut mid-word.** Cut on the word boundary that Whisper already gives us. Cut on a clause boundary when the sentence allows it.
- **Every transition's midpoint lands within 2 frames of an SFX onset.** The sound is part of the move, not decoration on top of it.
- **Nothing longer than 500ms**, except one hero transition per film at up to 700ms.

### 5.2 When a cut beats a move

Cut, do not move, when any of these is true:

1. The two shots share no object, colour field or geometry. A move would imply a relationship that does not exist.
2. The move would take more than 400ms and the sentence needs to land in under 300ms.
3. The voice hits a hard accent (a stressed word, a list item, a number) and the shot is about to change anyway.
4. The move would drag type across the safe box or across a region where the background is bright.
5. The previous two transitions were already moves. Three moves in a row reads as drifting; the cut resets the eye.

Move, do not cut, when the same object is still on screen and only its meaning changes. Cutting there breaks continuity the viewer was following, and continuity is the cheapest attention there is.

---

## 6. Timing and easing tokens

60 fps, so 1 frame is 16.7ms. Use frame counts in code and milliseconds in the doc; they are the same thing at this frame rate.

### 6.1 Curves

| Token | cubic-bezier | Use |
|---|---|---|
| `OUT` | `0.05, 0.7, 0.1, 1.0` | anything entering or landing (Material emphasized decelerate) |
| `IN` | `0.3, 0.0, 0.8, 0.15` | anything leaving for good (Material emphasized accelerate) |
| `INOUT` | `0.4, 0.14, 0.3, 1` | moves that begin and end on screen (Carbon expressive standard) |
| `SNAP` | `0.2, 0, 0, 1` | UI micro-motion: cursor, caret, toggle, press (Material standard) |
| `LINEAR` | none | scroll under a mask, caret travel while typing, mechanical loops, ambient drift |
| `SPRING` | damping 1.0 | physical landings only; one deliberate overshoot per film, max 4% of travel |

An exit that is temporary (the element comes back later) uses `INOUT` and ends at rest, so it reads as retrievable. An exit that is permanent uses `IN` and ends at peak velocity, so it reads as gone [S1].

### 6.2 Durations

| Token | Frames | ms | Use |
|---|---|---|---|
| `T0` | 6 | 100 | press feedback, toggle, caret step |
| `T1` | 10 | 167 | small element in, chip, label |
| `T2` | 15 | 250 | element move inside a zone, small expansion |
| `T3` | 24 | 400 | zone change, medium travel, enter a new composition |
| `T4` | 30 | 500 | full-frame move that begins and ends on screen |
| `T5` | 40 | 667 | one hero reveal per film, at most every 8 seconds |
| `T6` | 54 to 72 | 900 to 1200 | background field change, light shift, ambient |
| `EXIT` | 12 | 200 | default exit, accelerates away |

**Duration formula for anything not in the table:** `T = 100ms + 0.35 x distance_px`, clamped to 100 to 700ms. A 1080px travel gives 478ms (about `T4`), a 200px travel gives 170ms (about `T1`). This is how "scale duration with the size of the change" becomes a number instead of a feeling [S1, S3].

**Exits are 60% of the matching entrance, or shorter.** Entering needs attention; leaving does not [S1].

**Stagger:** 2 frames between siblings in a group, and the whole group finishes within 30 frames. A five-word line, staggered at 2 frames, lands in 10 frames plus its own duration, which is inside the half-second that MotionWritten gives for a staggered group [S8].

### 6.3 Holds

Text hold = `0.35s + 0.33s x words`, minimum 0.8s, plus 0.3s when the line carries the only instance of a number, a name or a command.

0.33 s per word comes from Arabic silent reading at 181 words per minute, from a meta-analysis covering 10 Arabic studies [S14]. Do not use the English 238 wpm figure for Arabic lines; it under-holds them by about a quarter.

---

## 7. The eye-pull budget

This is the section that answers "pull the eye without irritating it". Irritation is not a mood, it is one of the conditions below being broken.

### 7.1 Movers

An element counts as a **mover** if, inside any 6-frame window, it travels more than 12px, changes scale by more than 2%, or changes opacity by more than 10%.

- **One primary mover per moment.** The shot has one thing the eye is meant to follow.
- **Never more than two movers at once.** When there are two, they must be parented: one leads, the other starts 2 to 4 frames later and travels 50 to 65% as far [S8].
- **At most 4 motion events per second** in a shot, counting entrances, exits and changes separately. Cuts are not events; they are counted separately in 10.3.
- **At most 2 new elements per shot.** A third element means the shot is carrying two ideas.

### 7.2 Speed

- **Peak speed cap: 2400 px/s**, which is 40px per frame at 60 fps.
- **Hard cap: 3600 px/s**, and only for an exit.
- **Above 2400 px/s, apply motion blur at a 180 degree shutter**, which is 1/120s at 60 fps [S15]. Without it, fast elements strobe at 60 fps, and strobing is the most common source of "this looks cheap".
- The camera never exceeds 600 px/s, and is always slower than the thing it is watching [S8].

### 7.3 Flicker and noise

- **No more than 3 luminance reversals in any one second**, where a reversal is a pair of opposing changes of 10% or more of maximum relative luminance with the darker state below 0.80 [S10]. Target is 0.
- **No flashing area may cover more than 25% of a 10 degree field of view** in a single second. That is the area limit in the same standard [S10]. For a full-screen phone film the practical reading is: a flash that covers more than about a quarter of the frame is out, whatever its rate.
- **No 1-frame pops.** Every appearance and disappearance ramps over at least 6 frames. The only exception is a deliberate full-frame hit, at most one every 4 seconds, and it must change the whole frame, never blink one small element.
- **No random jitter.** Any element whose per-frame direction reverses without a named cause is noise. Every mover has a target and a curve.
- **At most one ambient oscillation in the frame**, at 0.5 Hz or slower, amplitude 4px or less. Nothing oscillates near 0.2 Hz, where people are most sensitive [S2]. Apple's warning is written for spatial interfaces, but the sensitivity it describes is a property of the eye, not of the headset.
- **No new mover starts within 80px of a frame edge**, unless it is entering from that edge on purpose. Apple's guidance for spatial interfaces warns that motion at the edge of the field of view is felt before it is seen; on a phone film the frame edge plays the same role, and a calm frame is the one where nothing is twitching at its border [S2].

### 7.4 The irritation test

Run these four questions on every moving element. Any yes, and the motion is cut or replaced.

1. Is it moving without a reason in the script?
2. Is it competing with the primary mover for the same moment?
3. Has this exact motion already appeared twice in this film?
4. Does it move while the viewer has to read something?

---

## 8. Text over motion

- **One line, seven words maximum** for captions. Five words maximum per line for explanatory text, two lines maximum per block.
- **Four type sizes per film**: caption 64px, body 56px, statement 96px, hero 140 to 200px. Nothing readable below 44px at 1080 wide.
- **Text is still while it is read.** No drift, no scale, no parallax, no letter-spacing animation during the hold. Text may arrive with motion; it may not keep moving.
- **Contrast 4.5:1 minimum every frame, 3:1 only at 96px and above, 7:1 target on the primary line** [S11].
- **Background behind a held line varies by less than 10% relative luminance.** This is both a legibility rule and a flicker rule.
- **Numbers and Latin terms keep their spoken position inside an Arabic line.** Bidi isolation, per the caption-order rule already in the project.
- **A number gets a bigger hold than its word count suggests.** Add 0.3s. The viewer is doing arithmetic, not reading.

---

## 9. Micro-interaction vocabulary

Ten interactions the engine must support. Each one exists because the script describes that action; none is decoration. A simulated interaction has to obey the physics of the real one, because the viewer knows exactly how a cursor presses a button.

All ten are simulated direct manipulation, so they follow the same law: the cause is visible before the effect. A cursor arrives, then the press happens. A finger swipes, then the list moves. Nothing changes by itself.

| # | Interaction | Timing | Easing | What actually moves | Sound | Never |
|---|---|---|---|---|---|---|
| M1 | Typing caret | 45ms per character; caret solid while typing | LINEAR per character, SNAP for the caret | 4px caret, line height, 90% text colour; blinks 500ms on / 500ms off only when idle; holds 300ms after the last character then fades over 6f | one soft tick per 2 to 3 characters, one closing tick on the last | blink while typing; type faster than 30ms/char; a caret that changes width |
| M2 | Cursor click | arrive 10f, press 3f, release 5f | SNAP | cursor travels 120 to 200px and decelerates into the target; press scales it to 0.92; the target responds within 2 frames | click, then a small confirm | a click with no visible target reaction; a cursor that jumps |
| M3 | Drag | follows 1:1, drop settles in 6f | LINEAR while held, OUT on drop | object is parented to the cursor with 0 lag, tilts 1 to 2 degrees into the direction of travel, settles with at most 2% overshoot | soft scrape, then a landing tap | rubber-banding that overshoots more than 2% |
| M4 | Toggle | 8f | SNAP | knob travels, track colour crossfades in the same 8f, no overshoot | two-part click | a toggle that bounces |
| M5 | Scroll | 600 to 1400 px/s, decelerating over 12f at the end | LINEAR under the mask, OUT at the stop | content moves under a fixed mask; the mask edge is a frame edge or a 40px feather | continuous soft roll | a scroll that starts from rest inside the shot |
| M6 | Hover | 6f | SNAP | scale to 1.02 or a 1px outline; nothing else | none, or a faint tick | a colour flash |
| M7 | Selection | 8f | SNAP | selected item settles with a 1px shift; everything else dims to 60% over 12f | one tick | selecting two things at once |
| M8 | Press and release | down 6f, up 9f | SNAP | scale to 0.96 and back, no overshoot; the label or state crossfades over 8f | one click | a button that moves while its label changes |
| M9 | Copy | 14f | INOUT | the copied line flies 200px toward the clipboard, scaling to 0.6 and fading in the last 4 frames | a short paper flick | a "copied" confirmation larger than the thing copied |
| M10 | Swipe | 16f | INOUT | 240px travel with a 6f rubber band at the end | one soft whoosh | a swipe with no visible finger or thumb |

Rules that cover all ten:

- **One micro-interaction per shot may be new.** A second one may continue from the previous shot, but it does not get introduced.
- **The cause is on screen.** A cursor, a finger, a key, a tap. No invisible hands.
- **Each one gets its own SFX cue, at its exact moment.** The sound is designed with the motion, not laid over it.

---

## 10. Variety without chaos

Variety comes from a rotating set of silhouettes and vectors. Chaos comes from breaking the rotation. So the rotation is a rule.

### 10.1 Silhouette classes

| Code | Silhouette |
|---|---|
| A | Full-bleed object, fills the frame, cropped by the edges |
| B | Single object centred with air around it |
| C | Asymmetric, object on one third, type on the other |
| D | Diagonal split, two elements across a diagonal |
| E | Vertical stack, three to five bands top to bottom |
| F | Radial or orbit, elements around a centre |
| G | Edge-anchored, bleeds off one or two edges |
| H | Type as image, words fill the frame |

Rules: no two consecutive shots share a class; at least four different classes in any five consecutive shots; no class appears more than twice in any six.

### 10.2 Motion vectors

Eight entry directions. No two consecutive shots enter from the same direction. A shot may enter from the direction the previous one exited toward, which is continuity, at most once every four shots.

### 10.3 Cut rhythm

- Shot length 0.8s to 3.0s, average 1.4s.
- Never two cuts closer than 0.4s.
- Never more than three cuts in any 2 seconds.
- Fast, fast, hold: two short shots then one long one is the rhythm that reads as intentional. Even pacing reads as a template [S8].
- **The opening has one hard number and one target.** Hard: speech inside the first 1.0 s, because that holds in every
dataset we have (98% of 834 verified breakout openings across 35,066 YouTube Shorts start speaking inside 1.0 s, median
first word 0.0 s) [S17]. Target: the first cut lands around three and a half seconds (median launch-film first cut 3.5 s
in the same study) [S17]. The target is a target, not a gate, because the size of any gain from cutting faster turns out
to depend on the niche and for our class it is nothing (10.3.1) [S18].
- **Do not cut faster by default to hold attention.** Match the pace to what is on screen: a shot lasts as long as its
object needs to be read, and the pace comes from the change of subject, not from shortening every shot [S18].
- **Caveat on all of it:** these are correlations in other people's samples, not causes measured on our films. The Shorts
sample is talking-head local-service channels, so only the timing transfers, not the content findings, the niches or the
hook wording. The statement-beats-question split in the same study describes the breakout sample and is not a rule here.
Tokens: `rhythm.opening`.

### 10.3.1 What the pacing datasets actually say

Three datasets touch the opening. None of them is about education content on our kind of film, so the rule is written to
survive that, not to hide it.

| Dataset | What it measured | What it found | What it cannot say |
|---|---|---|---|
| [S17] 35,066 YouTube Shorts, 146 channels, 834 breakout openings, 183 openings audited | first word and first visual cut | 98% speak inside 1.0 s, median first word 0.0 s, median first visual cut 2.53 s, 31% cut inside 2 s | talking-head local-service channels, not our class; the content findings do not transfer, only the timing |
| [S17] launch films inside the same study | median first visual cut | 3.5 s | a small subset with no niche split |
| [S18] Blossom's library: 52,609 short-form videos, 9,141 of them fast-cut (a shot change every one to two seconds) | views against each account's own usual views | fast cuts 2.11x vs 1.78x typical, about +19%; by niche: business +27%, comedy +15%, beauty +5%, fitness -1%, education -2%, food -13% (education 5.25x on 508 videos against 5.38x on 2,873) | a vendor's own library, observational, no causal claim and no platform split published; a 2% gap is inside noise |

What survives all three: the first second carries something, pace matches what is on screen, and a first cut near three
and a half seconds is sane for a film of our length. What does not survive: a required first-cut window of 2.5 to 3.5
seconds presented as if it had been measured for our class. For education the measured effect of cutting faster is -2%,
so the earlier window was overfitting one sample and is withdrawn.

### 10.4 Palette and depth

- One background family plus two accent colours per film.
- Accents cover at most 15% of the frame area.
- One accent may be high chroma; both may not.
- Three depth layers minimum, parallax 1.0 / 0.6 / 0.3.

### 10.5 Anti-repetition gate

Each shot gets a signature: silhouette class + entry vector + transition in + transition out. If any signature appears a third time in one film, the gate fails. Two is a motif; three is a template.

---

## 11. Per-shot checklist

The builder fills this before rendering, and the gates check it after.

1. The script line or lines this shot serves, with word timings.
2. The idea of the shot, written in ten words or fewer.
3. Focal point and silhouette class.
4. Motion event list with frame numbers. Count must be 4 or fewer per second.
5. Transition in and out: type, duration, what persists.
6. Text: word count, computed hold, contrast measured against the local background.
7. Safe box check: all readable content inside x 65 to 1015, y 269 to 1248.
8. Ink-bounds check on every SVG and icon: drawn ink against the element box.
9. Fill check: no empty band over 288px, content crosses at least two edges.
10. SFX cue for every motion event, logged in the registry.
11. Motion blur applied wherever per-frame displacement exceeds 40px.
12. Reason check: every element traces to a script line.

---

## 12. Gates

These run on the rendered frames, in CI, and fail the build.

| Gate | Pass condition |
|---|---|
| `contrast` | every text block, every frame: worst-case local contrast at least 4.5:1, or 3:1 at 96px and above |
| `flash` | no more than 3 luminance reversals of 10% or more in any 1s window; no reversal over 25% of frame area |
| `speed` | no per-frame displacement above 40px without motion blur; none above 60px at all |
| `safe-area` | all readable content inside x 65 to 1015, y 269 to 1248 |
| `ink-bounds` | every SVG and icon: drawn ink does not touch or cross its element box |
| `fill` | no empty band over 288px at the top or bottom of any shot; at least two edges touched |
| `variety` | silhouette and vector rotation rules hold; no signature three times |
| `hold` | every text block still for its computed hold time |
| `movers` | never more than 2 movers at once; no more than 4 motion events in any second |
| `reason` | every element in the shot has a script anchor in the shot file |
| `pops` | no element appears or disappears in under 6 frames, except one full-frame hit per 4s |

**Planned, not built.** One gate is named here and not implemented, so the build does not yet fail on it:

| Gate | Pass condition | State |
|---|---|---|
| `object` | every shot file names its object and the word in the line it answers to; a shot with no object, or one whose object the same beat could swap for another line's, fails | not built |

It is the one check that would have caught the circle inside a circle, and it cannot be a pixel measurement: it is a claim about meaning, so it needs the shot file to declare the object and the gate to hold the declaration against the sentence. Recorded in `docs/defects/register.json` under `planned_gates`.

Two of these are new and worth naming: `ink-bounds` exists because the OpenAI mark was clipped by its element box, and it is the same class of check as the text-bounds gate we already have. `fill` exists because frame 0 had a card and empty air where the composition should have been.

---

## 13. Token file

Drop this in as `style.tokens.json` and have the engine read it, so the numbers live in one place.

```json
{
  "canvas": { "w": 1080, "h": 1920, "fps": 60 },
  "safe": { "x1": 65, "x2": 1015, "y1": 269, "y2": 1248, "deadBand": 288 },
  "easing": {
    "out":   [0.05, 0.7, 0.1, 1.0],
    "in":    [0.3, 0.0, 0.8, 0.15],
    "inout": [0.4, 0.14, 0.3, 1],
    "snap":  [0.2, 0, 0, 1]
  },
  "duration": { "t0": 6, "t1": 10, "t2": 15, "t3": 24, "t4": 30, "t5": 40, "t6": 60, "exit": 12 },
  "durationFormula": { "base": 100, "perPx": 0.35, "min": 100, "max": 700 },
  "stagger": { "siblings": 2, "groupMax": 30 },
  "limits": {
    "peakSpeed": 2400, "hardSpeed": 3600, "cameraSpeed": 600,
    "moversMax": 2, "eventsPerSecond": 4, "newElementsPerShot": 2,
    "flashesPerSecond": 3, "minInOutFrames": 6,
    "oscillationHz": 0.5, "oscillationPx": 4, "edgeNoStartPx": 80
  },
  "text": {
    "holdPerWord": 0.33, "holdBase": 0.35, "holdMin": 0.8, "holdNumberBonus": 0.3,
    "sizes": [56, 64, 96, 140], "minSize": 44,
    "contrast": 4.5, "contrastLarge": 3.0, "contrastTarget": 7.0
  },
  "rhythm": { "shotMin": 0.8, "shotMax": 3.0, "shotAvg": 1.4, "minGap": 0.4, "maxCutsPer2s": 3 }
}
```

---

## 14. Sources

All read on 19 December 2026. Each was fetched, not recalled.

- **[S1]** Material Design 3, Easing and duration, tokens and suggested pairs. https://m3.material.io/styles/motion/easing-and-duration/tokens-specs and https://m3.material.io/styles/motion/easing-and-duration
- **[S2]** Apple Human Interface Guidelines, Motion. https://developer.apple.com/design/human-interface-guidelines/motion
- **[S3]** IBM Carbon Design System, Motion. https://www.carbondesignsystem.com/building-blocks/foundations/motion/overview
- **[S4]** Issara Willenskomer, Creating Usability with Motion: The UX in Motion Manifesto. https://uxmag.com/articles/creating-usability-with-motion-the-ux-in-motion-manifesto
- **[S5]** Material Design 3, Motion physics system (springs, M3 Expressive). https://m3.material.io/styles/motion/overview/how-it-works
- **[S6]** Material Design 3, Transitions and transition patterns. https://m3.material.io/styles/motion/transitions/transition-patterns
- **[S7]** Toptal, A Guide to Motion Design Principles. https://www.toptal.com/designers/ux/motion-design-principles
- **[S8]** MotionWritten, Motion principles. https://motionwritten.com/learn/docs/principles/
- **[S9]** Ellie Motion, Short-Form Animation for Social Media: Making Every Second Count. https://elliemotion.com/journal/short-form-animation-for-social-media-making-every-second-count
- **[S10]** W3C WAI, Understanding SC 2.3.1 Three Flashes or Below Threshold. https://www.w3.org/WAI/WCAG22/Understanding/three-flashes-or-below-threshold.html
- **[S11]** W3C WAI, Understanding SC 1.4.3 Contrast (Minimum). https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- **[S12]** Gang4, Instagram safe zone for ads, reading Meta's Ads Guide on 20 Nov 2026. https://gang4.io/en/blog/meta-ads-safe-zones
- **[S13]** AdRoast, Instagram Safe Zone: Story, Reels and Feed Margins. https://www.adroast.ai/blog/instagram-safe-zone
- **[S14]** Reading speed, WPM by text type and language (meta-analysis of 190 studies; Arabic 181 wpm silent). https://howrare.me/library/reading-speed
- **[S15]** 180 degree shutter rule and motion blur at 60 fps. https://www.reddigitalcinema.com/red-101/shutter-angle-tutorial
- **[S16]** Adobe, Redesigning the 12 Principles of Animation for Motion Design. https://blog.adobe.com/en/publish/2016/11/08/redesigning-the-12-principles-of-animation-for-motion-design
- **[S17]** David Pavlov, What 35,066 YouTube Shorts taught us about the first 2.5 seconds (35,066 Shorts, 146 channels, 834 breakout outliers, 183 openings audited). https://dev.to/david_pavlov/what-35066-youtube-shorts-taught-us-about-the-first-25-seconds-18fk — read 19 December 2026.
- **[S18]** Blossom Team, Do Fast Cuts Get More Views? Blossom Data by Niche (52,609 short-form videos, 9,141 fast-cut, compared with each account's usual views). https://blossai.com/blog/fast-cutting-reach-by-niche — read 20 December 2026.
