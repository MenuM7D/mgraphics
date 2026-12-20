# What is left before this film can ship

Written 20 Dec 2026, with beats 1, 2, 3, 6, 7, 8, 9 drawn and beats 4 and 5 held on the owner's answer about the wall.
The order below is the order it has to happen: nothing after the mix can be done before it, and the gates come last
because they measure the finished file.

## 1. Beats 4 and 5 (blocked on the owner)

Held. The wall behind the phone is the subject of those two beats and it is not decided yet. Nothing is drawn for
them; the build leaves a page that says so. The moment the answer lands, it is one build: two beats drawn, the cut
table re-checked, the plan regenerated.

## 2. The mix (can be done now, but it is the film's clock)

- `take.wav` (24000 Hz mono, 23.88 s) is the clock. Every cut already sits on the first word of its clause from
  `alignment.json` (42 words, CTC 20 ms), and picture and cue table read the same `cut_table.json`.
- Voice: the take, cleaned, sitting under the picture. The dry reading is 38% silence by design and is not cut.
- Bed: the room tone under the whole film.
- Cues: 18 cues from `build/motions.json`, through `engine/sfx.py`, at the cue times the plan already carries.
- Ducking: the bed under the voice, measured, not assumed.
- Master: through `engine/limiter.py` and `sfx.master`, which refuses a master that does not correlate with its mix
  (r >= 0.90). This is the bug that cost the last film a rebuild; it cannot happen silently now.
- Then `gates/voice_gate.py`: the delivered mix against the take, with the wrong-clock control printed beside it.

## 3. The render

`python3 render.py --html film.html --dur 24.38 --fps 60 --out build/frames`, then encode to 1080x1920 60 fps.
`render.py` is the only writer of `build/render-provenance.json`; a film with no provenance record fails
`deliverable_gate` by design. Film one shipped without one and cannot get one retroactively.

## 4. The gates

Full preflight, then the ones that need a finished file: loudness, deliverable, sync (onset vs motion, scale-invariant),
cue offset (measured at the file's own rate, against `build/audio.m4a`, not `mix.wav`).

## 5. Three gates are red right now, and they are not picture work

- **header**: the film draws the handle `@mesh3arf.official` with no accent dash, and declares no `--accent` anywhere.
  The owner's decision of 2026-12-12 was the handle plus a short accent dash taking each film's `--accent`. Either the
  dash is missing from this film or the decision has changed. Needs the owner's word; it is a composition change.
- **strings**: the gate reads `scenes/*.html`, and this project renders one `film.html`, so it measures zero strings
  and fails on "a pass over nothing is not a pass". The question it exists to ask - is every Arabic string on screen
  approved? - has never been asked of this film. The nine captions are the owner's own words from the approved plan.
- **variety**: 8 of 18 cues are the same `swish` family, 44% against a 40% ceiling. Real finding. Fixing it means
  changing the family of two cues in the plan, which is a sound decision, not a picture one.

Nothing renders while preflight is red: `render.py` refuses, and there is no override, on purpose.
