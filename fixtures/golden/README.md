# golden fixture

One real film, 1.5 s, rendered from `projects/shopping3/film.html` and encoded the delivery way (1080x1920, 60 fps,
h264/yuv420p, AAC). It exists so `gates/deliverable_gate.py`, `gates/no_progress_gate.py` and `gates/motion_rate_gate.py`
measure a real file on every CI run instead of standing down because no film in the repo has an encoded output.

The window is frames 300-389 of the film (5.00-6.50 s), not the opening: the first 1.5 s is a still hold, and a motion
measurement on it read 29.0 pictures a second while measuring nothing. The declared moving band is in
`gates/motion_rate.json`; on this file the picture changes 53.3 times a second there.

- `master.mp4` - the encoded film. It is a fixture, not a delivery.
- `build/timeline.json` - the timeline it was built on, so the gate can check the duration against it.
- `build/render-provenance.json` - the delivery record: mode `delivery`, 90 frames. Without this file the gate refuses
  any mp4, which is what stops an `--eval` run from ever producing something that ships.

A full render of a whole film stays an optional separate workflow; this fixture is the cheap, honest subject that keeps
the deliverable gate alive in every run.
