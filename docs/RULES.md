# Rules

The eight rules this project runs on, what enforces each one, and where the evidence is. `docs/STYLE_LOCK.md` holds
the style (bands, transitions, captions, type, beats, voice); this page holds the rules about how the work is done.
Read `docs/DEFECTS.md` before you build: every row there is a mistake that already cost a delivery, and the row says
which gate stops it happening again.

| # | rule | enforced by |
| --- | --- | --- |
| 1 | Nothing moves without a cause in the voice or in new information | `docs/STYLE_LOCK.md` 2, `gates/phrase_gate.py`, `gates/trigger_gate.py` |
| 2 | Icons are vendored files, never drawn; a declared plot of measured data is not an icon | `gates/icon_gate.py` |
| 3 | A film starts from the library and adds to it | `gates/library_gate.py`, `library/registry.json` |
| 4 | No render starts with a red gate | `gates/preflight.py` |
| 5 | One encode path, and it cannot write an unplayable file | `gates/encode_gate.py`, `tools/encode_film.py` |
| 6 | Sound is chosen per film, with its source and licence recorded | `gates/sfx_gate.py`, `docs/SFX_REGISTRY.md` |
| 6b | A narrated film ships with a bed and a cue on every transition and caption change, and the mix keeps the measured hierarchy | `gates/sound_gate.py`, `sound/reference_mix.json` |
| 7 | Measure it, and say what was not measured | `docs/STYLE_LOCK.md` 8, every report |
| 8 | A caught defect is closed by a guard, not by an intention | `gates/defects_gate.py`, `docs/defects/register.json` |
| 9 | Which projects exist is declared once, in `projects/status.json`, and every tool reads it | `tools/lint_config.py`, `gates/preflight.py` |

## 2. What counts as an icon, and what does not

**20 December 2026.** The icon gate read every inline `<svg>` in a film as an icon. On the object test that failed
honest work twice: the grain texture in the CSS (a background painted through a data URI, never an icon) and the
waveform, which is the take's own loudness drawn bar by bar from a measured envelope. The waveform is the one object in
that film which is literally data, and the gate's answer to it was "drawn by hand".

The rule is now explicit, in the gate's own docstring and here:

- **An icon** is a file from a vendored library, used as the library drew it, every shape carrying its geometry. It is
  compared against the vendored library by shape signature.
- **A background texture** painted through a CSS data URI is not an inline icon and the rule does not reach it.
- **A plot** is declared by the film: `data-plot="waveform"` plus `data-source="<the measured file it draws>"`. It is
  held to the plot rule instead: every shape carries its geometry, there are at least eight shapes (a plot draws data,
  a logo has a few shapes), and the source is named. It is never compared against the vendored library, because no
  library can contain a waveform that does not exist yet.

The reason to write it down: a gate that fails honest work teaches the next person to stop doing honest work. The
cheaper fix was to redraw the waveform as a picture the gate would accept, and that would have made the film worse to
make the check happy.

## 1. Nothing moves without a cause

Every move is caused by the voice or by new information on screen. An element that animates because the timeline had
room is the mistake the owner rejected in one sentence: «كل حاجة في الفيديو بتتحرك بدون فايدة حرفيًا». Two corollaries
are now gates:

- **Trigger.** A control cannot act before its activation. The voice-note waveform does not move until the play press
  (`gates/trigger_gate.py`: 12 samples between the beat's start and its trigger must be identical).
- **Phrase coverage.** A thing that stands for a phrase moves across the whole phrase, not at its end. The record
  tile's meter starts on «وتتكلم» and keeps moving until the line is over (`gates/phrase_gate.py`: 24 samples need at
  least 8 distinct states, at least 3 in the first 40%).

A film declares both in `<project>/gates/motion.json`: one entry per animated element with `beat`, `selector`, `t0`,
`trigger`, `trigger_name`, `active_end` and `why`.

## 2. Icons are vendored, never drawn

An icon is a file from a vendored library (Lucide, ISC, pinned in `assets/icons/` with its licence). It is inlined as
the library drew it: strip `class`, `width` and `height` from the **root `<svg>` only**, because inner shapes need
their own geometry (the copy icon's `rect` without `width`/`height` draws nothing, which is how a broken copy icon
shipped in every frame). When Lucide has no fit, add and pin another library; do not draw the shape.

`gates/icon_gate.py` matches every inline `<svg>` in the film against the vendored files by shape signature, and fails
any shape that is missing the geometry it needs.

## 3. A film starts from the library and adds to it

`library/` is the set of components that passed the gates on an approved film: markup, the effective CSS rules, the
timeline branch, and a contract naming its trigger and its measured span. A new film reuses those components, and
whatever it invents that is worth keeping is added back with `python3 library/build.py --from <film>`. A film never
forks a new look and never starts from scratch, so the work accumulates instead of resetting each time.

`gates/library_gate.py` reads the film's beats and fails any component kind that is neither in the library nor
declared as a new component in the project's `gates/motion.json`.

## 4. No render starts with a red gate

`python3 gates/preflight.py --project <project>` runs every gate and exits non-zero on any failure. A failing gate with
a true reason beats a passing gate with a borrowed number, and no gate is skipped on a final.

## 5. One encode path

Every delivery is encoded by `tools/encode_film.py`: `-pix_fmt yuv420p -profile:v high -level 4.2`, with every
segment and the muxed master probed. `gates/encode_gate.py` fails the build if the pins go missing or if anything else
in the pipeline starts a video encoder. A file that is not yuv420p / High is not a delivery, whatever it looks like on
this machine.

## 6. Sound is chosen per film

There is no canonical cue set and no base layer («مفيش حاجة اسمها هما الاساس»). Every film picks the sounds for what
happens in it and records each one: where it came from, its licence, the event it sits on. `gates/sfx_gate.py` reads
`<project>/sound/cues.json` and checks the declaration. Music is the owner's choice; a track is never picked for him.
Audio design is open (`docs/STYLE_LOCK.md` 7), so a film with no sound design passes with a named line, not a silent
skip.

## 7. Measure it, and say what was not measured

Numbers, not adjectives: bands as a share of frame height, caption visibility counted frame by frame, a cue's frame
computed from the timeline. A report states what was measured, on which file, and what could not be checked. A claim
with no measurement behind it is not a result. Type is measured the same way: `tools/check_font_traps.py` reads the
project's strings and flags every word carrying a Cairo Black trap, so a join that draws wrong is caught at final size
instead of on a thumbnail.

## 8. A caught defect is closed by a guard

`docs/defects/register.json` holds one row per defect that was actually caught, with the date, who caught it, the
symptom as it looked on screen, the root cause, the gate or rule that now prevents it and the file that enforces it.
`docs/DEFECTS.md` is rendered from it. `gates/defects_gate.py` fails preflight while any row is open, when an enforcing
file has gone missing, and when the page has drifted from the register. Adding a defect row is part of fixing it.

## 9. One declaration of which projects exist

**20 December 2026.** The preflight already read `projects/status.json`: every project says `current` or `archived`, an
archived one is printed with its reason and skipped, and a project with no entry fails the run. The standing-rule lint
did not read it. It listed every directory with a `config.json`, so an archived film was still linted: on 20 December
that was 82 broken rules reported against a project the preflight had already stopped measuring. Two tools disagreeing
about which projects exist is not a strict gate, it is noise that makes a green build impossible.

The lint now reads the same file and prints the archived projects it skips, with their reasons. Its repo-wide rules
(a committed mp4, a file over the size cap) follow the same declaration: a rule about what a live film may carry does
not reach into a film that is kept as reference. What it checks is unchanged, and a project with no entry is still
linted, so nothing can hide by staying undeclared. **No second skip
mechanism exists and none may be added:** if a film should stop being measured, it is archived in `projects/status.json`
with its evidence, and both tools follow that one line.

## 10. A project never names a file by an absolute path

**22 December 2026.** `projects/wa_tg_senses/sound/gen.py` read its voice from
`/downloads/speech-20261219-122729-91077178.wav` — a path that existed on the machine the film was built on and on no
other. The project declared no sources, so `tools/project_sources.py` called it ready, the mix step ran on a runner,
and it died there. The job went red under a message about the coverage step, because nothing in the run could see that
a path had been assumed.

A path is not a source declaration. What a project needs from outside the repo it declares in `sources.json` and reads
relative to itself, or from an environment variable the workflow sets — `MG_VOICE` for a take, `VO7_SEGMENTS` for a
segment file. Then a checkout without the file says **skipped: missing source** instead of failing, and the same code
runs on a laptop and on a runner.

`gates/absolute_path_gate.py` enforces it on every current project: it reads the project's own code, config, script and
page files and fails any path that starts inside somebody's home, downloads, mounted volume or another machine's drive.
`/tmp` and `/var` are scratch and are allowed: they exist everywhere and a project may write its own log there. The
gate is proved against a fixture that names `/downloads/voice.wav`, and it is declared in `gates/needs.py` like every
other gate.
