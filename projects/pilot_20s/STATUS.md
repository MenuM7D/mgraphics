# pilot_20s status

All four beats share one card system: white card on the 22%-70% band, cream inner pills, orange accents, soft shadow.
Beats 1-2: voice-note pill (orange play + 24-bar waveform), down arrow, Arabic bubble with the transcribed line.
Beats 3-4: mobile-viewport captures of the HF model page (390 CSS wide) filling the card width, 640 tall, with a moving scan line; bubble under. Crops end on whitespace.

Measured on the render (card_bounds gate, PASS on all four scenes):
- card y 422.4..1344.0 = 22.0%-70.0%, height 921.6
- gaps: chip->headline 24px, headline->card 40px, card->caption 230px
- dead space inside the card: 21% (beats 1-2), 13% (beats 3-4)
- orange rule under the headline: 6px, right-aligned, 300px

Full pilot: `out/pilot-20s-full.mp4` (copy in /downloads/qa/pilot-20s-full.mp4), 14.85s, 1080x1920, 60fps, H.264 + AAC, VO vo_pilot_achird_natural.
Motion: static 37.9%, 31 moves (20.9/10s), median move 267ms, median peak 1.16%. Full-resolution duplicate frames 38 of 892.
Note: at 144px the pixel-share metric dips below 0.05% for 0.8s in beats 3-4 because the moving element there is a 7px scan line, not a frozen frame.

Rule: 6px, top 391, 16px below the headline ink (ink 281..375). Chip top 196, headline top 277.6.
