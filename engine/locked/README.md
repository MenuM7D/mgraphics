# engine/locked - the build chain that produces the locked style

These four files are the exact chain that rendered the approved film on 2026-12-10. They are here because they are
the reference implementation of `docs/STYLE_LOCK.md`: if a question comes up about what "sequential cross-fade" or
"the card band" means in code, this is the answer, not a description of it.

| file | what it does |
| --- | --- |
| `template.html` | the frame: ground gradient, logo dots, handle, headline box, card, caption pill. The bands are absolute pixels on 1080x1920, so a change here is a style change. |
| `mk.py` | builds the scene HTML for one film from a beat list: headline lines, card rows, caption chunks. |
| `render.py` | renders frames from the template and encodes with ffmpeg (60 fps, crf 18). |
| `build_sfx.py` | builds an SFX track from cue times. The cue set in this copy is the one-off from the approved film, kept as an example of placement, **not as a default**: see `docs/SFX_REGISTRY.md`. |

A new film copies these into `projects/<name>/` and changes only the content: the beat list, the card rows, the
headline lines. Changing a band, a size, an easing or a transition curve is a change to the style, and the style is
locked by `docs/STYLE_LOCK.md`.

The film these were used for is the approved voice-note film of 2026-12-10. The mp4 is not committed: no produced
file goes in this repository.
