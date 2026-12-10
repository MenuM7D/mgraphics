# SFX registry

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

## Film 2026-12-10 (the approved voice-note film)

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

## The three sounds, with their source and licence

| sound | id | source URL | licence | requirements |
| --- | --- | --- | --- | --- |
| Air woosh (2.32 s) | 1489 | https://assets.mixkit.co/active_storage/sfx/1489/1489-preview.mp3 | Mixkit Sound Effects Free License | free for commercial and non-commercial use, no attribution required; may not be redistributed on its own, as stock, in a tool or template, or with source files, and may not be claimed as our own or registered with a rights management service |
| Modern technology select (0.50 s) | 3124 | https://assets.mixkit.co/active_storage/sfx/3124/3124-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |
| Cool interface click tone (0.20 s) | 2568 | https://assets.mixkit.co/active_storage/sfx/2568/2568-preview.mp3 | Mixkit Sound Effects Free License | same terms as above |

Licence text read live on 2026-12-10 at https://mixkit.co/license/modal/sfxFree/ . The catalogue page each sound was
taken from: https://mixkit.co/free-sound-effects/click/ .

## The demo film `projects/_starter` (from scratch, 2026-12-10)

This is the pipeline's demo, not a delivered film: two beats, a chain in beat 1 and an in-place swap in beat 2. Its
narration in the build measured here is a silent placeholder, so the levels below are the SFX bus as it mixed on this
machine and not what a finished film would ship - with a voice in it the master sits far lower. The files were picked
by the library rotation seeded from the film's name; another film picks its own. Times are scene-local, the same frame
the animation runs in, so the fall at 0.000 is the frame the badge starts to drop.

| # | t (s) | beat | event | sound | file | level |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.000 | 1 | the badge starts its fall | falling-02 | assets/sfx/library/fall/falling-02.ogg | -13.1 dBFS |
| 2 | 0.380 | 1 | #card-b rocks under the weight | card-place-2 | assets/sfx/library/card/card-place-2.ogg | -14.0 dBFS |
| 3 | 0.800 | 1 | #card-a gives way | hit-04 | assets/sfx/library/impact/hit-04.ogg | -8.0 dBFS |
| 4 | 2.900 | 1 -> 2 | the beat handoff (the build's 0.36 s fade window) | card-slide-4 | assets/sfx/library/slide/card-slide-4.ogg | -13.1 dBFS |
| 5 | 3.000 | 2 | the line settles into place | card-place-3 | assets/sfx/library/card/card-place-3.ogg | -15.0 dBFS |
| 6 | 3.240 | 2 | the rule draws across | card-slide-1 | assets/sfx/library/slide/card-slide-1.ogg | -16.2 dBFS |
| 7 | 3.520 | 2 | the chip arrives | chips-collide-4 | assets/sfx/library/chip/chips-collide-4.ogg | -14.0 dBFS |

Seven placements, seven different files, four families: the fall has the approach, the rocking card has a card being
put down, the card that gives way has a hit and not a card sound, the handoff has a slide, and the in-place swap has a
card, a slide and a chip. Nothing here shares a cue with anything else.

The level column is the cue's own peak in the SFX bus as this build mixed it: the library files are peak-normalised,
the bus is normalised and then placed at `sfx_gain` 0.4. The hit's -8.0 dBFS was read back off `build/mix.wav`
(peak 0.400) rather than only computed.

| sound | pack | source URL | licence | requirements |
| --- | --- | --- | --- | --- |
| falling-02, hit-04 | 75 CC0 breaking / falling / hit sfx | https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx | CC0 1.0 | public domain dedication: commercial use, no payment, no attribution required |
| card-place-2, card-place-3, card-slide-1, card-slide-4, chips-collide-4 | Kenney Casino Audio (1.1) | https://opengameart.org/content/54-casino-sound-effects-cards-dice-chips | CC0 1.0 | commercial use, credit nice but not mandatory |

The licence text of both packs is vendored in `assets/sfx/library/license/`. The first source page was read again on
2026-12-10 and is titled as above; the second could not be re-read that day (the fetch was refused), so its evidence
here is the vendored licence file and the manifest row that was written when the pack was downloaded.

## Downloaded and not used

These were auditioned for the same film and left out. They are not licensed differently; they are simply not in it.
`s1047.mp3`, `s1109.mp3`, `s1490.mp3`, `s2358.mp3`, `s2870.mp3`, `s900.mp3` (all from the same Mixkit free catalogue).
