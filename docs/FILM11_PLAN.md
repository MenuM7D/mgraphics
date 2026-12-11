# film11 — the whole film as stage objects

Started after the tray pilot (v5) was approved on the still. Everything below is decided; what remains is
building the seven beats in the new template and rendering once.

## The object model

One object on stage at a time. It enters as a card, morphs to the shape the beat needs, and leaves by
morphing back. Morphs are 0.40-0.87 s, median 0.67 (measured off the reference), and parts arrive 0.8-1.2 s
apart, never all at once. A part appears only when the voice names it.

Shapes in play: card (400x400, r=64) -> tray (760x520) -> window (760x460) -> phone (420x760) -> stack.

## Beats

1. The question: a phone object. The play button toggles to pause on press and a ring runs while it plays.
   The button and the ring are one part; the ring's sweep is driven by the voice envelope, not a timer.
2. The languages: a window object. The chips row shows the languages the app answers in, with the Arabic
   chip in purple and a `+9` chip at the end so the row reads as "many", not as two.
3. Record or upload: the approved tray_pilot5 object, moved in whole. No changes.
4. The transcript: the tray morphs to a window; the lines arrive one by one, each line a part.
5. Two rows: the window becomes a stack of two rows, the second one pushing the first down.
6. The timestamps: the stack becomes a window again with the time marks scanning across.
7. The end card: everything collapses back to a card with the mark.

## Fixes carried from the owner's notes

- A chip's ink is #171211 at 28px or larger. A small grey chip on cream is unreadable and was rejected.
- The tray never sits empty: whatever the beat is about fills the well.
- The meter and any bar stay at least 60px from the object's edge so it does not read as a border.
- No card is ever empty, and no two sentences dissolve over each other in the same box.

## Icons

Lucide v1.89.0, ISC, vendored under `projects/reel_ref_clone/assets/icons/`, inlined with
`stroke="currentColor"`. The library is the default; hand drawing only for a simple shape whose form is not
in doubt. See docs/SCENE_OBJECTS.md section 6.

## Audio layers (owner's instruction of 15:50, which reverses the morning's "delete the music")

Voice on top, SFX above the music bed, music at the bottom: music at -34 dBFS, ducking to -40 under speech,
SFX at their current levels. The report must show the measured level of each layer and prove no SFX sits under
the bed. The track is chosen from a free catalogue and recorded in docs/SFX_REGISTRY.md with its licence.

## Render recipe (learned the hard way)

`render.py --start A --end B` writes A..B-1 and clears its output directory on start, so:

- render each chunk into its own directory, never twice into the same one;
- the end index is exclusive, so a 360-frame clip is 0-180 and 180-360;
- concatenate the chunks by frame number before encoding, and count the frames before you encode.

At 60 fps this page renders at about 1.9 frames per second, so 360 frames is two chunks of about 97 s each.
The film is 2160 frames, which is 12 chunks and roughly 19 minutes of rendering.
