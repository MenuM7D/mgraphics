# reel_ref_clone — state after run 1 (2026-12-10 00:18)

Goal: a 2-beat, 6.5 s clip that copies the reference reel's look exactly (youssef_aymanc, 576x1024 x1.875),
with mesh3arf content and the real Achird VO. Deliverable #1 = clip + stills + measured numbers. Done and sent.

## Pipeline (works, fast to re-run)

    python3 render.py --html film.html --dur 6.5 --fps 60 --out frames --env env.json --keep --start N
    # 390 frames at 60fps; ~0.6 s/frame, so render in chunks of ~180 with --keep
    ffmpeg -framerate 60 -i frames/f%05d.png -i out/vo_clip.wav ... out/clip_6s5.mp4

`film.html` is one composition: two beat layers + persistent header/caption. Time is a pure function
(`setTime(t)`), no GSAP, no random, so every frame is reproducible. `render.py` drives Chrome over CDP
(clip 1080x1920, device metrics set AFTER navigate — that was the 804x1429 bug).

## Measured reference numbers (px at 1080x1920)

- bg #FEFAF4 (TL) → #FDE7D8 (TR) → #F8DEC9 (bottom), mid #FBF0E6, blobs #FBD9BE
- header: dots d24 pitch45 at y169, left x150; handle cap 32px (user now wants the handle centred at 540)
- headline: cap 84, line pitch 109, right edge 871, ink #171211, accent #7C28E4
- card: 728 wide (x176..904), radius 38, soft shadow; ref card sits y701..1084
- caption: top 1372 (71.5%), h 97, radius 48, right pad 41, ink 51 → font 45 Noto Kufi Bold; ref max pill 637
- ref motion: 33.5% static frames, 17.8 moves/10s, median move 167 ms, longest still 1.43 s

## Ours (clip_6s5.mp4, v2)

51.4% static, 35.5 moves/10s, longest still 0.93 s, 1080x1920 60fps 390 frames.

## v3 (sent 2026-12-10 00:24)

- Cards now sit 660..1344 (34.4%-70.0%), width 724; beat 1 bubble 648x300, beat 2 chrome 92 + two panels.
- Caption: one bar per sentence, MAXPILL 637 -> font auto-fits to ~32px; colours are computed per word
  (grey #C9BEB4 unspoken, ink spoken, purple mix for the current word over 150ms). The overlay-span hack is gone.
- Raw/clean panels in beat 2; raw copy "اه يعني ابعتلي التقرير / بكرة الصبح يعني".
- Measured: card 34.6-69.8% (beat 1) and 34.4-70.0% (beat 2); pill 1374-1467 (71.6-76.4%), max width 659;
  headline ink 437-633 (22.8-33.0%); motion 54.8% static, 17.0 moves/10s, longest still 1.05 s.
- Open question to the user: the 22% card top is where the reference's headline sits; the reference card is
  36.5-56.4%. Card top at 22% needs the headline moved or removed.

## v4 (sent 2026-12-10 00:37) - card matched to the reference band

- Card: y700..1083 (36.5%-56.4% of 1920), width 728 (x176..904). Reference measured off /downloads/ref/full/f0060.png:
  card x94..482 of 576 (388px = 67.4%) and y373..578 of 1024 (36.4%-56.4%) -> 728x383 at 1080x1920. Exact match.
- Beat 1: bubble 652x307 inside the 383 card (38px margins); second state = transcript panel 656 wide, 330 tall.
- Beat 2: chrome 72px; body = two rows (خام 118px, نظيف 80px) + chip 56px, all inside the card,
  chip 13px under the clean row and 18px above the card bottom.
- Font trap: Cairo Black draws U+0647 (ه) as a loop that reads as م. Verified by rendering اه/آه/هـ/م side by side;
  Noto Kufi Bold and Noto Naskh draw it correctly. Raw line therefore uses يعني (filler) instead of آه.
- Beat-transition ghost fixed: at 3.24s the old headline stayed visible behind the new one for ~5 frames.
  Now all beat-1 elements exit in 50ms (3.24-3.29) and beat 2 starts at 3.29.
- Pill widths: 660 (beat 1) / 644 (beat 2) vs reference 637. MAXPILL caps at 637 but the pill adds PAD*2 on top
  of the scaled text (scale applies to the text width only), so it overruns by ~23px. Not changed because main
  approved the current width; fix would be scale = (637-2*PAD)/maxLineWidth.
- Motion on the encode: 54.0% static, 10 moves (15.4/10s vs ref 17.8), longest still 0.92s (ref 1.43).

## Open items for the next pass

1. Caption: a word that has been spoken must go back to ink (#171211). In the encoded v2 still at 2.60 s the
   word "نص" still reads purple while the DOM at t=2.6 reports color rgb(23,18,17) and overlay opacity 0 —
   check `frames/f00156.png` (raw frame) vs the encode to see whether it is a render or an encode artifact.
2. Caption width: with the whole sentence in one bar the pill is 880 px vs the reference's 637. Either shrink
   the caption font (auto-fit is in place, MAXPILL=880) or allow a two-line pill.
3. Beat 2 card now shows raw vs clean panels; check the raw panel does not clip (font 38/54, panel h196).
4. Not done yet: karaoke word timing is from whisper on sentence-cropped audio + energy-minimum snapping;
   re-check word starts against the parent's segment list (225-3004, 3464-5614 ms).
5. Gates: only my own measurements run (cmp.py in /downloads/work). The repo's gates/ were not wired to this
   project; grid/centering/empty-region still to run before calling it a final.

## Assets

- VO: /downloads/vo_pilot_achird_natural-dfedf8f0.mp3 (14.88 s) → out/vo_clip.wav (0-6.5 s)
- Fonts: assets/fonts (Cairo Black, Noto Kufi Bold, DejaVu Sans Mono Bold)
- Reference frames: /downloads/ref/full/*.png (first 8 s at 30 fps), /downloads/ref/f0001..0172.png (2 fps)

## Render plan for the full film (2026-12-10 01:35)

`film8.html` is the full film: 8 beats, 37.44 s, cut on the VO pause midpoints
(0 / 4.370 / 10.160 / 15.920 / 19.750 / 26.370 / 31.940 / 35.640 / 37.440).

- 60 fps, so 2246 frames. Measured 0.585 s/frame (smoke: 60 frames in 35.1 s),
  which is about 22 minutes of capture.
- A single bash call caps at 120 s, so render in chunks of 165 frames with
  `--keep --start N` (165 x 0.585 = 96 s per call, 14 calls):

      python3 render.py --html film8.html --dur 37.44 --fps 60 --out frames \
        --env /downloads/work/vo7/vo7_env.json --keep --start N

- Mux with the VO (37.440 s, so it lines up with the film's own timeline):

      ffmpeg -framerate 60 -i frames/f%05d.png \
        -i /downloads/speech-20261209-230830-6f7ff365.wav \
        -c:v libx264 -pix_fmt yuv420p -crf 16 -c:a aac -b:a 192k -shortest out/film8.mp4

Smoke test 2026-12-10 01:35: 60 frames from 0 render correctly, frame 30 shows
the beat 1 card and the caption already colouring «الفويس».

## film.html is pre-rule

`film.html` predates the identity strip and the accent rule. It stays in the tree as a reference and it is not the deliverable: `gates/motion.json` declares `film12.html` as this project's film, and every gate reads the declared film. It is recorded as a pre-rule artifact in `projects/status.json` too, so nobody measures it again.
