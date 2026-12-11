# Motion spec, measured

> **Archived 2026-12-10.** Superseded by `docs/STYLE_LOCK.md`, which carries the numbers this project builds to. This page is the 2026-12-09 measurement of eight reference films that produced them: evidence, not spec. Not part of the reading path.

Source of the numbers: `tools/motion_curve.py` (share of pixels that changed since the previous frame, decoded at
144px wide, threshold 12/255). A "move" is a run of frames above 0.05% change; a "beat" ends after 0.6 s of nothing
moving. Measured 2026-12-09.

## The two references

| | youssef_aymanc (video-9a1c4e18.mp4) | second reel (video-5f6c5382.mp4) |
|---|---|---|
| length / fps | 85.97 s / 30 | 53.9 s / 30 |
| static frames | 33.5% | 22.4% |
| moves | 153 (17.8 per 10 s) | 70 (13.0 per 10 s) |
| median move | 167 ms | 133 ms |
| median peak change | 0.33% of frame | 6.92% of frame |
| longest still | 1.43 s | 1.97 s |
| moving share inside a beat | 77% / 82% / 54% / 70% | — |

The second reel named in the brief (`video-a83347af.mp4`) is not in the workspace; `video-5f6c5382.mp4` was measured
in its place.

## The pilot, before and after

| | pilot, first cut | pilot, after this pass | youssef_aymanc |
|---|---|---|---|
| static frames | 86.6% | 62.9% | 33.5% |
| moves per 10 s | 13.4 | 21.5 | 17.8 |
| median move | 108 ms | 184 ms | 167 ms |
| median peak change | 1.29% | 1.52% | 0.33% |
| longest still | 2.17 s | 1.02 s | 1.43 s |
| moving share in a beat | 32-35% | 41-52% | 54-82% |

## The spec a beat has to meet

1. Eight to nine moves in a 3.73 s beat (about 18 per 10 s).
2. Each move 150-200 ms, one element at a time.
3. At least one structural move per beat: a change of 3% of the frame or more, meaning a card travelling 80 px or a
   scale of 1.03 on the 680 px block. Opacity alone does not count.
4. Nothing still for longer than 0.6 s.
5. Every element back in its rest box before the beat ends, so the band gate reads the real layout.
6. Target: moving share inside a beat at or above 65%, and static frames at or below 45%.
