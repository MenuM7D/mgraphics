# Toolchain

Four external tools do work the repo does not reinvent. Each has one job, stated here so nothing is added quietly.

| tool | version | its job |
|---|---|---|
| HyperFrames | `hyperframes@0.10.20`, installed per machine (`npm install --prefix ~/.local hyperframes@0.10.20`) | the renderer. It seeks each beat's GSAP timeline frame by frame in Chrome and encodes straight to MP4. `engine/hfbuild.py` writes the project; `make_video.py` runs `hyperframes render -f 60 -q delivery --video-bitrate 10M --max-bitrate 12M --keyframe-interval 2 --strict`. |
| GSAP | 3.15.0, vendored at `hyperframes/vendor/gsap.min.js` | the animation runtime inside every composition. Vendored on purpose: a render must not depend on a CDN being up. |
| chrome-headless-shell | installed with `npx @puppeteer/browsers install chrome-headless-shell@stable` (lands in `~/.cache/puppeteer`) | the fast capture path. Without it the renderer falls back to screenshots at roughly 58 ms a frame, which is most of a 50-second film's render time. |
| FFmpeg + ffprobe | system | audio mixing (the audio step) and every measurement of a finished file. A claim about a file is checked with ffprobe: resolution, fps, pixel format, colour tags, duration, streams. |
| yt-dlp | pinned in `requirements.txt` | fetch a reference clip to study. Nothing else. A reference is studied frame by frame and its numbers are written into the style; it is never cut into a video and it is never committed here. |
| faster-whisper | pinned in `requirements.txt` | word timings for captions and word-anchored SFX, and the voiceover gate: the generated narration is transcribed and diffed against the script, so a clipped or dropped word is caught before the build instead of in the finished cut. Latin terms are reported one by one with what the transcript heard for each. |

## Checks that run on every build

| tool | what it measures |
|---|---|
| `tools/empty_region_check.py` | dead columns and dead edge strips on snapshots before the render. Mandatory; limits in `style.json checks.empty_region`. |
| `tools/cut_motion_check.py` | on the exported file: mean frame-to-frame difference at the cuts against inside the beats, and the share of all movement that lands on the cuts. Published in `docs/STYLE_LOG.md`, not yet enforced. |
| `tools/audio_tail_check.py`, `tools/audio_complete_check.py` | the audio half: nothing clipped at the tail, nothing missing from the narration. |
| `tools/style_check.py` | one ground and one accent per video, and not the last three videos' palette. |

## Script convention

The script is what the synthesiser is fed, so it is written the way the audience writes: **a term without a real
Arabic equivalent goes in Latin letters, normally.** MCP, AI, API, GPU stay as they are. Not spelled out as Arabic
letter names, and not transliterated.

Two reasons. It is how the audience writes these words, so the voice saying them matches the frame they appear in.
And it keeps the script comparable with a transcript: the same term comes back as the same characters.

The voiceover gate is the proof of the convention rather than a rule argued about, and it has been proved: the
same sentence synthesised from the Latin script came back with every term intact (`USB -C`, `MCP`, `AI`, 86.1% of
the script's letters matched), while the older audio recorded from Arabic letter names came back as `يوز بيسي`,
`mcb`, `الآي`, `المسيب` and fails the gate. Fixtures and numbers: `tests/voiceover/README.md`. `tools/script_diff.py` reports
every Latin term in the script with what the transcription heard in its place, and the build fails when a term comes
back as something else or as Arabic letter names - because either means the audio does not contain the term. If the
voice mangles a term, the transcript shows it and the term gets fixed.

Python: `pip install -r requirements.txt`. System: FFmpeg, ffprobe, Node 22 and a Chrome (the renderer brings its own
headless shell). Fonts are vendored in `assets/fonts/`; a project's faces are copied into the HyperFrames build from
there by `engine/hfbuild.py`.
