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
