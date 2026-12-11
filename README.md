# mesh3arf-motion

No-character motion graphics in Egyptian Arabic. 1080x1920, 60 fps, one bespoke code-generated world per video.

## Make a video

    python3 make_video.py projects/starter

That is the whole command. Point it at a project directory and it generates the config from that project's
`gen_config.py` if it has to, then runs audio, build, render and encode. Output lands in
`projects/<name>/out/<name>.mp4`.

A new video starts from the starter:

    python3 tools/new_project.py my_video

then put the narration in `projects/my_video/audio/a1.wav`, the words in `script/s1.txt`, edit the world and the
scenes in `gen_config.py`, and run the same command on `projects/my_video`.

## Before a beat is designed

- `docs/STYLE_LOCK.md` - the locked style: every band, transition, caption and type number, measured on the film the
  owner approved on 2026-12-10. Read this first; a new film is built on it and checked against it.
- `docs/BEAT_CHECKLIST.md` - twelve measured lines a beat has to pass before it enters a build.
- `docs/archive/MOTION_RULES.md` - archived; why each number, with the film that proves it. The rules themselves are in the style lock.
- `projects/starter/style.json` - the channel numbers: layout bands, fonts and sizes, palette, caption, transitions,
  frame, export. Every build reads it. If a rule and this file disagree, the file wins and the rule explains.

## What is in here

    engine/                 the renderer and the motion library
    tools/                  the pipeline tools
    docs/                   the standard: rules, checklist, style log, toolchain
    projects/               one directory per video, plus _starter and the starter smoke project
    studio/reference-films/ the eight studied films, their frame-by-frame studies, INDEX
    out/                    exports: every finished mp4 is copied here

A video lives in `projects/<name>/`: `gen_config.py` (the world and the scenes), `style.json` (the channel file),
`audio/`, `script/`, `build/` (generated), `out/` (the encode).

## What is not here yet

The gates that exist here run and block the render. A check this repo does not have is named by the build, never
silently passed.

The starter now builds the locked style: the cream ground of the approved film, the 728 x 383 card on the
36.5-56.4% band, the karaoke caption pill at 71.5%, and a sequential cross-fade at every beat boundary instead of a
cut. `docs/STYLE_LOCK.md` is the authority; `docs/STYLE_LOCK_CHANGES.md` lists what was removed because it still
taught the old grammar.

## The library and the register (2026-12-11)

The corrected film is the baseline. `library/` holds the components it built, taken apart from its own HTML, with a
contract per component and a round-trip check (`python3 library/check.py`) that proves the library is the film and not
a redrawing of it. `gates/library_gate.py` fails a film that invents a component instead of adding one. `docs/DEFECTS.md`
is the register of every defect that was actually caught, and `gates/defects_gate.py` fails preflight while any row is
open. One command measures a film against all of it: `python3 gates/preflight.py --project <project>`.
