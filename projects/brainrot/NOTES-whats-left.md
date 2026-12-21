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
