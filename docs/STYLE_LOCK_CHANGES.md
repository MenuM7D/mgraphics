# What the style lock changed

The style was locked on 2026-12-10 on the film the owner approved («جامد جداً»). This page is the list: every path
that was added, rewritten, stamped or kept on purpose, with one line of why. `docs/STYLE_LOCK.md` holds the rules;
`projects/starter/style.json` holds the numbers; `docs/SFX_REGISTRY.md` holds the sounds.

## Added

| path | why |
| --- | --- |
| `docs/STYLE_LOCK.md` | the style as measured rules: bands, transitions, captions, type, beats, voice. The first thing a film reads. |
| `docs/STYLE_LOCK_CHANGES.md` | this list. |
| `docs/SFX_REGISTRY.md` | one row per SFX placement with source URL, licence and event. A registry, not a policy: nothing here fixes which sound a future clip uses. Music is not covered. |
| `engine/locked/` (5 files) | the exact build chain that rendered the approved film, as the reference implementation of the locked style, plus the SFX placement script kept as an example. |
| `.gitignore` | frames, scratch output and wav files stay out of the repo: `projects/*/frames*` alone is 2.9 GB. |

## Rewritten

| path | what changed and why |
| --- | --- |
| `projects/starter/style.json` | the channel file now carries the locked style: `layout` bands with measured shares (card 36.46-56.41%, pill 71.46%), `fonts` with the two Cairo Black traps and the fallback face, the fixed four-size `type_scale`, `transitions` as a sequential cross-fade with the measured reference numbers, `caption` as karaoke with no on-screen punctuation, `beats` cut on pauses with the approved boundary list, `voiceover` with Achird and the master targets, and `audio_design` with music open and SFX pointing at the registry. Nothing of the old grammar is kept inside it. |
| `AGENTS.md` | reading order now starts at `docs/STYLE_LOCK.md`; the design section quotes the locked sizes instead of the 132 px hero and says "never a cut"; the channel file is named as `projects/starter/style.json`. |
| `projects/_starter/style.json` | the scaffold's channel file is now the same locked file, so `tools/new_project.py` hands a new film the locked numbers instead of the old grammar. `projects/_starter/gen_config.py` no longer ships a default music bed (`MUSIC = None`), and its `RUNBOOK.card.json` declares `has_music: false`, because music is open in the locked style. |
| `README.md` | points at the style lock and the changes list; the starter paragraph describes the locked build instead of the old card-shrink handoff. |
| `docs/BEAT_CHECKLIST.md` | lines 3, 4, 7 and 15 replaced with the locked versions (85 px headline over the 728 px card, the four fixed sizes, the sequential cross-fade, per-boundary change instead of cut ratio) and a header note naming the supersession. The other eleven lines stand. |

## Gone

`docs/archive/` no longer exists. `MOTION_RULES.md` was archived first, then its two live rules were folded into
`docs/STYLE_LOCK.md` as section 9 in that document's own voice: 9.1 is the screen follows the voice (M13), 9.2 is the
move vocabulary with its measurements (M14), 9.3 is the variety rule. Nothing was dropped in the move. Its remaining
sections measured the eight reference films, and the lock carries those numbers.
Pointers rewritten off the archive: `AGENTS.md`, `README.md`, `docs/BEAT_CHECKLIST.md`, `docs/HYPERFRAMES_NOTES.md`.

## Deleted

| path | why it goes |
| --- | --- |
| `docs/archive/MOTION-SPEC.md` | the 2026-12-09 measurement of eight reference films. It produced the locked numbers, the lock carries every one of them, and nothing in the pipeline reads it. |
| `superseded_2026_12_10` in `projects/starter/style.json` and `projects/_starter/style.json` | the old grammar's numbers, kept "for reference". Nothing reads them, and a channel file that still holds the old cut default and the 132 px hero teaches the old grammar to whoever opens it. |

## Kept in place, on purpose

| path | why |
| --- | --- |
| `docs/SOUND.md` | `engine/sfx.py` cites it, so it is live machinery, not a style rule. Audio design is open: it governs a film that carries designed sound, and says nothing about the visual style. |
| `docs/STYLE_LOG.md` | read by `tools/style_check.py`. It is a record of shipped films; the "differ on every axis" premise now applies to content and motif, not to the locked grammar. |
| `docs/PRIMITIVES.md`, `docs/SOURCING.md`, `docs/TOOLCHAIN.md`, `docs/RENDER_NOTES.md`, `docs/HYPERFRAMES_NOTES.md` | measured notes on other reels and on the toolchain. Nothing in them conflicts. |
| `hyperframes/`, `skills/`, `make_video.py`, `tests/` | the other engine and its tooling. Untouched. |
| `projects/_starter/` | the scaffold `tools/new_project.py` copies from. Its `style.json` was replaced with the locked file; its two example beats still show the old geometry and are not a style rule. |

## Reconstructed from their call sites (2026-12-10)

| path | what it is |
| --- | --- |
| `tools/preflight.py` | `make_video.py` calls a pre-render stage that had no tool behind it. This asserts only what the lock names: the channel file carries the locked blocks, the four type sizes, the sequential cross-fade with no hard cut as the default, and beat boundaries inside declared pauses. It writes a verdict with a hash of every file it read. A first version also asserted "no punctuation on screen"; the lock says the opposite (every caption chunk CLOSES at punctuation), so the check was removed rather than the caption bent to it. |
| `tools/preflight_verdict.py` | the gate itself: a verdict for files that have since changed is not a verdict, so it re-runs `preflight.py` and refuses anything but PASS. Exit non-zero is what `make_video.py` reads. |

## Old grammar in the demo projects

| path | what changed |
| --- | --- |
| `projects/chain-demo/scenes/scene-01.html`, `projects/interaction-demo/scenes/scene-01.html`, `scene-02.html` | the beats are drawn on the locked bands now: the row is 728 px wide at y700 (three 243 px cards), the chip is 240x120 at y630, the contact shadow 300x44 at y682, and every type size is one of the locked four. Before this they sat at 900x560 and 300x440 with 40-58 px type, none of which the lock allows. |
| `projects/chain-demo/style.json`, `projects/interaction-demo/style.json` | both still carried the whole old grammar - the eight-film measurement, a cut as the default transition, a 132 px hero, `derived_from: studio/reference-films/`. They are the locked channel file now, like `_starter`. |
| `engine/sfx.py` | a cue is named for what happens on screen and the synthesiser has one voice per sound shape; the two lists never met, so on a machine with no sound library the mix died with `KeyError: 'slide'` the moment the first beat ended. `SYNTH_FOR` maps each cue to a voice. Found on a clean clone, not in CI, because CI installs no library and renders nothing. |

## The palette the approved film rendered with, wired to the build (2026-12-10)

`projects/starter/style.json` has carried the palette measured off the approved film since the lock: ground `#FEFAF4`
to `#F8DFCB` at 168 deg, ink `#171211`, accent `#7C28E4`, card `#FEFBFA`, chip `#F7F0E7`, tick `#2E7D32`. Nothing read
it. `engine/hfbuild.py` looked for `palette.pick` / `palette.channel_default` with bg/fg/accent/panel/line, found
neither, and silently rendered every film in the older cream/navy/orange fallback - the only sign was a warning saying
the palette was missing, when in fact it was there under names nobody read. `tools/style_check.py` had the same blind
spot, so the contrast check was measuring colours the film never used.

Both now read the locked shape, and the locked shape wins. `--ground` is the middle stop `#FCF1E6` (one flat colour, so
a scene can paint type with it, and the value a probe measures); the measured gradient is exposed as
`--ground-from` / `--ground-mid` / `--ground-to` / `--ground-angle` for a world layer that wants it. No colour was
invented and no channel default was guessed: every value is the one the channel file already carried.

## Deleted: the fixed bookend frame

| path | why it goes |
| --- | --- |
| `engine/bookend.py` | dead code from the character repo. Nothing imports it - not `make_video.py`, not one engine module, not one doc. `AGENTS.md` line 4 says this repo has "no character, no preset background, no fixed brand bookend", and the approved film had its outro cut on the owner's instruction. Its docstring cited a ruling that does not apply here, and the comment promised a gate (`tools/bookend_frame_check.py`) that will not exist, because a gate judging body parts and character framing would be character-shaped content in gate text, which `AGENTS.md` line 62 forbids. |

## What a clean clone needs (found on one, 2026-12-10)

CI proves the rules, not the film. `.github/workflows/gates.yml` installs numpy, scipy and ffmpeg, and that is enough
for the lint, the caption chunker, the builder test, the render probe and `tools/preflight.py` - all of which pass on a
fresh clone. It is not enough to render. A render needs `pip install -r requirements.txt` (numpy, scipy, Pillow,
faster-whisper, websocket-client), ffmpeg/ffprobe, node 22 and `hyperframes@0.10.20`. On a clean clone the full
pipeline runs audio, words, build and preflight, then stops at the render with that message, which is correct and
readable.

That clone test also found a bug no CI job could have: `engine/sfx.py` names its cues for what happens on screen
(slide, impact, confirm, card, chip) while `engine/synth.py` has one voice per sound shape (whoosh, slam, ding, pop), and
the two lists never met. With the sound library present the cue is a library file and nobody noticed; with no library
every cue reaches the synthesiser and the mix died with `KeyError: 'slide'` at the first beat boundary. `SYNTH_FOR` now
maps each cue to a voice and an unmapped cue raises a named error instead of a bare KeyError.

## The example beats, redrawn on the lock (2026-12-10)

The template whose beats new films copy was still drawn the old way in the four places the eye reads first. Changed in
`engine/hfbuild.py`, `hyperframes/css/base.css`, `projects/starter/scenes/scene-01.html`, `scene-02.html`,
`projects/_starter/scenes/scene-01.html`, `scene-02.html` and both `gen_config.py`:

| what | before | now |
| --- | --- | --- |
| headline | a caption-sized line near the top of the frame | `.headline` on the locked band: line 1 at y412, 85 px on 113 px leading, 760 px box inset 209 from the right edge, with `--headline-px` / `--headline-top` / `--headline-width` / `--headline-inset` coming from `style.json layout.headline` |
| captions | plain centred text at y270, no pill, punctuation kept | the measured pill at y1372, 97 px tall, radius 48.5, at most 660 px wide with 41 px of padding, one line, in the palette's spoken ink, and the drawn line stripped of punctuation text-node by text-node while the chunker keeps using the script's punctuation to break |
| handoff | the outgoing beat shrank to a point and the next grew out of it, which the cut check measures as a cut | a 0.36 s window centred on the boundary: the outgoing beat fades out over the 0.18 s before it and is gone at it, the incoming fades in over the 0.18 s after it, leaving a near-empty frame and no jump. The boundary now carries 0.4% of the film's movement |
| world | a grid with outlined cloud doodles, dots and a squiggle | the measured 168 deg ground with its three warm washes, drawn once, never animated, no furniture |

Two consequences worth writing down. The actor's fall in beat 1 starts 70 px above its rest instead of 940, because the
locked headline band occupies y412-525 and an actor falling from the top of the frame crosses the type; the demo now
reads as a short drop onto the card rather than a long fall. And `projects/_starter` had no `audio/` or `script/` at all, so a copy of the template
could not build: it now carries `script/s1.txt` and `s2.txt`, and a local render needed two silent placeholder wavs that
stay out of the repo because `*.wav` is ignored. With those in place the template builds through the mix and stops at the
words step saying the captions need word timings, which is the honest message for a template with no voice in it yet.
