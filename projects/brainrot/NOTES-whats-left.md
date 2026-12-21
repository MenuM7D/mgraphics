# Film 3 — what is done and what is left

## Done
- take: take.wav, 71.245 s, spliced from the main take + the line-8 re-take at the two zero-sample points
  (51.566 s and 54.483 s in the old take), equal-power 4 ms crossfades, no click (max |diff| at the joins 0.022 and
  0.0003 against 0.58 elsewhere). take_orig.wav and retake_line8.wav kept beside it.
- spoken.txt: script.txt with line 8's acronym spelled as letters and its two numbers spelled out. script.txt is
  untouched and is what script_match_gate reads.
- alignment.json: CTC forced alignment (wav2vec2 Arabic, 20 ms frame), 158 words, voice 71.245 s. The new line was
  aligned on its own slice and the rest shifted by +2.173 s, which is the exact length the splice added.
- cut_table.json: 32 shots, film 72.01 s (last word 71.01 + 1.0 s tail).
- film.html + mk_full.py: the page. World = an endless feed of unreadable cards sliding up behind a sheet of paper.
  One object (a track) recomposed per shot group; renderers are keyed per shot via b.r, and state that runs across a
  group uses b.g0..b.g1.
- gates/declaration.json (32 shots), content/strings.json (84 approved, including the Arabic fragments the gate
  reads out of mixed Latin/Arabic headlines), gates/ui_labels.txt (انتباه / ذاكرة and the numeric labels).
- script_match_gate: PASS (33 strings on screen, 84 approved, 12 declared labels).

## Left, in order
1. contrast_gate with MG_PROJECT=$PWD/projects/brainrot: it needs more than 110 s over 32 shots, so run it detached
   (setsid) and poll the log. It measures 32 shots x 4 samples.
2. mk_plan.py for this film: caption_chunks.json, build/motions.json (cues per shot and per motion) and the plan
   report, then mix.py -> build/audio.m4a on the same 25-cue discipline as film 2 (bed >= 15 dB under every cue,
   -15 LUFS, true peak under -1.0).
3. Render: 4321 frames at 60 fps into build/frames. render.py runs preflight first on every invocation, which costs
   ~2 min per chunk, so use a chunked CDP filler like /tmp/fillg.py (film 2's) pointed at this project.
4. Encode with build/audio.m4a, then gates/preflight.py (must be all green, no override), then
   tools/review_frames.py --project projects/brainrot --render, zip to /downloads, and deliver to main with the specs,
   the gate lines verbatim and the disclosure that the film grew from 69.08 to 72.01 s because of the re-take.

## Watch
- coverage: line 1 is the sparsest beat (thumb + track + a big ٠٪). If ink_gate fails there, bring main the frame and
  the number rather than adding an exemption - the sheet's side strips of feed are what carry the band.

## State at the end of the 21 Dec 11:30 run
- 4321 frames rendered into build/frames (72.01 s at 60 fps), coverage on line 1 measured 0.191 median / 0.164 min
  against the 0.150 floor, script_match PASS.
- mk_plan.py written and run: 32 captions, 72 motions, 74 cues, build/motions.json.
- mix.py adapted and run: build/audio.m4a, 72.01 s, 44.1 kHz mono AAC (no build/mix_report.json was written - the script
  printed its two passes and then ended; check whether the report tail ran).
- THE ENCODE IS THE ONE THING LEFT: `ffmpeg -framerate 60 -i build/frames/f%05d.png -i build/audio.m4a -c:v libx264
  -preset medium -crf 18 -pix_fmt yuv420p -c:a copy -shortest out/wa_tg_brainrot_60fps.mp4` needs about three minutes
  and this sandbox kills a detached job when the bash call returns, so it has to be run in a call that can hold it
  (or with -preset fast, which finishes inside the window; disclose the preset if it differs from film 2's medium).
- Then: gates/preflight.py --project $PWD/projects/brainrot (all green, no override), tools/review_frames.py
  --project projects/brainrot --render, zip to /downloads, deliver with specs + verbatim gate lines + the note that
  the film is 72.01 s because the line-8 re-take added 2.17 s.

## Preflight on the encoded film (12:27) — five reds, all real
1. visual-density FAIL: at threshold 1.70 the film moves 0.47 frames/s against the reference's 0.86, static 95.3%,
   longest silence 4.80 s. The shots are too long for what moves inside them: line 3 (7-10), line 5 (13-15) and line 7
   (19-22) hold one object while the voice talks. This is the motion pass, and it is the one that decides the film.
2. coverage FAIL on 9 samples between 13.0 and 22.0 s at 0.140-0.149 against the 0.150 floor: the same stretch, the
   same cause. More picture in the band and more motion are the same fix.
3. cue-offset FAIL, 74 problems "no rendered stem": build/stems/cue_NN.wav was never written, so sync_gate has nothing
   to measure either. mix.py ended without its report - it needs a clean run and a check that the stems exist.
4. variety FAIL, 9 problems: a tick sample takes 4 cues where the ceiling is 3. Re-plan with a different palette seed
   or spread the families.
5. manifest FAIL: the gate does not find the font paths my SOURCES.md table names. Read gates/manifest_gate.py to see
   what shape it expects (film 2's manifest.json may be the real input, not SOURCES.md).
Encode is verified: 4320 frames / 72.000 s, no irregular pts, frames either side of all three concat joins match their
source at 44.4-45.5 dB, audio has no silent window at any join.

## Text-overlap gate: where it stands (12:53)
The gate exists (gates/text_overlap_gate.py, committed ec8c7af) and it found the owner's three plus eight more.
Green now: line 7's rows (one state per cut), line 3's chain cards, line 5's grid counter, line 2's readout.
Red now: «Psychological Bulletin ٢٠٢٥» (CITE at stage y -55, i.e. above the grid) still touches the grid's top row
at 32.36 s in 728 px2 chunks. The citation needs its own band that the grid's drift cannot reach: either raise it to
y -110 (abs 590, below the headline which ends at 571) or drop the grid's drift to 0 and keep the cells inside 0..408.
Then: full gate green -> re-render the three stretches -> clip + gate output to main -> full render.
