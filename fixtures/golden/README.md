# golden fixture

One real film, 1.5 s, rendered from `projects/shopping3/film.html` and encoded the delivery way (1080x1920, 60 fps,
h264/yuv420p, AAC). It exists so `gates/deliverable_gate.py` measures a real file on every CI run instead of standing
down because no film in the repo has an encoded output.

- `master.mp4` - the encoded film. It is a fixture, not a delivery.
- `build/timeline.json` - the timeline it was built on, so the gate can check the duration against it.
- `build/render-provenance.json` - the delivery record: mode `delivery`, 90 frames. Without this file the gate refuses
  any mp4, which is what stops an `--eval` run from ever producing something that ships.

A full render of a whole film stays an optional separate workflow; this fixture is the cheap, honest subject that keeps
the deliverable gate alive in every run.
