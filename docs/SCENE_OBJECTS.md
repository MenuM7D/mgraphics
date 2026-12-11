# Scene objects

Why this exists: the fixed card is the ceiling. Every beat we have made swaps content inside one rounded
rectangle, so a viewer reads the film as "a box explaining something". The owner's words: «هو مربع ثابت والعناصر
بتتغير جواه». The fix is structural: each beat declares a **stage object** that is its own thing, arrives on a word,
stays on screen, and morphs into the next object at the boundary.

This document is the design, with the measurements it rests on. It is not a build.

## 1. What the reference actually does, measured

Source: the owner's reference clip, 576x1024, 30 fps, 1097 frames, 36.57 s. Measured with frame-difference
analysis at 144x256 and per-pixel variance over the whole clip.

### 1.1 The furniture never moves

64.1% of all pixels never change across the 36.57 s. Measured static share by row band, top to bottom:
92%, 97%, 97%, 88%, 49%, 60%, 33%, 31%, 32%, 19%, 38%, 70%, 10%, 97%, 100%, 100%.

Read as regions: the top 19% (y 0-192) is 92-97% static, the bottom 19% (y 832-1024) is 97-100% static, and
everything between y 256 and y 832 is only 19-38% static. So the film has three fixed bands, and one working
band that is allowed to be busy:

| band | y (of 1024) | share of frame | static share | what lives there |
| --- | --- | --- | --- | --- |
| header | 0-192 | 19% | 92-97% | handle and the three dots, fixed |
| stage | 192-832 | 63% | 19-38% | the object, the only busy band |
| caption | 832-1024 | 19% | 97-100% | one pill, text changes, position never does |

### 1.2 Twelve objects in 36.57 seconds

Object bounding boxes are the region that changes inside each beat, in source pixels:

| # | beat | object | bbox | size | height |
| --- | --- | --- | --- | --- | --- |
| 1 | 0.20-2.80 | chat card with a prompt and a reply | x88-484 y232-788 | 396x556 | 54% |
| 2 | 2.80-4.20 | icon card, single glyph | x92-464 y224-776 | 372x552 | 54% |
| 3 | 4.20-7.90 | the same icon card, headline changes around it | x128-468 y224-788 | 340x564 | 55% |
| 4 | 7.90-10.50 | icon card plus two app icons with red crosses | x112-468 y224-780 | 356x556 | 54% |
| 5 | 10.50-14.80 | numbered list card, four rows landing one by one | x120-464 y224-788 | 344x564 | 55% |
| 6 | 14.80-18.00 | app store card with a download button | x152-472 y192-780 | 320x588 | 57% |
| 7 | 18.00-21.00 | browser window with a folder | x112-460 y340-788 | 348x448 | 44% |
| 8 | 21.00-24.00 | the same window, empty | x108-464 y344-788 | 356x444 | 43% |
| 9 | 24.00-27.00 | the same window, three folders inside | x88-484 y352-780 | 396x428 | 42% |
| 10 | 27.00-30.00 | stage empties to a single line of type | x88-484 y188-788 | 396x600 | 59% |
| 11 | 30.00-33.00 | product card, wide | x28-540 y340-788 | 512x448 | 44% |
| 12 | 33.00-36.50 | three product cards stacked | x28-544 y344-788 | 516x444 | 43% |

Two things to notice. First, the object width is not constant: it runs 320 to 516 px, 56% to 90% of the frame
width, so the stage is not a fixed box at all. Second, beats 7, 8 and 9 are the **same object** at three
moments: the window does not leave, it fills up. That is the accumulation pattern the owner is pointing at.

### 1.3 Boundaries are morphs, not cuts

Transition length measured as the continuous window where frame difference stays above 0.15, at the strong
boundaries:

| boundary (s) | transition | duration |
| --- | --- | --- |
| 0.20 | 0.00-0.50 | 0.50 s |
| 2.80 | 2.40-3.13 | 0.73 s |
| 4.20 | 3.97-4.63 | 0.67 s |
| 7.90 | 7.70-8.37 | 0.67 s |
| 10.50 | 10.30-11.00 | 0.70 s |
| 14.80 | 14.53-15.40 | 0.87 s |
| 18.00 | 17.70-18.20 | 0.50 s |
| 21.00 | 20.97-21.37 | 0.40 s |

Median 0.67 s, range 0.40-0.87 s. Our current cross-fade is 0.40 s, which is at the fast end of this range and
is a dissolve rather than a morph: two shapes overlapping, which the owner has already rejected once as a double
exposure.

### 1.4 Elements arrive on words, about one per second

Inside beat 5 the four list rows land at 11.27, 12.47 and 13.73 s after the object arrived at 10.50, roughly
1.2 s apart. Inside beat 9 the folders arrive at 24.97 and 25.77, 0.8 s apart. So the cadence of arrivals is
0.8-1.2 s, and every arrival is a distinct event inside a stationary object.

## 2. The schema

One beat declares one stage object. Everything else in the beat is a child of it.

```json
{
  "t0": 10.16, "t1": 15.92,
  "headline": ["تدوس <accent>Record</accent>", "أو ترفع الملف"],
  "object": {
    "type": "tray",
    "enter": { "from": "card", "t": 10.16, "dur": 0.62 },
    "exit":  { "to": "window", "t": 15.42, "dur": 0.50 },
    "box":   { "x": 0.13, "y": 0.24, "w": 0.74, "h": 0.52, "radius": 0.06 },
    "parts": [
      { "id": "arrow", "kind": "icon", "at": "كلام", "t": 10.90, "dur": 0.26 },
      { "id": "chip",  "kind": "pill", "at": "ترفع", "t": 12.66, "dur": 0.30, "text": "فويس نوت ٠:٤٧" },
      { "id": "bar",   "kind": "meter", "at": "بيتحول", "t": 13.40, "dur": 1.20 },
      { "id": "done",  "kind": "check", "at": "جاهز", "t": 14.80, "dur": 0.22 }
    ]
  }
}
```

Fields, and why each one exists:

| field | meaning | rule it enforces |
| --- | --- | --- |
| `type` | which component from the library | no beat may invent markup inline |
| `box` | normalised x, y, w, h, radius of the object | the stage band is 0.24-0.76 of height, matching the measured 44-57% object height |
| `enter` / `exit` | source and target shape, start, duration | morph, never a dissolve; duration 0.45-0.75 s, inside the measured 0.40-0.87 |
| `parts[].at` | the word that causes the arrival | a part with no word does not render |
| `parts[].t` | resolved word time, written by the build | keeps the cause auditable |
| `parts[].kind` | icon, pill, meter, check, text, row, folder | the library is closed; adding one is a decision, not a beat detail |

Two rules the schema cannot express in JSON but the engine enforces: a part may not arrive before its object
exists, and an object may not exit while a part is still animating.

## 3. The component library

Six components, all in the locked palette (ink #171211, purple #7C28E4, paper #F7F0E7, page #FBF4EC).

| component | geometry | parts it can hold |
| --- | --- | --- |
| `card` | the current rounded rectangle, radius 0.06 of width | text, rows, icon, chip |
| `tray` | wide rounded rectangle with a soft inner well and a rising arrow | arrow, chip, meter, check |
| `window` | browser chrome bar with three dots and a title, body below | folder, folder grid, empty state |
| `phone` | 9:19.5 rounded slab with a notch | bubble, chip, list |
| `stack` | three cards offset by 0.03 w and 0.02 h | card face, label |
| `glyph` | single icon on a paper tile | one glyph, one label |

Every component exposes the same three things to the timeline: `enter(t)`, `applyParts(t)`, `exit(t)`. The
morph is a shared function that interpolates `box` and `radius` between two components and cross-fades only the
parts that do not exist in both.

## 4. What this changes in the engine

Today `mk10.py` emits `html` per beat and `newscript10.js` builds a layer with that html. Under this design the
beat emits `object` instead, `buildLayer` asks the library for a component, and the boundary code calls `morph`
instead of setting opacity. The caption, the headline, the sound rules and the SFX registry do not change.

## 5. The pilot

Beat 3 (Record / upload) rebuilt as a `tray` object: the flat row becomes a tray with an upload arrow that draws
on «كلام», a file chip that lands on «ترفع», a progress bar that fills on «بيتحول», and a check on «جاهز», with
a morph in from `card` and out to `window`. Clip only, not the film, so it can be judged before anything else
is converted.

## 6. Icons

The owner's rule, in his words: «الأيقونات السهلة على إيدك ارسمها، لكن اللي مش واثق فيها استخدم أيقونات احترافية
من مكتبات. المفضل يبقا مكتبات.» So the library is the default and the preferred source, and hand drawing is
allowed only for a simple shape whose form is not in doubt. The up arrow that read as a digit was not that case.

Library in use: **Lucide** v1.89.0, ISC licence, vendored at `projects/reel_ref_clone/assets/icons/` with its
licence file beside the SVGs. The icons are inlined into the page at build time with `stroke="currentColor"`, so
the palette owns the colour and nothing is hand drawn. Icons taken so far: `mic`, `square`, `upload`,
`file-audio`, `check`, `pause`.

To add one: download it from the same version into that folder, and add a row here with its name and where it is
used. A new icon from a different library is a decision, not a beat detail.
