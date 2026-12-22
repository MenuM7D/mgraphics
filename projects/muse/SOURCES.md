# Sources

Every mark in this film is either drawn in CSS by `mk_full.py` or vendored from a named library. The one real brand
image is the Meta logo; the one raster is the studio backdrop the film is lit against.

| asset | what | source | licence | native size |
| --- | --- | --- | --- | --- |
| `bg.png` | the film's backdrop: the studio wall gradient, drawn from the film's own palette and exported once as a raster | generated for this film from its palette (no third-party image) | project's own work, no third-party rights | 1080x1920 |
| `meta-logo.svg` | the Meta logo, the film's only real brand image | Meta brand assets, https://about.meta.com/brand/resources/meta/company-brand/ | Meta trademark, used to name the product the film is about | vector |
| `icons/badge-check.svg` | icon (Lucide `badge-check`) | https://lucide.dev/icons/badge-check | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |
| `icons/bot.svg` | icon (Lucide `bot`) | https://lucide.dev/icons/bot | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |
| `icons/brain.svg` | icon (Lucide `brain`) | https://lucide.dev/icons/brain | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |
| `icons/code.svg` | icon (Lucide `code`) | https://lucide.dev/icons/code | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |
| `icons/headset.svg` | icon (Lucide `headset`) | https://lucide.dev/icons/headset | ISC, Lucide Icons, licence text vendored at `icons/LICENSE-lucide.txt` | 24x24 viewBox, vector |

The icons are Lucide Static 0.469.0, vendored as files and drawn as the library drew them. Nothing on screen is a
screenshot of a product, a captured page or a generated photograph: the wall, the desk, the glass, the boards, the
cards, the knobs and the wave are all drawn in CSS from the film's palette.

## The typeface

`fonts/NotoKufiArabic-Black.ttf`, `fonts/NotoKufiArabic-Bold.ttf` and `fonts/NotoKufiArabic-Medium.ttf`: Noto Kufi
Arabic, from Google Fonts (https://fonts.google.com/noto/specimen/Noto+Kufi+Arabic), under the SIL Open Font License
1.1. It is the style lock's own face. It lives under `fonts/`, not `assets/`, and is not counted as a film asset.
