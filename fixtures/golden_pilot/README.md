# golden pilot

A real film, small enough to render on every push: nine seconds, 1080x1920, 60 fps, one block travelling the frame
for the whole take and three caption lines that swap on the first measured word of the line.

It exists because the two picture gates (`visual_density_gate`, `sentence_element_gate`) score a *delivered* film
against the approved reference film, and the repo carries no produced file. Without the pilot, CI would either skip
both gates or score a fixture that is not a film. With it, both gates run on a real film every time, and a gate that
breaks is caught here instead of on a delivery.

    python3 fixtures/golden_pilot/make.py     # renders film.html -> master.mp4 (not committed)

`alignment.json` is the pilot's measurement: it is also the marker both gates use to tell a delivered film from a
fixture. A directory with an mp4 and no alignment.json is not a film and is skipped by name, never scored.
