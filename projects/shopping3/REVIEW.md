# Delivery review

Two passes run on the finished file, after the gates are green and before it is sent.

## 1. A second pair of eyes, one question

The film is opened cold - not by the person who built it - and the only question is: **what are the first three things
you would fix?** Not a design review, a finishing review. The answers are recorded here with their timecodes.

### shopping3 v3, 12 Dec 2026

1. **7.0 s, the cross-fade into beat 2.** The incoming tray is a ghost: the outgoing headline is still at full strength
   while the new object is at partial opacity and its pale content sits at 0.80. Read cold, that frame is "an empty box
   with faded text", not "the next object arriving". Either the fade is shorter or the incoming content starts higher
   than the outgoing drops.
2. **9.0 s, the category wall.** Chips that have not had their word yet read as *disabled* UI, not as "not yet spoken" -
   grey fill, grey text, no border weight. The accent chip «غيرها» is pale blue in the same state, so the one thing that
   should stand out is the quietest thing on screen.
3. **Every beat, the sweep.** The accent rule reads as a stray underline rather than a designed element: in beat 1 it
   floats under the chip row detached from the bars, and in beat 3 it hangs below the two cards in empty ground. It is
   real motion, but it does not look intentional yet.

Also worth a look: in beat 1 the third bar is narrower than the first two, which reads as an accident rather than a
choice.

## 2. The 60 fps check

`gates/motion_rate_gate.py` measures the delivered file, not the frames that went into it: it decodes the mp4 and asks
whether the picture is new on each consecutive frame in the band where the film moves. A 24 fps hold saved into a 60 fps
container reports 60/1 to ffprobe and looks fine to every metadata check; it fails here.

    region 1080x420 at 0,1000 (the band that holds every object's bottom edge)
    frame pairs 1422, changed 1371 -> 57.8 distinct pictures per second
    PASS motion-rate

The same test on the same film re-timed to 24 and re-encoded into 60 (`fps=24,fps=60`): 36.5 pictures per second, FAIL,
while ffprobe still reports 60/1.


### shopping3 v4, 12 Dec 2026

The five notes on v3 were fixed: the sweep is gone (it read as a stray rule in every position it was tried in, and the
owner's rule was "if it is not part of the design, remove it"), the push is now the object moving 100% -> 102% under its
own beat, the chips carry a real edge with no grey fill, «غيرها» is solid accent with white ink, and the three bars share
one mark box so no row looks narrower by accident.

Cold review of v4, same one question:

1. **7.0 s, the cross-fade.** Both objects are on screen at once and both half-visible: the bars and the «3 منصات» chip
   of beat 1 sit behind the arriving Amazon tray. The headline has already turned to «أمازون فيها كل حاجة» while the
   caption still reads «منصات أنصح بيهم». The eye gets two objects and two ideas in the same half second.
   *Measurable*: the outgoing layer's opacity and the headline's turn point are both numbers; a gate could require the
   outgoing content to be under 10% before the incoming headline turns.
2. **2.0 s, the three bars.** Even at full strength they read as a faded list: the marks are small inside 152 px pills
   and the role words sit far from them. *Human visual review* - no number states "reads as faded".
3. **9.0 s, the un-lit chips.** With a white fill and a light edge they still read as disabled rather than "not yet
   spoken"; the difference between a lit chip and an un-lit one is only the ink weight. *Human visual review.*

Gates at the time of this review: 26 green, `motion_rate` 55.4 pictures per second on the delivered file.

## The owner's verdict on v3, and what it changed (2026-12-12, after the cold review)

He watched v3 and stopped on one thing: «كلو تمام بس شريط التقدم الي ف كل المشاهد م عايزو». The bar was the accent
rule that crossed every object, and it is in all four beats: measured on v3, a 4 px bar at y=1256 in beat 1 grows from
127 px to 814 px, and each beat has its own. It reads as a progress bar, so it was removed rather than restyled.

The cold review above did not name it. That is the honest gap in this review pass: it was looking at the composition
and the words, and a thin bar under the object read as part of the object. The gate is the answer to that, not a better
reviewer: `gates/no_progress_gate.py` now measures every beat of the delivered file for a thin flat bar whose length
grows monotonically, and it fails v3 in all four beats (127->814, 129->930, 130->520, 123->633) and passes v4.

What the film does instead, since the removal left the beat with no motion: the object pushes from 100% to 102% across
its own beat. It is the object moving, not a device drawn beside it.

The three notes above stand as the cold review of v4. Measured on the delivered file: 27 gates green, `no_progress`
clean, `motion_rate` 55.4 pictures per second.
