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

- `docs/BEAT_CHECKLIST.md` - twelve measured lines a beat has to pass before it enters a build.
- `docs/MOTION_RULES.md` - why those numbers, with the film that proves each one.
- `projects/_starter/style.json` - the channel numbers: fonts and sizes, palette, caption treatment, effect set,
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

The starter builds in the cream world measured from the ninth reference film: a drawn ground that never
moves, cards that hand off by shrinking to a point, and a chain primitive for things that fall on other
things. The night ground is kept as `palette.dark_world`.
