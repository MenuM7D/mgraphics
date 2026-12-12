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
