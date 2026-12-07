# Motion rules (from the eight reference films, Dec 7)

**Where the numbers actually live:** `projects/_starter/style.json` is the channel file every build reads
(fonts and sizes, palette, caption, effects, frame, export). If a rule here and a number there disagree, the style
file wins and the rule is the explanation. These are findings, not preferences. Each one is stated with the measurement that justifies it and the film that
proves it; the films and their frame-by-frame studies live in `studio/reference-films/` (`INDEX.md` is the way in).
Read this before designing scenes for any motion-graphics video in this repo.

## M1 · One dominant element per frame, at the scale the references actually use

Measured across the eight: the hero type runs **6% to 16.5% of frame width** (03 paper-ink: 16.5%; 02 dark-glow:
13.5%; 07 cream-dark: 6%), and where the hero is a product or an interface it fills **80-90% of frame width**
(01 floating-ui, 06 app-walkthrough). Everything that is not the hero sits at 3-7% of width.

The failed mcp_hub cut had no hero: its loudest element was a 28 px rail (2.6% of width) and its captions were
40 px (3.7%), with screenshots at 430 px on a 1080 frame (40%). **Minimum for a hero: 6% of frame width for type,
75% for a product or interface.** A frame that cannot name its hero in one sentence is not designed yet.

## M2 · Beat length 1.5-2.5 s, and the cut is the default transition

Measured: 04 red-black cuts 32 times in 55.5 s (**1.7 s** average beat); 06 app-walkthrough cuts 24 times in
35.2 s (**1.5 s**). The two that barely cut pay for it with continuous motion: 01 moves the camera and slides
cards for 16.8 s with one cut; 07 has **zero** cuts and keeps measured frame-to-frame motion at 5.3 against a set
mean of about 20, i.e. it is five times calmer than everything else.

The failed cut ran 5-12 s per scene with no cut and no camera move, the slowest and stillest structure in the set.
**A scene longer than 2.5 s needs a cut, a camera move or a new element arriving; silence in the frame is a defect.**

## M3 · Continuity is carried by light, not by a set

05 studio-3d puts a different object in every beat on an infinite floor and holds the film together with one light
rig. 04 holds many photographs together with one grade. 03 holds three unrelated worlds together with one accent
colour. None of the eight uses a single recurring room.

The failed cut used one workshop wall and one bench for ten scenes, which is the one device the references do not
use. **Fix the light (rig, direction, grade, accent) across beats, and let the place change.**

## M4 · Depth is built explicitly in every beat

Each of the eight builds depth with a named device: drop shadow per card (01, 08), a warm glow behind the type
(02), a giant ghost word behind everything at 12% contrast (07), a 3D floor with a contact shadow (05), stacked
screens at different scales (06). None of them relies on a flat painted wall.

**Every beat names its depth device. "The background is a wall" is not a depth device.**

## M5 · No unfilled region in any frame

Ground share across the eight runs from **1% (02) to 69% (08)**, so the rule is not "no background". In every one
of the eight, something crosses the frame edge in every beat, so the eye never has an empty area to rest on.

**A frame is full-bleed when its edges are occupied, not when its centre is.**

## M6 · A different world per video, with its own intro and outro

Eight videos, eight palettes, eight grounds, nothing reused; and none of them opens or closes on a fixed brand
sting. For a video with no character there is nothing for a fixed sting to mean.

**Every video invents its own world and its own opening and closing beat. No shared stage, no shared bookend.**

## M7 · Type discipline: two sizes far apart, never a middle size

04 uses only two: headlines at 10-14% of frame width and small lines at 3.5-4.5%, with nothing between them. 02
does the same at 13.5% and 4-5%. The gap is what makes the small type read as a whisper and the big type as a
shout.

**No third size competing with the hero. If a label needs a middle size, it is not a label, it is a second hero.**
