# Optional example SFX (free, license-safe)
Not required: the default is code-generated sound (engine/synth.py). Use with `"sfx_source": "library"`.

All files are CC0 (public domain dedication, no attribution required, free for commercial use). Downloaded from OpenGameArt.org,
trimmed, peak-limited and encoded mono Ogg Vorbis 44.1 kHz. Only CC0 packs are used here; do not add CC-BY/OGA-BY files without
logging the credit in the video's credits file. Playback is done by `engine/sfx.py` (category folder = category name).

| Category | Files | Use for | Source pack (page) | Author | License |
|---|---|---|---|---|---|
| pop | pop_soft_1, pop_soft_2, pop_bleep_3 | element/card pop-in | UI Soundpack - bleeps and clicks https://opengameart.org/content/ui-soundpack-by-m1chiboi-bleeps-and-clicks | m1chiboi | CC0 |
| click | click_1..click_4 | UI taps, toggles, typing | same pack | m1chiboi | CC0 |
| swoosh | swoosh_1..4, swoosh_fast | scene cuts, slide-ins, sweeps | Swishes Sound Pack https://opengameart.org/content/swishes-sound-pack | artisticdude | CC0 |
| slam | slam_deep_1, slam_deep_2, slam_thud_3, slam_metal_4 | product slam, hard hit | 75 CC0 breaking / falling / hit sfx https://opengameart.org/content/75-cc0-breaking-falling-hit-sfx | rubberduck | CC0 |
| boom | boom_1..3 | shockwave, big impact | 25 CC0 bang / firework SFX https://opengameart.org/content/25-cc0-bang-firework-sfx | rubberduck | CC0 |
| celebrate | pop_burst_1, pop_burst_2 | confetti, finale burst | same bang pack | rubberduck | CC0 |
| riser | riser_1..3, riser_long_4, riser_low_5 | build-up before a reveal or finale | Level up, power up, Coin get (13 Sounds) https://opengameart.org/content/level-up-power-up-coin-get-13-sounds | wobbleboxx | CC0 |
| ding | ding_1..3, coin_1 | key word emphasis, success | Bell dings/chimes https://opengameart.org/content/bell-dingschimes ; coin_1 from the wobbleboxx pack | PWL ; wobbleboxx | CC0 |
| sparkle | sparkle_1, sparkle_2 | magic, shine | wobbleboxx pack | wobbleboxx | CC0 |
| downer | downer_1 | fail, loss, "battery dead" | wobbleboxx pack | wobbleboxx | CC0 |

Rules: variants rotate round-robin so repeated events do not sound identical. Not listened to by a human at ingest; if one sounds wrong in a video, swap the file, do not hack the mix.
To add more: find a CC0 pack on OpenGameArt.org (filter license CC0), download from the page link, trim + loudnorm + encode with the ffmpeg
line in docs/AUDIO_AND_MOTION.md, add a row here with page URL, author, license.
