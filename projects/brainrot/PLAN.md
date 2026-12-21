# Film 3 — «التعفن الدماغي»: the beat plan

Written before the take lands. Timecodes are added from the take's word timings; nothing here is a still, and every
motion below comes from its own line's idea rather than a float.

The claim the picture has to carry: **what breaks is not your attention span, it is finishing.** The film never says
"TikTok rotted your brain"; it says the number everyone quotes is a chain of re-quotes, the science says the capacity
holds, and the thing that measurably breaks is finishing a thing you started.

## The one object

There is one element in the film, and it is recomposed, never re-invented: a **track**.

| part | what it is | fixed geometry |
| --- | --- | --- |
| track | the empty rail the fill runs in | 760 x 22 px, radius 11, centred, top 860 px |
| fill | the part that is done | grows right-to-left (RTL), same radius, accent `#7C28E4` |
| readout | the number the fill stands for | Noto Kufi Bold, under the track, 64 px, ink `#171211` |
| thumb | the thing that swipes it back | 96 x 96 circle, ink at 0.90, sits above the track's right end |

The fill's *meaning* changes per beat and that is the whole film: seconds of attention (1-2), a chain of re-quotes (3),
studies in a meta-analysis (5-6), an effect size (7), boredom (8), a film that finishes (9-10). The track never moves;
what it is counting does. That is what makes it one object instead of ten inventions.

Palette is film 2's, unchanged, and every value is above the floor in `docs/STYLE_LOCK.md`: ground `#FEFAF4`, ink
`#171211` (17.85:1), secondary grey `#74706B` (4.73:1), accent `#7C28E4` (white on it 6.30:1), chip `#F7F0E7`.

## No device

There is no phone in this film. The frame's field is the page itself, and every object sits on it as a thing in the
shot. That is the point of the film: the style has to hold on objects and type. Coverage is the gate to watch (see
the end of this file).

## The ten lines

Each line is one beat; a line that carries two clauses gets two caption lines inside the same beat, cut on the word.

**1 — the claim everyone repeats.** Headline: «فيه جملة بتتقال كل يوم». The track sits at 0% with the thumb
suspended above its right end. Motion: the track trembles twice (2 px, 90 ms apart), the thumb descends and stops
just short of touching it. The tremble is the claim being repeated, the descent is someone about to watch.

**2 — the number.** Headline: «٨ ثواني أقل من سمكة». Two cards, «٨ ثواني» and «٩ ثواني», plus a Lucide fish icon
between them. Motion: the cards converge toward the centre, the 8 grows 1.0 -> 1.35 as it arrives, the fish drifts
right-to-left across the gap. The readout under the track runs 0 -> 8.

**3 — the debunk.** Headline: «الرقم مش من بحث». Three cards in a chain, right to left: BBC, Microsoft Canada ٢٠١٥,
Statistic Brain. The track becomes the connector between them. Motion: the connector draws right-to-left and each
card locks with a 4 px settle as the line reaches it; the fill behind the chain is the track filling with a number
that is not a study. No strike-through, no "wrong" stamp: the chain itself is the argument.

**4 — the science holds.** Headline: «القدرة نفسها مش بتقل». A card carrying «Nature» and «٦ مايو ٢٠٢٦», and one line
under it that types character by character. Motion: the card drops from above and settles, the underline types from
right to left, the readout holds at full.

**5 — the big review.** Headline: «٧١ دراسة و٩٨ ألف واحد». The track becomes a grid: 71 squares in a 71-cell rail,
filling in sequence while a counter runs to ٩٨٬٠٠٠ beside it. Motion: the squares fill in a right-to-left sweep, the
counter races with them and settles.

**6 — what that review actually measured.** Headline: «١٤ دراسة، كلها في الصين». The same grid: a dimming sweep
leaves 14 squares lit, each tagged «الصين», and a tag «ارتباط ≠ سببية» stamps under the grid. Motion: the dim runs
over the 57, the 14 hold their light, the stamp lands with a 3 px settle.

**7 — the study that measured the phone.** Headline: «مفيش علاقة بالانتباه». Two rows, axis labels «attention» and
«memory», values «٠» and «−0.15». The track here is the zero line, and the memory row's fill runs below it. Motion:
the zero locks and greys to `#74706B`, the −0.15 descends below the line and locks.

**8 — what actually happens.** Headline: «اللي بيتنقل بيحس بملل أكتر». Two tracks: one returns to zero on every
swipe, one keeps going; a boredom meter stands beside them. Motion: seven resets, and the meter steps up on each
return. This is the beat that has to be felt rather than read, so the resets are the motion and they are timed to the
words «بتسحب… يبان ممل… وتسيب».

**9 — the turn.** Headline: «اللي بيتكسر إنك تخلّص». One track completes to ١٠٠٪ while the two tracks of beat 8 dim
into the background. Motion: a deliberately slow fill, and the ١٠٠٪ mark arriving as the fill reaches it.

**10 — the only instruction.** Headline: «جرّب مرة واحدة». The track at ١٠٠٪ with a check drawn on it. Motion: the
check draws itself in 0.5 s and the frame settles with a 2 px breathe; the settle is the motion, and the beat is the
quietest in the film on purpose.

## Captions

One wide line per caption chunk in the caption band (y 1385), measured with the caption's own font, nothing under the
words. A line longer than the band splits on its clause, never mid-phrase. The headline is a separate string above
the object and is not the caption.

## On-screen strings that are not in the spoken line

The script's own element column names these, and they go on screen as data: «٨ ثواني», «٩ ثواني», «الصين», «٧١»,
«٩٨٬٠٠٠», «١٤», «٤٩٧», «١٢٠٠», «−0.15», «١٠٠٪», «attention», «memory». Every one is either in `script.txt` already
(the digits are) or declared in `gates/ui_labels.txt` as a label the script's element column produced, so
`script_match_gate` can tell an axis label from an invented word.

## The coverage risk, stated up front

This film's band is a cream page with objects on it. If the objects leave the page as the band's dominant colour for
long stretches, coverage reads the frame as empty page, which is the same defect class that retired the old contrast
quantity from that gate. The plan answers it by keeping the track, the grid and the cards large in the band: the grid
of beat 5-6 alone covers most of it, and beats 1-2 carry the track plus a card in the band at all times. If a beat
still measures under the floor on the render, the frame and the number come to main before anything is changed.
