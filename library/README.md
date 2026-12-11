# The component library

The starting set every film builds on. Each component here was taken apart from a film the owner approved, so the
library cannot drift from the picture that passed: `library/build.py` reads the film's own HTML and writes, per
component, the markup it carried, the CSS rules that actually reach that markup, and the timeline branch that animates
it. Nothing here was redrawn by hand.

    library/stage/                 the frame: type, ground, headline, caption pill, rail, handle
    library/components/<slug>/     one object per beat kind
        component.json             the contract: trigger, active span, measured box, which gates it passed
        markup.html                the template, exactly as the film carried it
        style.css                  the effective rules, last definition wins, dead rules dropped
        timeline.js                the applyAnim branch, driven by the voice clock
    library/registry.json          the index a new film reads
    library/assets/                the vendored icons and the three faces the style needs

## How a film uses it

1. `python3 library/check.py` - proves the library still matches the film it was built from.
2. Take the components the film's lines need. A beat's object comes from its own sentence: the library is a set of
   forms that work, not a schedule.
3. Declare every animated element in `<project>/gates/motion.json` (trigger, phrase span), so `trigger_gate` and
   `phrase_gate` can measure them.
4. Whatever the film invents that is worth keeping: `python3 library/build.py --from <film>` and it joins the set.
   `gates/library_gate.py` fails a film that uses a kind which is neither in the library nor declared new.

## What a component must have passed

Only components that passed the identity gates on a real film enter: nothing moves before its trigger, a meter spans
the phrase it belongs to, every icon is vendored and draws. A component whose contract is empty is a shape, not a
component.

## The icons and the faces

`library/assets/icons/` is the Lucide set the films use (ISC, licence file alongside), and `library/assets/fonts/` is
Cairo Black, Noto Kufi Arabic Bold and DejaVu Sans Mono Bold. Icons are never drawn: when the set has no fit, add and
pin another library.
