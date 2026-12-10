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

## Downloaded and not used

These were auditioned for the same film and left out. They are not licensed differently; they are simply not in it.
`s1047.mp3`, `s1109.mp3`, `s1490.mp3`, `s2358.mp3`, `s2870.mp3`, `s900.mp3` (all from the same Mixkit free catalogue).
