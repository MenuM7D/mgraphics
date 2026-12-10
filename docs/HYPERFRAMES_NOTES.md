# HyperFrames notes: what the renderer actually does

Measured behaviour, not documentation. Everything below was read off rendered pixels or off our own build, and
anything that was not measured is marked **unverified**.

## Stylesheet resolution inside a mounted sub-composition

Seven variants, each rendered to mp4 at 1080x1920 and read back from the pixels (measured 2026-12-07):

| variant | what was linked | result |
| --- | --- | --- |
| 1 | `<link>` inside the `<template>`, relative path to a file in the sub-composition's own folder | applied (background red) |
| 2 | relative path to a folder above it, `../shared/global.css` | applied (green) |
| 3 | absolute site-root path, `/compositions/abs.css` | applied (blue) |
| 4 | a stylesheet containing only a `#root` rule | applied (yellow) |
| 5 | a child-class-only stylesheet | applied (cyan) |
| 6 | a path written relative to the project root from a sub-composition inside that folder | applied (red) |
| 7 | `<link>` placed outside the `<template>` | nothing applied (black) |

Two things follow.

- **Only variant 7 fails.** A linked stylesheet resolves from the sub-composition's own folder, from a folder above
  it, from the site root, and from the project root. The lint warning that claims a linked `#root` rule matches
  nothing is wrong: variant 4 painted.
- **The link has to sit inside the `<template>`.** Outside it, mounting keeps only the template's content and
  nothing applies. This is the one hard failure, and lint does catch it as
  `subcomposition_style_outside_template`.

## All mounted stylesheets share one scope

The trap that matters for a multi-beat film. Six sub-compositions in one project, each with its own `#root` colour:
all six took the fourth one's colour, and all six took the sixth one's box colour. For an identical selector, the
last mounted stylesheet wins.

So a bare `.title` or `:root` in one scene repaints every other scene in the film. There is no per-composition
scoping to fall back on.

## The two rules

1. **Keep the link inside the `<template>`.** If a composition is written in the `<template>` shape, a `<link>` in
   the document head, outside the template, is silently inert. Lint flags it; do not rely on noticing it in a frame.
2. **Namespace every selector per composition.** Because all mounted stylesheets share one scope, a selector that is
   not namespaced to its own beat is a selector that can repaint another beat. Shared, identical rules (the channel
   file) are safe precisely because they are identical; anything a beat adds is not.

## What our build does with this

Our composition files are plain documents, not the `<template>` shape: `<!doctype html>`, a `<head>` with a `<style>`
block, a `<body>` holding `<div id="root" data-composition-id="scene-NN">`. `engine/hfbuild.py` injects the two
channel `<link>`s into that `<head>`. Three experiments on that shape, each rendered and read from the pixels
(2026-12-07, project `collide`, two beats, 1080x1920):

1. **A `<link>` on a composition does nothing.** A stylesheet containing only `.probe { background: #FF0000 }` was
   linked from scene-01's head, linked from nowhere else, and rendered three ways: `../css/s01.css`, `/css/s01.css`,
   `css/s01.css`. The probe never painted - the frame's mean RGB stayed at the ground colour (23, 18, 15), and the
   renderer logged no 404, so the file was found and simply not applied.
2. **An inline `<style>` on a composition applies, and does not leak between beats.** Both beats defined `.probe`
   with a different colour. At t=3.52 s, inside the 0.04 s overlap where both compositions are mounted at once,
   beat 1's half of the frame was still red (252, 1, 1) while beat 2's half was green (0, 254, 0). Same selector,
   two beats, each kept its own.
3. **The channel CSS reaches every beat through `index.html`**, which links `css/base.css` and `css/channel.css` at
   the root. That is the only path the palette and the type scale take.

**Retraction.** Commit b054e95 concluded from a byte-identical render that a mounted sub-composition resolves its
own linked stylesheets. That conclusion does not survive experiment 1: `index.html` linked the same two files in both
variants, so the linked and inline renders were styled identically either way and the test could not tell them
apart. The rule is retracted; what is measured now is the list above.

Consequences for our build:

- Rule 1 (link inside the `<template>`) does not arise in our shape, because our compositions have no `<template>`
  and their `<link>`s are inert regardless. The injected channel links stay only so a composition opened directly
  in a browser is still styled; in the render they are dead weight, and `index.html` is what carries the channel.
  **Unverified:** why the runtime drops them - the template-shape findings suggest it keeps only template content,
  and our shape has no template at all.
- Rule 2 (namespace per composition) is not needed for beat-local inline styles, which are scoped. It is needed for
  anything added to the shared files `index.html` links: there an identical selector is global and the last mounted
  stylesheet wins, which is the six-composition measurement above. Keep beat-local rules in the beat's own
  `<style>`; add nothing beat-specific to `base.css` or `channel.css`.
- **A font bug this turned up, fixed:** `css/channel.css` declared `src: url("assets/fonts/...")`, which from inside
  `css/` resolves to `/css/assets/fonts/...` and 404'd on every render, so the declared faces never loaded and
  Chrome used a fallback. The URL is now `../assets/fonts/...`; renders log no 404 for the fonts.
  In this environment the pixels never depended on that file: rendering with the build's whole `assets/fonts/`
  directory moved away produced a byte-identical mp4 (sha256 4268b6b8...), because Cairo Black and the Noto Kufi
  faces are also installed system-wide (`~/.fonts/Cairo-Black.ttf`, 15 Kufi faces in `fc-list`). The build's copies
  are what make the render portable to a machine without them; before the fix they would have 404'd there.

## Related

- `docs/RENDER_NOTES.md` - the render lock, detached rendering, the clip-window overlap, the self-closing-comment
  trap in the generated `<head>`.
- `docs/archive/MOTION_RULES.md` H - transform-only motion, because lint rejects layout properties.
