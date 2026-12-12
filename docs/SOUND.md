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

## How a cue is placed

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



## The motion table (2026-12-12)

Sound is not chosen per element any more. `sound/motion_sound.json` names, for each motion type, the family, the offset
window, the layer count and a dBFS target before final mix normalization; `engine/motion_sound.py` plans from it and `gates/cue_*_gate.py`
holds the plan to it. The rule in the owner's words: «حرفيا كل حركة لها SFX والSFX متماشي مع الحركات بالميلي سلك».

1. No cue without a motion. Every motion is voiced or records why it is silent or its caption cue was suppressed.
2. The family is the table's for that motion type; a type with two families must say which one it took.
3. The offset is inside the window, signed. Sound starts with the motion; up to 50 ms of lead is normal for a swish.
4. The gate compares scheduled cues with actual mixer events. If a current MP4 is available, the gate checks its decoded audio duration and RMS against the normalized mix WAV.
5. No rule here is invented: every number comes from `docs/SFX_MATRIX.md`, and a rule the matrix does not support is
   not a gate. The one that was invented - a family may not serve two motion types in a row - is withdrawn.
6. A motion the film deliberately leaves silent is declared (`family: null`) and counted in the report. The opening caption and caption advances within 50 ms of a non-caption cue are recorded as suppressed.
7. A motion-table mix needs at least three sound families, none over 50%. Layers of one declared event may land together; the six-frame floor still applies to unrelated events.
