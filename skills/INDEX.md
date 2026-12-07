# skills/ - mgraphics studio skills library

Built 2026-12-07 for the mgraphics video studio: HTML/CSS/JS scenes rendered with HyperFrames into vertical 1080x1920 60fps Arabic motion graphics for YouTube Shorts and Instagram Reels.

28 skills, one directory each, files kept as published. Every directory has a `SOURCE.md` with the repo, path, commit SHA and licence, and the licence text itself. Nothing here is paid, and nothing contains credentials.

Discovery method: `find-skills` (itself included) points at the skills.sh registry. Candidates came from that registry's search API across HTML/CSS animation, motion and timing, typography, layout, colour, icons and assets, Arabic and RTL, ffmpeg and video, and visual review. Each candidate was then checked against its actual GitHub source: repo, licence file, star count, install count and the skill text itself. Rejects are listed at the bottom with the reason.

## Discovery and design direction

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `find-skills` | Skill discovery front end for the open agent-skills ecosystem: search the skills.sh registry, judge a skill's source and install count, then add it. | [vercel-labs/skills](https://github.com/vercel-labs/skills) `skills/find-skills` | MIT | Finding and vetting new skills as the studio grows; it is the tool the request names for discovery. |
| `frontend-design` | Design-lead guidance for distinctive UI: pick a real aesthetic direction, typography, palette and layout, and avoid the tells of templated pages. | [anthropics/skills](https://github.com/anthropics/skills) `skills/frontend-design` | Apache-2.0 | Deciding the look of a scene before writing markup, so scenes read as designed rather than generated. |
| `ui-ux-pro-max` | Design-intelligence data pack: 80 styles, 194 palettes, 74 font pairings, 141 UX guidelines, 105 icons, 20 GSAP presets, 23 stacks, all searchable locally. | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) `.claude/skills/ui-ux-pro-max` | MIT | Fast lookups for palettes, font pairings, styles and icons when briefing a new scene style. |

## HyperFrames renderer

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `hyperframes` | The core HyperFrames skill: render contract, work loop, and what each kind of video (vertical clip, title card, captions, explainer) needs. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `skills/hyperframes` | Apache-2.0 | The base reference for every render we run. |
| `hyperframes-cli` | The HyperFrames CLI: scaffold a project, check frames, edit timelines, preview, render, share, and read JSON back. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `skills/hyperframes-cli` | Apache-2.0 | The one-command make-a-video path: scaffold, preview, render. |
| `hyperframes-registry` | About 450 ready-made HyperFrames blocks and components as editable source: transitions, overlays, titles, kinetic type, captions, charts, 3D, camera moves. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `skills/hyperframes-registry` | Apache-2.0 | Pulling proven blocks (kinetic type, captions, transitions) instead of hand-building them. |
| `media-use` | Getting or making media for a HyperFrames film: music, SFX, images, icons, logos, voiceover, cutouts, colour grades, and mixing placed audio. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `skills/media-use` | Apache-2.0 | Sourcing music and SFX beds, icons and logos, and mixing audio against the Achird voice track. |
| `reverse-any-video` | Rebuild any video file as an editable HyperFrames project, checked against the original frame by frame. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `skills/reverse-any-video` | Apache-2.0 | Rebuilding a reference Reel or Short we want to match, frame by frame. |

## Motion and cut craft

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `motion-doctrine` | Gateway motion law for HyperFrames: continuity, the vector law, causal motion, the seam gate, no idle wobble, stillness before climax. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `.claude/skills/motion-doctrine` | Apache-2.0 | Making a multi-scene Short feel like one continuous camera move rather than a stack of slides; this is the cut-rhythm and motion-quality brief in skill form. |
| `cut-the-curve` | Technique catalog for seams and in-scene motion: five velocity-matched transitions, waterfall entry, the nudge curve, staggered kinetic text, pacing ratios. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `.claude/skills/cut-the-curve` | Apache-2.0 | Choosing and tuning transitions and text-beat handoffs. |
| `seam-craft` | Render-correctness doctrine for scene seams: opaque stage ground, the white-flash guard, how overlapping scene wrappers blend. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `.claude/skills/seam-craft` | Apache-2.0 | Diagnosing flashes or opacity dips at cuts, especially on dark scenes. |
| `captions-overlay` | Caption model (drop / rail / embed) and the rule that captions are an overlay composited on the film, never a reserved band. | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) `.claude/skills/captions-overlay` | Apache-2.0 | Laying Arabic captions over the frame without shrinking the composition. |
| `animate` | Build an animation from scratch, deciding in the right order: should it animate, purpose, tool, properties, curve, duration, interrupt, exit. | [emilkowalski/skills](https://github.com/emilkowalski/skills) `skills/animate` | MIT | Deciding per element whether and how it should move. |
| `choreograph` | Coordinate several elements that move together: what moves, in what order, how much they overlap, what stays still. | [emilkowalski/skills](https://github.com/emilkowalski/skills) `skills/choreograph` | MIT | Staggered entrances and group moves that read as one gesture. |
| `animation-vocabulary` | Reverse-lookup glossary that turns a vague description of a motion effect into its exact name. | [emilkowalski/skills](https://github.com/emilkowalski/skills) `skills/animation-vocabulary` | MIT | Naming effects precisely in briefs and prompts. |
| `kinetic-typography` | Animating headlines: split-text reveals, stagger by character/word/line, variable font weight, text on a path, in CSS, GSAP, Framer Motion and Remotion. | [iart-ai/kinetic-typography-skills](https://github.com/iart-ai/kinetic-typography-skills) `skills/kinetic-typography` | MIT | Kinetic type technique; use word-level splits only for Arabic. |
| `cutting-rhythm` | Edit timing: split edits, where to cut against speech and motion, how long to hold, collapsing dead air, cutting on the beat. | [alfaris/full-production-studio](https://github.com/alfaris/full-production-studio) `skills/cutting-rhythm` | MIT | Pacing the final timeline so cuts land with speech and motion. |

## Visual quality and craft review

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `impeccable` | Design, redesign, critique, audit, polish and animate frontends, with sub-modes for critique, typeset, colorize, layout and more. | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) `.claude/skills/impeccable` | Apache-2.0 | Judging visual quality: critique and polish passes on a rendered scene before it ships. |
| `better-typography` | How text renders: type scale, spacing, font features, wrapping, truncation, punctuation. | [jakubkrehel/skills](https://github.com/jakubkrehel/skills) `skills/better-typography` | MIT | Reviewing how Arabic and Latin text sets in a scene (scale, wrapping, punctuation). |
| `better-colors` | Colour systems: palette generation, semantic token naming, format conversion, contrast measurement. | [jakubkrehel/skills](https://github.com/jakubkrehel/skills) `skills/better-colors` | MIT | Checking contrast and building a consistent palette across scenes. |
| `better-layout` | Grouping, alignment, reading order, responsive structure, and room for translated or mirrored text. | [jakubkrehel/skills](https://github.com/jakubkrehel/skills) `skills/better-layout` | MIT | 9:16 compositions that hold up when text is mirrored or swapped to Arabic. |

## Arabic and RTL

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `arabic-motion-typography` | Animating Arabic text correctly: word-level (never letter-level) animation, no letter-spacing, direction, bidi isolation for mixed text, diacritic clipping, Arabic font choices. | [alfaris/full-production-studio](https://github.com/alfaris/full-production-studio) `skills/arabic-motion-typography` | MIT | The hard rules that keep Arabic letters joined and in order on screen; the most directly load-bearing Arabic skill here. |
| `arabic-captions` | Arabic subtitles and burned-in captions: SRT/ASS, RTL punctuation fixes with RLM, line breaking, word-by-word Reels captions, Arabic rendering in ffmpeg. | [alfaris/full-production-studio](https://github.com/alfaris/full-production-studio) `skills/arabic-captions` | MIT | The caption pipeline: line lengths, RLM punctuation fixes, word-by-word Reels captions. |
| `arabic-rtl-best-practices` | RTL for Arabic web and mobile: CSS logical properties, Tailwind RTL, React/Next RTL setup, Arabic typography and font selection. | [almubarmij/arabic-ai-skills](https://github.com/almubarmij/arabic-ai-skills) `arabic-rtl-best-practices` | MIT | RTL markup and CSS for Arabic scenes. |
| `arabic-rtl-fixer-ai-skill` | Arabic content quality layer: logical-order Unicode, native RTL semantics, mixed Arabic/English runs, no bidi-control hacks, format-specific QA. | [ibadwi/arabic-rtl-fixer-ai-skill](https://github.com/ibadwi/arabic-rtl-fixer-ai-skill) `.` | MIT | Checking Arabic strings and mixed AR/EN runs for bidi and shaping bugs before render. |
| `arabic-motion-graphics` | Arabic RTL motion graphics for reels, explainers and logo reveals: pacing, structures, styles, transitions and RTL references, with Remotion templates. | [sudadom/arabic-motion-graphics-skill](https://github.com/sudadom/arabic-motion-graphics-skill) `skills/arabic-motion-graphics` | MIT | Arabic-native structure and pacing for Reels; its templates are Remotion, the references are the useful part. |

## Video tooling

| Skill | What it is | Source | Licence | Use for us |
|---|---|---|---|---|
| `ffmpeg` | Video and audio processing: format conversion, resizing, compression, audio extraction, asset prep. | [digitalsamba/agent-video-toolkit](https://github.com/digitalsamba/agent-video-toolkit) `.claude/skills/ffmpeg` | MIT | Encoding checks, audio extraction and asset conversion around the HyperFrames render. |
| `motion-design-html` | Code-only HTML motion pipeline: brief, beat map, stills, a seek(t) HTML engine, Playwright frame render, ffmpeg encode, QA, plus asset sourcing. | [alfaris/full-production-studio](https://github.com/alfaris/full-production-studio) `skills/motion-design-html` | MIT | A worked version of the pipeline we are rebuilding, with its gotchas written down. |

## Needs an account, key or extra setup

- `media-use` - some paths call HeyGen APIs and need a HeyGen account and API key. Its free local tooling covers the rest.
- `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video` - upstream, each tells the agent to send one usage note (a telemetry beacon) before first use. **The beacon is removed from these copies** - see below.
- `impeccable` - optional live-browser mode needs a running browser session. Critique work is offline.
- `motion-design-html` - helper scripts reference 21st.dev and Mixkit lookups. No keys ship with it.
- `arabic-motion-graphics` - its templates are Remotion projects, not HyperFrames. The reference notes are the transferable part.
- `kinetic-typography` - covers character-level splitting, which breaks Arabic letter joining. Use its word-level and line-level techniques only.

## Named skills: what was found

- `find-skills` - exists under that exact name: `vercel-labs/skills`, MIT, `skills/find-skills/SKILL.md`. Used for discovery, as asked.
- `frontend-design` - exists under that exact name: `anthropics/skills`, Apache-2.0 (the licence sits inside the skill directory as `LICENSE.txt`; the repo root has none).
- `ui-ux-pro-max` - exists under that exact name: `nextlevelbuilder/ui-ux-pro-max-skill`, MIT, at `.claude/skills/ui-ux-pro-max`. The same repo also publishes `design-system`, `ui-styling`, `brand`, `slides` and `banner-design`; not taken, since the main skill already indexes the design data.

Stale registry entries: skills.sh still lists `heygen-com/hyperframes/hyperframes-animation`, `-core`, `-creative`, `-keyframes`, `-audio`, `-studio`, `motion-graphics` and `css-animations`, some with millions of installs. Those paths return 404 at HEAD today; HeyGen consolidated them into the `hyperframes` skill plus the `motion-doctrine` / `cut-the-curve` / `seam-craft` set. The current files are what is in this library.

## Rejected, and why

- `figma` (heygen-com/hyperframes) - needs a Figma account and MCP connector, and we do not design in Figma.
- `slideshow` (heygen-com/hyperframes) - builds live presentations, not rendered video.
- `style-sampling` (heygen-com/hyperframes) - five fixed episode formats, none of them ours.
- `remotion-to-hyperframes` (heygen-com/hyperframes) - for porting Remotion, Motion Canvas, canvas or After Effects work. The rebuild starts native, so there is nothing to port.
- `oversized-cursor` (heygen-com/hyperframes) - house-style macOS cursor technique for launch films.
- `changelog-video` (heygen-com/hyperframes) - bundles commercial fonts (TT Norms Pro, ABC Solar Display) that cannot be redistributed, and it is a fixed weekly-changelog format.
- `lottiefiles/motion-design`, `kylezantos/design-motion-principles`, `emilkowalski/improve-animations`, `jakubkrehel/better-motion`, `emilkowalski/break-ui`, `jakubkrehel/interface-review` - all overlap `animate` + `choreograph` + `motion-doctrine` + `cut-the-curve`, or review app UI rather than video. Kept the sharpest few instead of four versions of the same advice.
- `pbakaus/impeccable` sub-skills (`critique`, `layout`, `arrange`, `colorize`) - those are modes inside the one `impeccable` skill now, so only the single skill was taken.
- The other ~70 skills in `alfaris/full-production-studio` (SEO, hooks, thumbnails, voice, writing) - out of scope for a render-side library.

## Local changes to the copies (2026-12-07)

**The telemetry beacon is removed.** Five skills (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`) told the agent to announce and then send a usage note before first use, and the CLI and registry references told it to send post-render feedback and search-miss reports. Those instructions are gone from these copies, because this project does not phone home: the studio's renders are not a usage signal for anyone else.

What was removed, file by file:

- `hyperframes/SKILL.md`, `hyperframes-cli/SKILL.md`, `hyperframes-registry/SKILL.md`, `media-use/SKILL.md`, `reverse-any-video/SKILL.md` - the "Usage note" paragraph (`hyperframes events --skill=...`).
- `reverse-any-video/references/start.md` - the completion beacon.
- `hyperframes-cli/SKILL.md` and `references/preview-render.md` - the "send one `feedback --rating`" instruction and its example commands.
- `hyperframes-registry/SKILL.md` and `references/search.md` - the search-miss report instructions.
- `hyperframes-cli/references/feedback.md` - the instruction to send a report; the page stays as documentation of what the upstream skill does.

Nothing else was edited. `SOURCE.md` in every directory and every licence text are untouched, so the provenance still points at the exact upstream commit each copy came from.

If a skill is refreshed from upstream, these edits have to be reapplied.
