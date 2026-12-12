# SFX registry

**Since 2026-12-13 the registry is measured, not written by hand.** `assets/sfx/library/registry.json` is written by
`tools/ingest_sfx.py`, which is the only place a sound file is measured: sha256, duration, sample rate, channels, peak,
onset, spectral centroid and LUFS. `gates/ingest_gate.py` refuses a file with no row, a row with no file, a row whose
sha256 does not match the bytes, a file that clips, and a file that starts with more than 5 ms of silence (the ingest
trims that once, in the file, instead of hiding it under a per-film gain). Libraries that are **not** in the repo are
recorded in `sound/manifest.json` with their name, URL, licence and the archive's sha256 - the record, never the files,
because every free commercial licence forbids redistributing the sounds themselves.

Only CC0 files or sounds generated here may enter the repo (the owner's decision, 2026-12-12).

**This is a registry, not a policy.** Nothing here says which sound a future clip must use: each clip picks whatever
SFX suits it (`«احنا هنستخدم مع كل مقطع SFX مناسب»`, 2026-12-10). The registry exists so a sound that was used once
can be found again, with its source and its licence, without re-downloading or guessing.

Music is **not** covered here. The owner said the music is not settled yet, so the project carries no music policy,
no default bed and no cue library. The bed on the approved film was a one-off.

## How to add a row

One row per sound placement, added when the sound is placed, not afterwards:

| field | what it holds |
| --- | --- |
| `t` | where it starts in the finished film, seconds from zero |
| `beat` | which beat of the film it sits in |
| `event` | what happens on screen at that moment, in plain words |
| `sound` | the sound's own name, as the library names it |
| `file` | the file that was downloaded or the sound's id |
| `source` | the URL the sound came from, verbatim |
| `licence` | the licence's name |
| `requirements` | what the licence requires or forbids, in one line |
| `level` | the peak level it was mixed at, in dBFS |

A row without a source URL and a licence is not a row: delete the sound or find the source.

## Film 2026-12-10 (the approved voice-note film, `projects/reel_ref_clone/out/film9.mp4`)

16 placements, from three sounds. Beats: B1 0-4.370, B2 4.370-10.160, B3 10.160-15.920, B4 15.920-19.750,
B5 19.750-26.370, B6 26.370-31.940, B7 31.940-36.000.

| # | t (s) | beat | event | sound | file | level |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 4.190 | B1 -> B2 | the card starts its cross-fade out, 0.18 s before the boundary | Air woosh | s1489.mp3 | -23 dBFS |
| 2 | 5.767 | B2 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 3 | 8.739 | B2 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 4 | 9.980 | B2 -> B3 | cross-fade out | Air woosh | s1489.mp3 | -23 dBFS |
| 5 | 12.660 | B3 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 6 | 15.740 | B3 -> B4 | cross-fade out | Air woosh | s1489.mp3 | -23 dBFS |
| 7 | 18.003 | B4 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 8 | 19.570 | B4 -> B5 | cross-fade out | Air woosh | s1489.mp3 | -23 dBFS |
| 9 | 24.648 | B5 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 10 | 26.190 | B5 -> B6 | cross-fade out | Air woosh | s1489.mp3 | -23 dBFS |
| 11 | 27.345 | B6 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 12 | 29.639 | B6 | a row lands in the card | Modern technology select | s3124.mp3 | -25 dBFS |
| 13 | 31.760 | B6 -> B7 | cross-fade out | Air woosh | s1489.mp3 | -23 dBFS |
| 14 | 32.918 | B7 | a check row lands | Cool interface click tone | s2568.mp3 | -24 dBFS |
| 15 | 33.879 | B7 | a check row lands | Cool interface click tone | s2568.mp3 | -24 dBFS |
| 16 | 34.900 | B7 | a check row lands | Cool interface click tone | s2568.mp3 | -24 dBFS |

Each placement starts slightly before its event (whoosh 0.18 s, click 0.02 s, tick 0.01 s) so the transient lands on
the frame the element lands on. The whole SFX track peaked at -23 dBFS, well under the voice at -0.82 dBTP.

## Film 2026-12-10 trial (the style trial, `projects/reel_ref_clone/out/film10_trial_v5.mp4`)

This film's set was chosen for what happens in it, not carried over from the approved film, and it runs hotter: the
music bed is gone, so the SFX are the sound under the voice. Two sounds here do not appear in the approved film.

| t (s) | beat | event | sound | file | level |
| --- | --- | --- | --- | --- | --- |
| 5.440 | B2 | the URL types itself into the address bar | Typing on a laptop keyboard | s2531.mp3 | -24 dBFS |
| 28.295 | B6 | the scan line starts down the timestamp rows | Fast small sweep transition | s166.mp3 | -12 dBFS |

The scan cue starts 0.14 s before the line moves because that sound builds on its own: it reaches 10% of its peak
at 0.12 s and peaks at 0.33 s, so starting it level with the line put its audible onset 0.15 s late against the move.

The trial's other cues are the approved film's three sounds at higher level, because nothing else is under them:
boundary whooshes at -9 to -10 dBFS, row-landing selects at -11 to -12, check ticks at -11 to -12. The voice stays
on top at -17.2 LUFS integrated with a -1.0 dBFS peak.

## The five sounds, with their source and licence

| sound | id | source URL | licence | requirements |
| --- | --- | --- | --- | --- |
| Air woosh (2.32 s) | 1489 | https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3 | Mixkit Sound Effects Free License | free for commercial and non-commercial use, no attribution required; may not be redistributed on its own, as stock, in a tool or template, or with source files, and may not be claimed as our own or registered with a rights management service |
| Modern technology select (0.50 s) | 3124 | https://assets.mixkit.co/active_storage/sfx/3124/3124-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |
| Cool interface click tone (0.20 s) | 2568 | https://assets.mixkit.co/active_storage/sfx/2568/2568-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |
| Fast small sweep transition (0.78 s) | 166 | https://assets.mixkit.co/active_storage/sfx/166/166-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |
| Typing on a laptop keyboard (19.6 s, used as a 0.50 s burst) | 2531 | https://assets.mixkit.co/active_storage/sfx/2531/2531-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |

Licence text read live on 2026-12-10 at https://mixkit.co/license/modal/sfxFree/ . The catalogue page each sound was
taken from: https://mixkit.co/free-sound-effects/click/ .

## Downloaded and not used

These were auditioned for the same film and left out. They are not licensed differently; they are simply not in it.
`s1047.mp3`, `s1109.mp3`, `s1490.mp3`, `s2358.mp3`, `s2870.mp3`, `s900.mp3` (all from the same Mixkit free catalogue).

## Music bed for film11 (16:09)

- Track: Mixkit #148, from the calm/ambient catalogue. Source https://assets.mixkit.co/music/148/148.mp3
  (found on https://mixkit.co/free-stock-music/mood/calm/).
- Licence: Mixkit Music Free License, https://mixkit.co/license/ — free for commercial use, no attribution
  required, no paid licence.
- Why this one: measured against five other calm/ambient tracks, it is the darkest of the steady ones
  (spectral centroid 1777 Hz, short-term RMS spread 8.8 dB) so it sits under speech without competing with
  consonants.
- Built file: `projects/reel_ref_clone/assets/audio/bed148_ducked.wav`, 36.0 s, 48 kHz stereo. Its own
  dynamics are flattened with a 2 s short-term leveller to -34 dBFS, then ducked 6 dB while the voice is
  present (100 ms ramp), so it measures -34.9 dBFS in silence and -39.8 dBFS under speech, peak -18.9 dBFS.
- Layer order: voice on top, SFX above the bed, bed at the bottom.

## Film 2026-12-11 (scheduled messages, `projects/wa_scheduled/out/film.mp4`)

The first film built on the library. It went out with the voice alone, the owner caught it, and the fix took two
passes: six hand-picked cues first, then his rule, which is now the policy in STYLE_LOCK 7. The declaration is
`projects/wa_scheduled/sound/cues.json`, planned by `sound/plan_cues.py` and built by `sound/mix.py`; the reference it
was mixed against is `sound/reference_mix.json`, measured off film12. Beats: B1 0-6.810, B2 6.810-9.965,
B3 9.965-13.295, B4 13.295-16.110, B5 16.110-20.205, B6 20.205-23.525, B7 23.525-28.680.

Bed: Mixkit #148, https://assets.mixkit.co/music/148/148.mp3 (calm / ambient catalogue), Mixkit Music Free License
(https://mixkit.co/license/ - free for commercial use, no attribution, no rights-management registration). Levelled
with a 2 s short-term leveller and ducked under the voice: measured -34.1 dBFS in the gaps, -38.2 dBFS under speech
(4.1 dB of duck), peak -20.0 dBFS - the same shape as film12's -34.7 / -38.1 / duck 3.4. The voice is untouched at
unity gain (-4.5 dBFS peak); the master peaks -3.1 dBFS.

28 cues: one whoosh on each of the six cuts (Air woosh, -20 dBFS), one soft tick on each of the 14 caption changes
that no other cue already lands on (-26 dBFS), and nine event cues - the press, the ring closing, the menu rising,
«جدولة الرسالة» lighting, the time being picked, «تأكيد», the «تم الجدولة» stamp, the double check, and the phone lying
aside (-18 to -26 dBFS). Every cue sits at least 8 dB above the bed at its own moment; the quietest is 8.6 dB above it.

Left silent: nothing that the rule covers. The one cue dropped in planning was a caption tick that landed on the menu
whoosh at 13.610 s.

Sources, all Mixkit Sound Effects Free License (free for commercial and non-commercial use, no attribution, may not be
redistributed on its own or registered with a rights-management service):
https://assets.mixkit.co/active_storage/sfx/2568/2568-preview.mp3 (click tone),
`.../3124/3124-preview.mp3` (select), `.../1489/1489-preview.mp3` (air woosh), `.../1117/1117-preview.mp3` (soft tick),
`.../1113/1113-preview.mp3` (interface check).

## Film 2026-12-11 (scheduled messages, `projects/wa_scheduled`) - the SFX system

This film does not use a set of sounds per beat. It uses one designed type per event type, built and placed by
`sound/sfx_system.py`; the map and its design rules are in `docs/SFX_EVENT_MAP.md`. All ten sounds come from the
vendored pack at `skills/media-use/audio/assets/sfx/`, whose `CREDITS.md` records the licence for every file:
Pixabay Content License, commercial use and modification allowed, no attribution required.

| type | file | source | licence | level |
| --- | --- | --- | --- | --- |
| `word` | `click-soft.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -36 dBFS |
| `caption` | `click-soft.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -31 dBFS |
| `element_in` | `pop.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -26 dBFS |
| `element_out` | `whoosh-short.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -28 dBFS |
| `press` | `click.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -25 dBFS |
| `drag` | `whoosh-short.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -31 dBFS |
| `check` | `chime.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -24 dBFS |
| `clock` | `ping.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -30 dBFS |
| `notify` | `notification.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -25 dBFS |
| `cut` | `whoosh-short.mp3` | Pixabay, vendored in the pack | Pixabay Content License | -22 dBFS |

Each cue's exact time, type, pitch variant and level is written to `sound/sfx_map.json` on every build, so a sound
that was placed once can be found again without guessing.
