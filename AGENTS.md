# AGENTS.md: read this first

This repo makes no-character motion-graphics videos in Egyptian Arabic: 1080x1920, 60 fps, one bespoke world per
video. No character, no preset background, no fixed brand bookend.

## Read in this order

1. `docs/BEAT_CHECKLIST.md` - the twelve lines a beat must pass. This is the gate.
2. `docs/MOTION_RULES.md` - the measurement and the proving film behind each line.
3. `projects/_starter/style.json` - the channel numbers: fonts and sizes, palette, caption, effects, frame,
   export. Every build reads it. **If a rule in docs/ and a number in style.json disagree, style.json wins and the
   rule is the explanation.**
4. `docs/SOURCING.md` - a film that names a thing shows the real thing and logs where it came from; the lint refuses
   a named product, model, company or benchmark with no sourced image and no provenance line in the project's
   `SOURCES.md`.
5. `docs/SOUND.md` - the CC0 sound library, how a cue is earned, and the variety the lint demands.
6. `docs/STYLE_LOG.md` - the last three videos. The new one must differ on every axis.
7. `studio/reference-films/INDEX.md` - the eight films, strongest first, when you need to see a device done well.

## Make a video

    python3 make_video.py projects/<name>

One command, config to mp4. A new project:

    python3 tools/new_project.py <name>

then narration in `audio/a1.wav`, words in `script/s1.txt`, the world and scenes in `gen_config.py`.

## How a video gets designed

- Write the concept first: the topic, the motif, the keywords, what the background does as the story moves. The
  background is generated in code from that brief, never chosen from a preset.
- One dominant element per beat, at the scale in style.json: hero type 132 px (12.2% of width), small type
  44 px (4.1%), nothing between the two; a product or an interface at 833 px (83% of width).
- Every beat names its depth device. Every frame is full to its edges. Nothing sits still for more than 2.5 s
  without a cut, a camera move or a new element.
- One light across the film; the place may change, the light does not.
- Nothing on screen without a reason in the script.

## Where things live

    projects/<name>/gen_config.py   the world and the scenes for one video
    projects/<name>/style.json      the channel file: fonts, sizes, palette, caption, effects, frame, export
    projects/<name>/out/            the encode; every finished mp4 is also copied to out/ at the repo root
    studio/reference-films/         the living library of studied films
    docs/                           rules, checklist, style log, toolchain

## Hard stops

- No publish without the owner's word. No push without his word.
- No gate skipped on a final. A failing gate with a true reason beats a passing gate with a borrowed number.
- No character-shaped content anywhere: not in code, config keys, docs or gate text.

## What is not in this repo yet

The gates that exist here run and block the render. There is no preflight table yet, and a check this repo does
not have is named by the build, never silently passed.
