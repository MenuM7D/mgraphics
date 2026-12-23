# AGENTS.md: read this first

This repo makes no-character motion-graphics videos in Egyptian Arabic: 1080x1920, 60 fps, one bespoke world per
video. No character, no preset background, no fixed brand bookend.

## Read in this order

0. `docs/STYLE_LOCK.md` - **the style, locked 2026-12-10 and revised 2026-12-11 on the corrected film.** Bands,
   objects, transitions, captions, type, beat cutting, voice. This is the first thing a new film reads and the last
   thing it is checked against.
1. `docs/DEFECTS.md` - every defect that was actually caught, with the gate or rule that now prevents it. Read it
   before building: a row here is a mistake that already cost a delivery. `docs/RULES.md` is the eight rules with
   what enforces each one, and `library/` is the component set a new film starts from.
2. `docs/BEAT_CHECKLIST.md` - the twelve lines a beat must pass. This is the gate.
3. `projects/starter/style.json` - the channel numbers, now carrying the locked style: layout bands, type, palette,
   caption, transitions, voice. Every build reads it. **If a rule in docs/ and a number in style.json disagree,
   style.json wins and the rule is the explanation.**
4. `docs/SOURCING.md` - a film that names a thing shows the real thing and logs where it came from; the lint refuses
   a named product, model, company or benchmark with no sourced image and no provenance line in the project's
   `SOURCES.md`.
5. `docs/SFX_REGISTRY.md` - one row per SFX placement with its source, licence and event. `docs/SOUND.md` still governs a film that carries designed sound, but audio design is open and is not a style rule.
6. `docs/STYLE_LOG.md` - the last three videos, as a record. The layout, type and transitions are locked now, so a new film differs in content and motif, not in grammar.
7. `studio/reference-films/INDEX.md` - the eight films, strongest first, when you need to see a device done well.

## Make a video

    python3 make_video.py projects/<name>

One command, config to mp4. A new project:

    python3 tools/new_project.py <name>

then narration in `audio/a1.wav`, words in `script/s1.txt`, the world and scenes in `gen_config.py`.

## How a video gets designed

- Write the concept first: the topic, the motif, the keywords, what the background does as the story moves. The
  background is generated in code from that brief, never chosen from a preset.
- One dominant element per beat, at the scale in `style.json`: headline 85 px inside a 760 px box, card 728 px wide
  sitting on the 36.5-56.4% band, caption 45 px, mono 30 px. There is no 132 px hero line in this style.
  (`docs/STYLE_LOCK.md` 1 and 4 hold the bands and why.)
- Every beat names its depth device. Every frame is full to its edges. Nothing sits still for more than 2.5 s
  without new information, a camera move or a new element; **a cut is legal at a beat boundary** and must land as a visible change within 200 ms, with no frozen frame beside it (STYLE_LOCK 2).
- One light across the film; the place may change, the light does not.
- Nothing on screen without a reason in the script.

## Where things live

    projects/<name>/gen_config.py   the world and the scenes for one video
    projects/<name>/style.json      the channel file: fonts, sizes, palette, caption, effects, frame, export
    projects/<name>/out/            the encode; every finished mp4 is also copied to out/ at the repo root
    studio/reference-films/         the living library of studied films
    docs/                           rules, checklist, style log, toolchain

## The locked style in one line

No hard cuts: every scene change is a sequential cross-fade (headline out 0.18 s, one near-empty frame, headline in
0.18 s, outgoing content at 90%), a container never appears without its first element, a caption change is a cut and
never a cross-fade, the caption is a karaoke pill at 71.5% with no punctuation, nothing animates before its trigger, a
meter spans the phrase it belongs to, and every beat boundary sits inside a measured pause in the voice. Icons are
vendored, never drawn. Audio design is **open**; the rule that is locked is that each film picks its own sounds and
records the source and licence.

Every rule has a gate: `python3 gates/preflight.py --project <project>`.

## Hard stops

- No publish without the owner's word. No push without his word.
- No gate skipped on a final. A failing gate with a true reason beats a passing gate with a borrowed number.
- No character-shaped content anywhere: not in code, config keys, docs or gate text.

## What is not in this repo yet

The gates that exist here run and block the render. There is no preflight table yet, and a check this repo does
not have is named by the build, never silently passed.
