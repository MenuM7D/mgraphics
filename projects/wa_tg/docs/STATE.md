# Where this build is

## Done
- `mk.py` builds `film.html` from `timing.json` (measured off `voice.wav` with Whisper; word times distributed by
  character weight inside each measured line span). 14 beats, 119 words, 27 caption chunks, 57.84 s.
- `docs/LINE_MAP.md` is generated from the build (`python3 gen_line_map.py`).
- Stills reviewed and approved: the two chat bubbles darkened, 1024 shown as 500 + 500 + 24 with the count under each
  block, the encryption seal inside the conversation card with the lock in an accent disc.
- `SOURCES.md` carries the provenance of both marks, every Lucide icon and the three faces (the manifest gate needs it).
- Progress is committed on the local branch `film/wa-tg`. Nothing has been pushed.

## Open
1. **The mix.** `sound/gen.py` (adapted from chat_apps) writes `build/decl_motions.json` -> cue plan -> mix, but it
   loops in the gain-correction pass and does not finish ("music 1 sfx events, 0 distinct sounds" repeatedly). Suspect:
   `cfg["music"] is None` while the mixer expects a bed, so the correction never converges.
2. **The bed.** The repo carries no music library (`assets/` has sfx and fonts only; chat_apps ships `"music": None`).
   The owner's rule wants a bed at -18 dB; it has to be generated with `engine/synth.py` or a licensed free track has to
   be logged. Decision pending with the main agent.
3. **Render speed.** 0.6-2.7 s/frame instead of chat_apps' 0.4 s/frame (3470 frames = 35 min to 2.5 h). Profile before
   committing to a long chunked render: try removing the caption `text-shadow`, the panel `box-shadow` and the
   `.field.big` gradient in turn, measuring 12 frames each time.
4. **Gates and CI.** `gates/preflight.py --project projects/wa_tg` from the repo root, then push `film/wa-tg` only and
   report the Actions run. No merge to main without asking.

## Commands
    python3 mk.py && python3 gen_line_map.py          # rebuild the film from the timing
    python3 shot.py --html film.html --dur 0 --stills 4,8.5,11.9 --out /tmp/sh   # stills, no preflight
    python3 shot.py --html film.html --dur 57.84 --fps 60 --start N --end M --keep --out frames   # a chunk of frames
    python3 sound/gen.py                              # cue plan + mix (blocked, see above)
