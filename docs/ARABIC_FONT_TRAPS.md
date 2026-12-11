# Arabic font traps

Faces in this repo do not all draw Arabic joins correctly. A line can be spelled
right in the source and still read wrong on screen. This file records the traps
we have measured and the rule that follows from them.

The rule is not "avoid a letter". It is: **read every line at its final size
before it ships, and where a join misdraws, set that word in a second face
inside the line.** Changing the copy to dodge a font is a workaround for one
video; the face rule is the durable fix.

## Measured traps

### 1. Cairo Black: ه drawn as a closed loop

Cairo Black draws U+0647 as a loop that reads as م. «اه» reads as «ام».
Found Dec 9, 2026 while building the reel-clone film (beat 5, the raw
transcript row).

### 2. Cairo Black: medial ن before ي drawn with two dots

Cairo Black draws a medial U+0646 followed by U+064A with two dots, the shape
of ت. «يعني» reads as «يعتي»; «وكلمني» reads as «وكلمتي».

Found Dec 10, 2026 in the same film. The source string was correct
(U+0648 U+0643 U+0644 U+0645 U+0646 U+064A) and the browser still rendered it
with two dots, which is how it reached a review as a "typo". Confirmed as a
face problem and not a string problem by drawing the same words in both faces
with HarfBuzz shaping (PIL with raqm, `direction="rtl"`, `language="ar"`):

| word | Cairo Black | Noto Kufi Bold |
| --- | --- | --- |
| يعني | ن drawn with two dots, reads يعتي | correct, one dot |
| وكلمني | reads وكلمتي | correct, one dot |
| دقيقتين | correct (ن is final, not medial) | correct |

So the trap is narrow: it is the **medial** ن joined to ي, not every ن. Final
ن is fine.

## What to do

- Set any word carrying medial ن + ي in Noto Kufi Bold inside the line, the way
  the ه words already are. Keep the surrounding words in the display face.
- The substitute face is a touch lighter than Cairo Black at the same size. At
  caption sizes the difference does not read; at headline sizes check the line
  once on screen.
- Before a line is approved, look at it at final pixel size. Source review
  cannot catch this class of defect, and neither can a spellcheck.

## Checking

`tools/check_font_traps.py` scans a built HTML file and lists every word that
carries one of the measured traps, so a reviewer knows which words to read
closely. It reports candidates, it does not judge them: the answer comes from
looking at the rendered line.

    python3 tools/check_font_traps.py projects/reel_ref_clone/film8.html

Add a new entry to the trap table whenever a face is caught misdrawing a join,
with the word, the face, what it reads as, and the date it was found.
