# Next build, owed items

Recorded 08:29, after the film went to the owner. Nothing here changes the delivered film.

1. **The frozen outgoing side at 22.34 s (shot 11 → 12).** Measured on the delivered frames: max frame-to-frame
   change 0.020 over the 3 frames before the cut, against a frozen floor of 0.02. That shot stops moving on its last
   frames, which is the one thing the still gate's "no shot is ever still" rule is about and the one cut-overlap item
   that is real. Fix in the next build by giving shot 11 a life that runs to its last frame.
2. **cut-overlap on the delivered film is otherwise clean.** After the 200 ms window change (commit 9dca37a) the only
   failure is item 1: every cut changes the picture over the 200 ms centred on it by at least 3.490, against a film
   median of 0.700 and a p90 of 2.517 over the same window.
3. **Every cut is a hard switch.** Measured on the frames: the picture one frame after each of the 22 cuts already
   carries 0.79 to 1.05 of its whole 200 ms change, so there is no cross-fade anywhere in the render. Cuts that read
   soft (10.92, 12.84, 14.52, 17.62, 19.30, 28.56, 29.62, 31.70, 33.86, 36.62, 39.96, 45.32) are soft because the two
   shots either side share the paper tone and composition, not because of a transition curve. Making the transition
   shorter would change nothing; the lever is contrast between adjacent shots at the cut.
