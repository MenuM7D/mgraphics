# Where every file in this film came from

## The take

`voice.wav` — Achird, Egyptian Arabic, the owner's own script (`script/wa_tg.txt`), 57.84 s, used as it came out: no
speed change, no trim, no splice (docs/STYLE_LOCK.md 6). The file is not committed (a take is never committed); it is
declared in `sources.json`, and the film is built from `timing.json`, which is.

## The marks

| file | what it is | where it came from | terms |
| --- | --- | --- | --- |
| `assets/icons/telegram.svg` | Telegram's own mark, unmodified | https://telegram.org/img/t_logo.svg (downloaded 2026-12-18) | trademark, shown as the mark itself |
| `assets/icons/whatsapp.svg` | WhatsApp's own mark, unmodified | https://upload.wikimedia.org/wikipedia/commons/6/6b/WhatsApp.svg (downloaded 2026-12-18), the vector WhatsApp Media Library publishes | trademark, shown as the mark itself |

Neither mark is drawn, traced, re-lettered or recoloured: both are the vendor's own file, and `tg.svg`/`wa.svg` are the
same bytes under the short names the build asks for.

## The icons

`assets/icons/*.svg` other than the two marks are Lucide (`lucide-static` v1.94.0, ISC, licence at
`assets/icons/LICENSE-lucide.txt`), taken from https://unpkg.com/lucide-static@latest/icons/ on 2026-12-18: `lock`,
`cloud`, `server`, `smartphone`, `monitor`, `file-text`, `folder`, `megaphone`, `users`, `check`, `search`. No icon in
this film is drawn by hand (docs/SOURCING.md).

## The faces

`assets/fonts/` — Cairo Black 900, Noto Kufi Arabic Bold 700 and DejaVu Sans Mono Bold, the three faces the locked
style names (docs/STYLE_LOCK.md 4), copied from the project's own library.

## The sound

The cues are synthesised by the engine from `sound/motion_sound.json` (`sound/gen.py`), not sampled, so there is no
third-party audio in this film beyond the take itself. The music bed is chosen per film and logged in `sound/cues.json`
with its source and licence when one is used.
