# Sources

Every image in this project is here because the thing it draws is the subject of the sentence, and each one is
recorded with where it came from, the licence it came under and its native size. Nothing here is redrawn from memory.

| asset | what it draws | source | licence | native size |
| --- | --- | --- | --- | --- |
| `icons/snapchat.svg` | the Snapchat ghost on the shutter, naming the app the beat is about | Simple Icons (https://simpleicons.org), the `snapchat` icon as published in https://github.com/simple-icons/simple-icons | CC0 1.0 Universal for the icon file; the ghost itself is a Snap Inc. trademark | vector |
| `icons/tiktok.svg` | the TikTok mark that names the app as it opens in beat 4 | Simple Icons (https://simpleicons.org), the `tiktok` icon as published in https://github.com/simple-icons/simple-icons | CC0 1.0 Universal for the icon file; the mark itself is a TikTok trademark | vector |
| `feed/strip.png` | the feed's rows as one tall strip, scrolled by background-position so the screen is one layer instead of twelve | generated in this repo by `mkfeed.py` (Pillow), no third-party content | CC0 1.0 - this repository's own output | 700x1250 |
| `light/warm.png` | one stop of the two-hour light on the wall, baked so the renderer composites an image instead of rasterising a gradient every frame | generated in this repo by `bakelight.py` (numpy + Pillow), no third-party content | CC0 1.0 - this repository's own output | 270x480 (scaled to the frame by CSS) |
| `light/gold.png` | one stop of the two-hour light on the wall, baked so the renderer composites an image instead of rasterising a gradient every frame | generated in this repo by `bakelight.py` (numpy + Pillow), no third-party content | CC0 1.0 - this repository's own output | 270x480 (scaled to the frame by CSS) |
| `light/amber.png` | one stop of the two-hour light on the wall, baked so the renderer composites an image instead of rasterising a gradient every frame | generated in this repo by `bakelight.py` (numpy + Pillow), no third-party content | CC0 1.0 - this repository's own output | 270x480 (scaled to the frame by CSS) |
| `light/lamp.png` | one stop of the two-hour light on the wall, baked so the renderer composites an image instead of rasterising a gradient every frame | generated in this repo by `bakelight.py` (numpy + Pillow), no third-party content | CC0 1.0 - this repository's own output | 270x480 (scaled to the frame by CSS) |
| `icons/switch-camera.svg` | the flip-camera control on the dock | Lucide, `lucide-static` v1.94.0 (https://lucide.dev), the `switch-camera` icon | ISC, as stated in the file's own header | vector |

Both are inlined into `film.html` by `mk_full.py` with their path data unchanged: the library drew them, not me.
The Snapchat ghost is a trademark used to name the app the beat is pointing at; a drawn approximation of a ghost
would be a lie about which app the film means. The flip icon's stroke colour is set by CSS so it sits at the same
weight as the flash control beside it.

## Everything else

The wall, the floor, the horizon, the focus box, the viewfinder brackets, the phone body, the dock, the flash, the
shutter ring, the chat bubbles, the feed and the captions are drawn in CSS in `mk_full.py`. No photographs, no
screenshots of other people's apps, no generated imagery.
