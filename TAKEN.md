# TAKEN: what came into this repo, when, and why

Nothing enters this repo until a build needs it. One line per take: the date, what, why it was needed, what it
made possible, and where it came from. If a take cannot be justified in one line, it is not needed yet.

Never crosses, on any build, under any reason: character assets (poses, outfits, face patches, rigs), character
config keys (pose, gaze, outfit), and character prose in docs or gate text.

| # | date | what | why | what it made possible | source |
|---|---|---|---|---|---|
| 1 | 2026-12-07 | `engine/render.py`, `engine/engine.js`, `engine/engine.css`, `engine/effects.js`, `engine/moves.js`, `engine/template.html`, `engine/__init__.py` | a repo with no renderer cannot produce a frame | `python3 first_frame.py` renders 1080x1920 | m7d-character, commit 012c2de |
| 2 | 2026-12-07 | `first_frame.py` | the smallest command that proves the renderer runs | the first commit has a proof, not a promise | written here |
| 3 | 2026-12-07 | `projects/smoke/config.json` | one scene, one element: something to render | the proof has pixels | written here |
| 4 | 2026-12-07 | `requirements.txt` (`websocket-client` only) | the renderer drives Chrome over CDP | `pip install -r requirements.txt` is enough for a frame | written here |
| 5 | 2026-12-07 | `docs/MOTION_RULES.md` | the checklist cites it line by line; the rules are the standard, not a preference | the checklist has a source instead of an opinion | m7d-character @ 012c2de |
| 6 | 2026-12-07 | `docs/BEAT_CHECKLIST.md` | the rules as a gate a beat passes before it is built | a beat can be measured instead of argued about | written here |
| 7 | 2026-12-07 | `studio/reference-films/` (8 films, 8 studies, INDEX, README, 9.4 MB) | the measured evidence behind every rule; without it the rules are assertions | a new beat can be checked against the film that proved the number | m7d-character @ 012c2de |
| 8 | 2026-12-07 | `engine/kit.py`, `audio.py`, `captions.py`, `sync.py`, `sfx.py`, `synth.py`, `bookend.py`, `common.py` | the first real build needs element builders, a timeline from audio, captions, SFX and a music bed | `make_video.py` runs a project end to end | m7d-character @ 012c2de |
| 9 | 2026-12-07 | `make_video.py` | one command from config to mp4 | `python3 make_video.py projects/starter` | m7d-character @ 012c2de, one change: a missing gate tool is named and skipped instead of crashing, and a project directory generates its own config |
| 10 | 2026-12-07 | `tools/style_check.py` + `docs/STYLE_LOG.md` (3 carried rows) | `make_video.py` refuses a video that repeats the last three on palette or atmosphere | the first build is checked against the previous three videos | m7d-character @ 012c2de |
| 11 | 2026-12-07 | `tools/words_all.py`, `tools/derived_hash.py`, `tools/audio_tail_check.py`, `tools/audio_complete_check.py`, `tools/new_project.py` | the pipeline calls them: word timings, the derived record, the two audio checks, project scaffolding | a project can be created and a build can finish | m7d-character @ 012c2de |
| 12 | 2026-12-07 | `assets/fonts/` (11 faces + licences), `assets/sfx/` (34 cues) | type and sound cannot be invented per build | the starter renders Arabic type and a music bed | m7d-character @ 012c2de |
| 13 | 2026-12-07 | `projects/_starter/` + `projects/_starter/style.json` | the shape a new video starts from, and the one file the whole channel's numbers live in | `tools/new_project.py` produces a project that builds | the starter, plus the channel style file (new here) |
| 14 | 2026-12-07 | `projects/starter/` (the smoke project) | the proof: one command, one mp4, 1080x1920 60 fps | `python3 make_video.py projects/starter` | written here |
| 15 | 2026-12-07 | `docs/TOOLCHAIN.md` | FFmpeg, yt-dlp and Whisper each need one stated job, Whisper's being transcribing and proving sync | nobody adds a fourth tool quietly | written here |

## On the shelf, with the trigger that pulls each one in

| what | the build event that takes it |
|---|---|
| `engine/kit.py` | the first scene that needs real element builders instead of hand-written html |
| `engine/audio.py`, `engine/captions.py`, `engine/sync.py` | the first scene with spoken audio and captions |
| `engine/sfx.py`, `engine/synth.py` | the first build that needs sound effects or a music bed |
| `assets/fonts/` + `tools/setup.sh` | the first frame that needs a typeface the box does not have |
| `tools/preflight_verdict.py`, `tools/audio_tail_check.py`, `tools/audio_complete_check.py` | the first full build: `make_video.py`'s gate step calls all three |
| `tools/words_all.py` (+ faster-whisper) | the first build with word-synced captions or SFX |
| `make_video.py` | the first build that has to go config to mp4 in one command |
| `docs/EXPORT.md`, `docs/FPS.md` | the first encode |
| `docs/STYLE_LOG.md` + the three seeded rows | the first build that has to prove it differs from the last three videos |
| gate number one | the first build that fails something, and whatever it failed on |

## Derived, not chosen

`projects/_starter/style.json` is the channel file, and every number in it carries the study that measured it:
type scale from the eight films' hero and small sizes as a share of frame width, beat length from 04's 32 cuts in
55.5 s and 06's 24 in 35.2 s, the transition grammar from 04, 05, 06 and 07, the depth devices from 01, 02, 05, 06,
07 and 08, and the palette from the hex values sampled in all eight studies with their pixel shares. A question
about a size has a measurement for an answer.
