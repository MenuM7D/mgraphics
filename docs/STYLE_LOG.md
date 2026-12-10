# Style log

Read this BEFORE designing a video. A new video must differ from the last three rows on every axis: atmosphere,
palette, typography, layout, motion language, music mood/BPM/key, SFX flavour, staging vocabulary. Add your row
when the video ships (`python3 tools/style_check.py` prints the row and the gates that read it).

The rules that bind:

- **V1 STRUCTURE-VARIETY.** The average of 24 sampled frames of the finished video, colour-free, must not correlate
  with the last three videos' (structure >= 0.75 FAIL; same vertical composition >= 0.60 with the same tone class FAIL).
- **E6 STAGING.** The staging pattern cannot repeat video after video: the last three rows' staging vocabulary is
  the comparison.
- **Style block.** Every config names its physical environment, layout archetype and camera language; `style_check`
  fails without them.
- **Music** must fit this video's mood (review); it is a warning when the style and BPM repeat the previous row.

## Carried rows

The three videos published immediately before this repo existed. Values are transcribed from the previous repo's
log; the host-position phrases are dropped because this format has no host, and every measurable fact
(atmosphere, palette, type, music, colours, layout geometry) is kept. `budget_four_sentences` has no master
anywhere reachable, so it carries the documented `no-source:` note the structure check exempts.

| video | date | atmosphere | palette | typography | layout | motion language | music (style/BPM/key) | SFX flavor | theme bg/accent | concept/motif | environment | layout archetype | staging vocabulary | notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claude_skills | 2026-12-04 | bespoke_teal_kitchen (code-generated: teal tiled kitchen wall, wooden counter, recipe cards on a line, pot/lemon/mug props, pendant lamp) | deep teal wall, cream paper cards, coral pot, amber and mint accents | Noto Kufi 900 captions y<=260, DejaVu for Latin tech words | caption band top, recipe cards centre-left, CTA card and pill mid | pop-ins, one card ticked per skill, pot steam, CTA card and pill | drive / 118 / A major (root 45) | pops, dings, sparkle, whoosh | #1d474a/#8fe0d4 | teal kitchen counter with recipe cards: the five skills pinned like recipes, ticked as each one lands, and the CTA card says where the file comes from | teal kitchen counter | cards-on-a-line over the counter | 8 stagings over 10 scenes (top centre / mid centre+right 2 el, top full 2 el, nothing on screen, top centre / mid full 4+ el); entrances pop, nothing; close-up scene 4: an element covers 30% of the content band (printed by `python3 tools/scene_variety.py --vocab projects/claude_skills_yt`) |  |
| youtube_agent_skill | 2026-12-05 | bespoke_late_night_booth (code-generated: dark acoustic foam wall, city window with cyan glow, ON AIR lamp, mixing console with eleven channel strips) | ink #0d1219, cream #f2ece0, amber #f2b544, cyan #5ad1e6, red #e2564f | Noto Kufi 900 captions at y 270, DejaVu Sans for Latin tool names, Cairo Black move titles | captions top, one real page board mid, channel-strip desk across the lower third | cards pop on the spoken name, one channel strip lights per skill, all eleven on air in the last scene | calm / 104 / root 52 | pops, dings, sparkle, whoosh, fader clicks | #0d1219/#f2b544 | late-night broadcast booth: each skill is a channel strip that goes on air when it comes up, the real pages run on the studio monitor, all eleven channels live at the end | late-night broadcast booth | one monitor mid-frame over a channel-strip desk | from this row's own layout text: one monitor mid-frame over a channel-strip desk, cards pop on the spoken name; close-up not recorded. Not re-derived: the project config is not in this repo |  |
| budget_four_sentences | 2026-12-05 | bespoke_family_money_table (code-generated: cream plaster corner in daylight, wooden window with a street and a palm outside, tiled floor, wooden money table, wall calendar) | cream #F2E7D3, terracotta #B4552F, olive, warm wood | Noto Kufi 900 captions as die-cut stickers at y 900, Cairo Black for the card lines | paper cards pinned top-left, calendar and window on the wall, four family photos, envelopes and wallet on the table | slow push/pull per sentence, drift, footing shifts between sentences, one object arriving per sentence, box lifted aside, notebook written | drive / 100 / minor (root 45), 14 dB under voice | pops, dings, whoosh, soft impacts | #F2E7D3/#B4552F | the family money table: the four sentences are four things laid out in one living-room corner - the wallet, the four family photos, one month on the wall calendar, the emergency box | an Egyptian living-room corner in daylight | console-table scene: cards top-left, objects on the table right | from this row's own layout text: cards top-left, objects on the table right, slow push/pull per sentence; close-up not recorded. Not re-derived: the project config is not in this repo | no-source: the master file for this row no longer exists anywhere reachable - the project config was never committed to this repo, out/ is git-ignored, reels-lab is not available in this workspace and Google Drive is not |

## Cut versus motion

Measured on the exported file by `tools/cut_motion_check.py`. Published, not enforced.
- `chain-demo`: cut / in-beat motion **Nonex**, **0.0%** of all movement at the cuts (0 cuts, 82 frames)
- `interaction-demo`: cut / in-beat motion **0.2x**, **0.1%** of all movement at the cuts (1 cuts, 167 frames)
- `starter`: cut / in-beat motion **4.8x**, **1.4%** of all movement at the cuts (1 cuts, 342 frames)
- `_starter`: cut / in-beat motion **4.5x**, **1.4%** of all movement at the cuts (1 cuts, 324 frames)
