# cc0-sfx-mgraphics

Small CC0 sound-effects library for the mgraphics video project. 19 files in four families.

- `impact/` 5 files - landings and knocks (0.15-0.52 s)
- `whoosh/` 5 files - transitions and swipes (0.15-0.96 s)
- `paper/` 4 files - page slides and a crumple (0.49-1.15 s)
- `click/` 5 files - UI clicks and taps (0.11-0.22 s)

Format: mono, 48 kHz, 16-bit WAV, peak normalized to -3 dBFS, 0.1-1.5 s each.

`registry.json` carries one record per file: family, pack, author, source page, license text, sha256, duration.
`LICENSES.md` carries the license text of every source. `demo_preview.wav` is an 8 s mix of the library.

Nothing here is paid, and nothing required an account. Every source is CC0.
