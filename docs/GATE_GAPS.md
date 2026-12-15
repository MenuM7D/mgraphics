# Gates that are built, proven, and not yet wired

This repo's rule is that a gate is registered in the coverage table, wired into the workflow, and carries a known-bad
input it is proven to reject. Three of the picture gates and the sound-coverage gate cannot hold all three of those
today. They are listed here rather than left out of the tree, because a gate that exists and never runs is the same
failure as a rule nobody measures.

## vertical_balance_gate.py, layout_variety_gate.py, static_tint_gate.py

Built and calibrated on the reference film (gpt63_astra-f85a393e, 14 beats), and each one is proven to reject the build
the owner rejected (FINAL2: balance on beats 9/11/14, variety on 10->11, tint on 1/2/3/10/11).

**Blocked on:** a fixture film that carries the reference's own bands. The only film fixture in the repo is
`fixtures/golden_pilot`, which is three beats of one moving block on a cream ground; the balance gate is right to refuse
it (0.122 and 0.149 against the reference's 0.169 and 0.250), and registering it there would either turn CI red or
force the fixture to be built to satisfy the gate, which is the fudge these gates exist to prevent.

**What the fixture has to be:** a short film, built in the repo, that carries the reference's own numbers - the
bottom-third ink shares of `REF_BOTTOM` for as many beats as it has (0.1178-0.4583 across the reference's 14), a
caption band at 70-79% of the height, and at least two consecutive beats whose 6x8 ink maps differ by the reference's
own closest pair (4 cells). It also has to be a film git may carry: built by a script at run time, like
`fixtures/negative/progress_rail/make_rail.py`, never committed as an mp4.

## sfx_coverage_gate.py

Built and proven against the film as it stands: 88 declared arrivals, 56 sound events on the effects bus, 75 arrivals
with no sound of their own. It reads the arrivals from the shipped page and the sound from the decoded effects bus, so
it measures the film and not the plan.

**Blocked on:** the mix itself. Registering it now would make coverage red on a film whose effects were planned against
an older element table. It goes into the coverage table and the workflow in the same commit as the re-timed mix, which
is the next piece of work.

## The rule the coverage gate enforces

Every element that appears gets a sound, no exceptions. On top of that, the timing rules measured from the reference
and from the sound-placement study: an arrival's sound lands about 13 ms after the element settles and never before; an
impact sits on the start of a movement; a whoosh peaks 100-250 ms before the cut it leads into; the effects sit under
the music; and the delivered mix keeps the reference's loudness with a peak no higher than -1 dBFS.

## ink_gate.py

Built and calibrated on the reference film, and it passes the proof film: `fixtures/golden_pilot` reads 18 frames,
median 0.413 against the reference's 0.336, min 0.300 against the reference's floor of 0.090.

**Standing down, documented, on two fixtures** (see `STANDDOWN` in `gates/preflight.py`):

- `fixtures/golden` — a 1.5 s encoded fixture built for `deliverable_gate`. Too thin to carry reference-grade
  composition: at 0.50 s it uses 0.052 of the scene band against the floor of 0.090. The gate is right to refuse it;
  the fixture was never built to be a composed film.
- `fixtures/soundcheck` — a 4.5 s film built for the loudness rule. It carries sound, not composition, so there is
  nothing for an ink measurement to judge.

A stand-down is not a pass and not a failure: it is printed as `down` in the coverage table and repeated in the summary
with its reason. The gate still runs, and has to pass somewhere, or the coverage run fails for it.

**Blocked on:** the same fixture film the three picture gates above need — one that carries the reference's own bands.
Until it exists, making either thin fixture pass by adding ink would be the fudge these gates exist to prevent, and
lowering the floor to the fixture would be worse.

The threshold does not move. The pilot's composition does not move.
