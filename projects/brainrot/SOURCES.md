# Sources

The film has one image asset, the check, and it is vendored. Everything else on screen is drawn in CSS by `mk_full.py` -
the sheet, the feed's cards, the track, the grid, the cards - and no photograph, screenshot or generated image is used
anywhere in it.

| asset | what | source | licence | native size |
| --- | --- | --- | --- | --- |
| `icons/check.svg` | icon (Lucide `check`) | https://lucide.dev/icons/check | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |

The check was hand-drawn as two rotated bars until 21 December 2026. That broke the style lock's own rule - an icon is a
vendored file, never assembled by hand - and it was a green no other frame uses. It is now the library's own `check`,
drawn as the library drew it, stroked in the film's ink, with the moment carried by the settle instead of by a colour
that had to be invented for it.

## The typeface

`fonts/NotoKufiArabic-Black.ttf`, `fonts/NotoKufiArabic-Bold.ttf` and `fonts/NotoKufiArabic-Medium.ttf`: Noto Kufi
Arabic, from Google Fonts (https://fonts.google.com/noto/specimen/Noto+Kufi+Arabic), under the SIL Open Font License
1.1. It is the style lock's own face, carried over from film 2 rather than chosen again. It lives under `fonts/`, not
`assets/`, because this repo's asset gate records images and this film has none - a font is the type, not an asset in
the shot.

The Latin words in this film (BBC, Microsoft Canada, Statistic Brain, Nature, Psychological Bulletin, JEP) are set in
the same family's fallback, because they are names the script keeps in Latin, not icons.

## The world

The feed behind the paper is drawn in the page, not composited from an image: three columns of cards, each with a
media block and two lines that are lines and never words. They exist so the surface carries the subject - a feed that
never stops - and they never resolve into content the film is not showing.
