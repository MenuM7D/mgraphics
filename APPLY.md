# Patch: word-sync timing, asset law, and four build gates

Drop-in files for `MenuM7D/mgraphics`. Nothing here overwrites a repo file except
`docs/archive/MOTION_RULES.md`, which is the archived file plus sections M13 and M14.

## Files

| path | what it is |
| --- | --- |
| `docs/archive/MOTION_RULES.md` | the repo's file + **M13** (the screen follows the voice) + **M14** (the measured moves) |
| `assets/registry.json` | every asset with library, source URL, native size, and the size it is drawn at |
| `assets/tiktok-mark.png` | TikTok mark from Simple Icons (CC0), 512x512 |
| `content/strings.json` | the reviewed on-screen strings (the typo lock) |
| `content/codedraw.json` | every drawing helper with a decision: chrome or asset |
| `content/scenes_v2.json` | the scene plan for the Achird film |
| `content/bookend.json` | the intro/outro switch, off by default (repo law: no fixed brand bookend) |
| `engine/transcribe.py` | Whisper word timings for any voice file |
| `engine/timing_vo.py` | transcript -> `ref/timing.json`: scene and beat anchors, no hardcoded times |
| `gates/*.py` | assets-real, no-coded-icons, strings-approved, centered, timing-word-sync |
| `.github/workflows/preflight.yml` | runs `gates/preflight.py` on push and PR; red means not ready |

## Wire the gates into the existing pipeline

`make_video.py` already has the hook: `gates()` builds a `checks` list (around line 139)
and refuses `--skip-gates` on a final. Add one entry per gate:

    checks += [
        ('assets-real', ['gates/assets_gate.py'], 'assets_gate.py', 'pre_render'),
        ('no-coded-icons', ['gates/codedraw_gate.py'], 'codedraw_gate.py', 'pre_render'),
        ('strings-approved', ['gates/strings_gate.py'], 'strings_gate.py', 'pre_render'),
        ('centered', ['gates/centering_gate.py'], 'centering_gate.py', 'pre_render'),
        ('timing-word-sync', ['gates/timing_gate.py'], 'timing_gate.py', 'pre_render'),
    ]

`gates/centering.json` holds the per-element targets measured on the reference; each
entry names the frame time, the region, the colour and the target centre in px.

## Timing

`engine/timing_vo.py` writes the same shape the repo already uses for word-synced
captions, so it can be fed from `build/timeline.json` instead of `ref/vo_achird.json`:

    python3 engine/timing_vo.py build/words.json ref/timing.json

Anchors are segment indices checked against the first word of each script line, so a
re-recorded voice re-times the whole film without touching the engine.

## One caveat before you wire it

`gates/timing_gate.py` reads `engine/full.py`'s `SCENES` list, because it was written
against the standalone copy of the reference film. In this repo the scene times live in
`build/timeline.json`, so the gate needs its scene source swapped for that file before it
can run there. Everything else is path-relative and drops in as is.

`gates/centering_gate.py` reads `work/full_v8/f%04d.png`. In the repo, point `FRAMES` at the
build's snapshot directory. Both are one-line changes, marked in the files.
