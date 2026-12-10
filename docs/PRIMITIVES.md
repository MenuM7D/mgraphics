# Primitives

The four things a beat is built from. Each is one mechanism with the numbers it was measured at, so a beat declares
what happens and the build decides how long it takes. Provenance for every number is
the study of the ninth reference film, unless it says otherwise. That study is not in this repository.

## 1 · The world

A drawn ground that is the same before the first card and after the last: cream paper, a faint grid, outlined clouds,
small dots, a squiggle, all at the edges and all static.

- It lives in `index.html` inside the root composition, as `.world` with `.grid`, `.cloud`, `.dot`, `.squiggle`.
- It never animates. Measured in film 09: not one frame in 33 s where the border moves while the centre is still, so
  what holds a viewer is a world that does not change under them, not a background with a life of its own.
- The palette is `palette.channel_default` (cream #F9F5ED, ink navy #1A2240, warm orange #DE764F). The night ground is
  `palette.dark_world`, a named alternative, not the default.

## 2 · The card

`class="card"` is the unit every beat is made of: white fill, 3 px navy outline, 28 px radius, a soft shadow under it.
The shadow is what puts it on the ground instead of floating over it. `class="chip"` is the dark label that carries a
name; `class="shadow-ellipse"` is a contact shadow for something that falls. All three are in `hyperframes/css/base.css`
so a beat does not redraw them.

## 3 · The chain

Something with weight falls onto something else and that thing answers. Declared as JSON in the scene:

```html
<script type="application/json" id="chain">
{"actor": "#badge",
 "shadow": "#badge-shadow",
 "fall": {"from": -940, "duration": 0.45},
 "targets": [{"el": "#card-b", "reaction": "tilt",     "delay": 0.08, "duration": 0.60},
             {"el": "#card-a", "reaction": "collapse", "delay": 0.50, "duration": 0.90}]}
</script>
```

- `hyperframes/js/chain.js` builds the timeline. `engine/hfbuild.py` loads it in every composition and appends the
  binding after the beat's own script, so the scene writes no animation code: declaring the block is the whole job.
  `engine/chain.py` gives the beat its length in the timeline step, so
  the audio mix and the starts are computed with the chain in them.
- Timings, all measured: the fall accelerates (gravity, settling on the last frame), the contact squash is 0.12 s, a
  reaction starts 0.06-0.6 s after the impact and takes 0.5-0.7 s, and the beat is fall + slowest reaction + settle.
- A chain lengthens a narrated beat and never shortens one: the narration is the floor.
- Reactions: `tilt` (rotates and drops), `knock` (pushed sideways), `collapse` (falls flat), `squash` (compresses).
- The contact shadow is part of the primitive: it tightens on the approach and releases on the impact frame.
- A mounted composition does not keep its JSON `<script>`, so the build injects the spec as `window.CHAIN_SPEC`.

Not done yet, said plainly: reactions are timed from geometry rather than collision-tested, so a fast target can pass
through a neighbour's corner; the actor stops dead at contact instead of transferring momentum; and nothing breaks
into pieces - `collapse` rotates the card as one piece.

## 4 · The interaction

The chain gave a beat a fall and a reaction, and it read as random, because nothing said what was hit or why anything
moved. The interaction says both, and makes the consequence the point:

```html
<script type="application/json" id="interaction">
{"actor": "#chip", "fall": {"from": -760, "duration": 0.34}, "contact": "#card-m",
 "consequence": {"sink": 22,
                 "reflow": [{"el": "#status", "y": 22}],
                 "state":  [{"el": "#status", "fill": "accent", "ink": "#FFFFFF", "duration": 0.20}],
                 "then":   [{"el": "#card-r", "topple": {"angle": 11, "delay": 0.34, "duration": 0.72}}]}}
</script>
```

- `actor` falls with gravity and squashes on contact; `contact` is what it lands on.
- `sink` is the thing that was hit giving under the weight and staying down. `reflow` carries whatever is attached to
  it along, so nothing floats free of its container. `state` changes fill, ink, border or opacity and keeps the change.
  `then` passes the force to what touches it next.
- `engine/interact.py` refuses an interaction with no consequence, or one that names an element the composition does
  not define, at build time. `engine/hfbuild.py` loads `hyperframes/js/interact.js` in every composition and appends the
  binding, so the scene writes no animation code.
- The beat's length is the fall plus the consequence plus the settle, and the audio step lengthens to it, never shortens.
- **A consequence has to show on the file.** The beat names `consequence_region` in its config (`[x,y,w,h]`) and the post
  step measures frame-to-frame change there between contact and the end of the consequence; a region that does not move
  fails the render. `projects/interaction-demo` is the two-beat proof: beat 1 measures peak 23.45 (23 of 71 frame pairs),
  beat 2 peak 16.10 (9 of 53), and the same measurement on an empty region reads 0.00.


## 4 · The handoff

The transition between beats is the build's, not the beat's: over the last 0.22 s of a beat its layer shrinks to a
point at frame centre, and the next grows out of that point over 0.23 s. The world does not move, so the fixation point
and the world are continuous and the viewer never re-enters a place. No beat writes its own transition, and there is
no cut between beats in the default grammar.

Measured in film 09: 0.3-0.5 s handoffs, only 3 hard cuts in 33 s, and those land at the instant the card layer is a
dot on cream, so the cut has nothing to break.

## Captions

A caption line under the card, one or two lines, and it may change inside a beat so it can extend with a chain. The
colour is the palette ink when the ground is light and white when it is dark: a caption colour is a contrast decision,
not a style choice. Write one in `style.json` only to override that.

## What a new film still declares

Its cards and their layout inside each beat, the chain JSON where a beat is a consequence, its captions and narration,
and a palette pick only if it leaves the default.
