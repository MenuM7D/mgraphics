# Sound: many sounds, placed by what the film does

One sound effect for a whole film is not a soundtrack. The rule here is that a sound is earned by an event, the sounds
come from a real library, and the mix is checked for variety before a film can pass.

## The library

`assets/sfx/library/` holds 46 CC0 files in nine families, vendored with their licence texts and a manifest:

| family | files | earned by |
|---|---|---|
| `impact/` | 8 | an interaction's contact: something heavy meets something else |
| `fall/` | 3 | the approach: air and debris as a thing comes down |
| `card/` | 8 | cards placed and shoved: a row taking weight |
| `chip/` | 7 | chips landing and colliding: small objects with mass |
| `slide/` | 4 | a beat starting, a thing crossing the ground |
| `click/` | 5 | a control pressed |
| `tick/` | 3 | a caption line changing, a step counted |
| `confirm/` | 4 | a state change that lands |
| `deny/` | 4 | a state that fails or is refused |

Every pack is CC0 1.0: commercial use, no payment, no attribution required. Provenance (pack, licence file, source URL)
is in `assets/sfx/library/MANIFEST.md` and `assets/sfx/library/license/`. Nothing paid, no account needed. A film turns
it on with `"sfx_source": "library"` in its config.

## How a cue is placed (2026-12-13)

A cue is not one sound: it is an event built from layers. `sound/motion_sound.json` (v3) names, for each motion type,
the family, the offset window, the **layer recipe** (transient + body + tail, and a sub under the big impacts, never
more than three layers) and an absolute peak level; `engine/motion_sound.py` turns each declared motion into those
cues, and `gates/motion_cue_gate.py` holds both directions - no cue without a motion, no motion without its cue.

The family's dBFS is the level of the **event**, not of each layer: the layers are placed so their sum lands on the
table's number. Before that rule existed an impact overshot its own target by about 5 dB and the mix clipped.

## Nine families

| family | what it is | layers | sync window |
|---|---|---|---|
| `tick` | a short high click, no tail | 1 | -48..+218 ms |
| `knock` | a wooden contact, body 200-600 Hz | 2 | -283..-124 ms |
| `crack` | a bright pop with no bottom | 1 | -253..-197 ms |
| `tail` | decay and air, no transient | 1 | +120..+250 ms |
| `impact` | transient + body + sub + tail | 3 | 0..+280 ms |
| `whoosh` | a band-pass that travels 300 Hz -> 5 kHz, peak at 50-70% of its length | 2 | -600..0 ms |
| `riser` | filter and pitch climbing, ends on the event | 2 | -2500..0 ms |
| `swish` | thin and fast, 2-10 kHz | 1 | -80..+40 ms |
| `subdrop` | a sine falling 100 Hz -> 35 Hz, mono | 1 | 0..+60 ms |

The first five are measured on the reference reel. The last four are not: their descriptions and windows come from
`docs/SOUND_IDENTITY.md` (the sound-identity research), and each one says so in the table's own `evidence` field.

## The film's palette

Every film has its own sound. `engine/palette.py` builds it from `sha256("<slug>:<version>")` and nothing else:

* an **archetype** (`dry-close`, `warm-analog`, `cinematic-dark`, `bright-plastic`) = the processing chain the whole
  film goes through: pitch (+-1 semitone), EQ tilt, drive, room and reverb;
* a **pool** of 10 variant ids per family out of a 48-variant space, shuffled by the seed;
* the film's **fingerprint**, recorded in `projects/<film>/sound/palette.json` and in `sound/films/index.json`.

The same film rebuilds the same palette every time. A film whose pool shares more than 30% with any of the last five
films bumps its seed and re-rolls (up to eight attempts) - `gates/palette_gate.py` proves both halves: the palette
reproduces from its seed, and it is not the last film's.

## No repetition

A sample (family/variant) takes at most three cues in a film, comes back no sooner than eight seconds later, and no
family is more than 40% of the cues (`tick` is exempt: a tick is the film's punctuation). `gates/variety_gate.py`
counts all three from the film's own cue plan. Two films today: chat_apps 45 cues over 32 samples, shopping3 34 cues
over 32, busiest sample twice.

## The master, and the meter

**-14 LUFS integrated, -1 dBTP**, read with `ffmpeg -af ebur128=peak=true`. ebur128 is the reference: `loudnorm` in
measurement mode reported the same integrated value for two of our own files six dB apart, so it is not used to decide
anything. The chain is loudnorm two-pass, then gain **before** a limiter (`alimiter` at -1.4 dBFS), and it re-measures
its own output: a voice film with sparse cues carries a crest near 19 dB, and loudnorm alone stops at -15.6 LUFS
because reaching -14 would break its true-peak ceiling. `gates/loudness_gate.py` fails a delivered file outside
-15..-13 LUFS or above -1 dBTP.

## The gates

`gates/preflight.py` runs all 35. The sound ones: `sfx` (the declaration), `sound_source` (the engine voiced it),
`motion_cue`, `cue_family`, `cue_offset` (the level on each cue's own stem), `sync` (the onset inside the window),
`palette`, `variety`, `ingest`, `loudness`. Every one has a negative fixture or a proven failing case; the five added
on 2026-12-13 are wired into `.github/workflows/preflight.yml` with theirs.

Music is separate and still code-generated per film (`engine/synth.py`, mood per video), and it stays at least 12 dB
under the voice.



`engine/sfx.py` plans the cues from the film's structure, not from a schedule: an interaction's contact (impact), the
state it changes (confirm), the force passing on (card), a beat starting (slide), a caption line changing inside a beat
(tick), the end of the film (riser). The same plan drives the mix and the gate, so what is measured is what ships.

The file within a family rotates, offset by a hash of the film's name, so two films do not place the same file on the
same beat. `make_video.py` logs the result:

    mix: no music 10 sfx events, 10 distinct sounds, peak 0.40

## The gate

`tools/lint_config.py` plans the film's cues and refuses it when fewer than four distinct sounds carry four or more
cues, when one sound id is more than half of all cues, or when one family is more than 60% of them. A film of nothing
but ticks fails with the share it reached; the interaction demo's ten cues are spread over six families and ten files.

Music is separate and still code-generated per film (`engine/synth.py`, mood per video), and it stays at least 12 dB
under the voice.



## The motion table, in the owner's words (2026-12-12)

1. No cue without a motion, and no motion without its cue. Both directions are gated.
2. The family is a family the table holds. Where the reference gave a motion type a dominant family the table names it
   and the film cannot change it; where it did not - every type in this reel - the film names one and the gate checks
   the name.
3. The offset is inside the window, signed. Sound starts with the motion; a whoosh may lead it by 600 ms because its
   peak, not its start, is what lands.
4. The level is absolute dBFS, measured on each cue's own rendered stem.
5. A motion the film deliberately leaves silent is declared and counted in the report.
6. No rule here is invented: a rule the matrix does not support is not a gate.

## A hand-placed mix is an unverified mix (20 December 2026)

Five gates verify a film's sound against a declared motion table: `variety`, `sync`, `motion_cue`, `cue_family` and
`cue_offset`. They read `build/motions.json`, where every cue carries the motion it answers to and the offset the table
allows. A film whose cues are placed by hand in its own script cannot feed them: the cues exist, the tie does not, and
five gates that would have measured the sound pass over it.

So: **a film whose cues bypass the motion-sound plan is a film with unverified sound.** It may sound right, and nobody
has measured that it does. The object test of 20 December 2026 is one of these, and its gate list says so in one line
rather than leaving the absence to be noticed later.

The next film is built through the plan: `engine/motion_sound.py` turns each declared motion into its family and offset,
the cues are written by that path, and the five gates run on the result. Not retrofitted onto this one.

## A chain that reads audio never assumes a sample rate

20 Dec 2026, the full film: a 24 kHz take was read with the `wave` module and handed to the mixer as if its samples were
at the engine's 44.1 kHz. The voice played 1.84x too fast, an octave up, and stopped at 26.2 s of a 47.6 s film. Every
audio gate in this repo passed it - level per layer, LUFS and true peak, cue placement, bed under cue - because the file
was the right file at the right loudness and only the clock was wrong. The owner heard it in one sentence.

The rules that come out of it, and they are rules for the next film, not notes about this one:

1. **Ask the file.** `read_wav` resamples from the file's own rate to the engine's SR. No function that opens an audio
   file may assume a rate, and no project script may carry its own SR constant: `mix.py` reads `engine.synth.SR`.
2. **One clock.** A second rate constant anywhere in the chain is a bug waiting for the one take that is not at the
   house rate.
3. **A gate that asks whether the right sound is in the film.** `gates/voice_gate.py` correlates the delivered mix
   against the take the mix was built from and prints r, the lag and where the voice ends, with the same take at the
   wrong clock as a control (r 0.01). Level metering cannot see a clock error; correlation can.
4. **A master is the mix.** 20 Dec 2026 this build's `alimiter` returned a signal that shared nothing with its input
   (r 0.04 at every setting). Any master made through it is not the mix, whatever it measures. `tools/master_limit.py`
   does the limiting on the samples where it can be measured; `engine/sfx.master` still needs a limiter that is checked
   against its own input before it is trusted again.

**Twice in one day.** The same assumption broke two different things on 20 Dec 2026: the voice (a 24 kHz take read as
44.1 kHz) and a gate (every stem decoded at 48 kHz whatever the file was, which put one click's inter-sample peak 3 dB
above the level its table names and read as a hot cue). Both were fixed by asking the file. So, stated as a rule and not
as a story: **no code in this repo may name a sample rate for a file it did not open.** Read it with
`wave.getframerate()` or `ffprobe`, and resample once, at the door. A constant rate is a constant bug.
