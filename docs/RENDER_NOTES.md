# Render notes: what the renderer actually does

Findings from the HyperFrames test on 2026-12-07, each one an hour if met cold. They are operational facts, not
preferences, and `make_video.py` handles the ones it can handle itself.

**One render at a time, behind a lock.** HyperFrames serialises renders with `~/.cache/hyperframes/locks/render.lock`.
A killed render leaves that file behind and the next render waits on it silently. `make_video.py` checks the lock
before rendering: if the file exists and no `hyperframes.mjs render` process is alive, it says so and removes it.

**A background render must be detached.** A render cancels itself with `render_cancelled_parent_exited` when its
launcher exits. For anything launched in the background, set `HYPERFRAMES_RENDER_DETACHED=1` and give it its own
process group. `make_video.py` runs the render in the foreground on purpose, so the shell's life is the render's life.

**A clip's own `data-duration` hides it, even mid-tween.** A clip whose window has closed disappears even if its
GSAP tween is still running, which is how a crossfade in the test scene got a hole punched in it. Clip windows must
overlap, never abut. The build gives captions and beat hosts an overlap of about two frames for that reason.

**Static frames are deduped, so render time is a motion meter.** The renderer reuses frames that have not changed
(the test reported 85 of 120 reused). A still hold is nearly free; a beat that moves pays full price. If a render
comes back suspiciously cheap, the beat is probably not moving, which is the defect `tools/cut_motion_check.py`
measures from the other end.

**A CSS comment can silently kill every variable.** A comment containing `projects/*/style.json` ends at its own
`*/`, and the rules after it - the `:root` block with the palette - are thrown away. The symptom is not a CSS error:
every `var(--ink)` falls back to its initial value and the whole film renders black on black, which reads exactly
like a stylesheet that failed to load. Check the variables, not the network tab.

**Linked stylesheets in a mounted sub-composition do work.** Re-tested deliberately on 2026-12-07: a sub-composition
mounted with `data-composition-src` linking `../css/x.css` (outside its own directory), `x.css` (beside it) and
`/css/x.css` (absolute) all applied, and the rendered pixels carried the colours. The build links its two stylesheets
rather than inlining them, and a render with linked CSS is byte-identical to the same render with inline CSS.

**Fast capture does not engage on Linux.** `--experimental-fast-capture` is a macOS hardware-GPU path; on Linux the
screenshot path is what runs, at roughly 58 ms a frame, and installing `chrome-headless-shell` does not change that.

**Two things that are solid and worth relying on:** a re-render of an unchanged project is byte-identical, and audio
lands at a constant +1.40 ms with 0.03 ms of drift over 10.3 s, a tenth of a frame. The file we ship is the file we
measured.
