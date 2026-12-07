# Toolchain

Three external tools do work the repo does not try to reinvent. Each one has one job, stated here so nothing is
added to it quietly.

| tool | version | its job |
|---|---|---|
| FFmpeg + ffprobe | system | decode and encode. Every final is H.264 High, yuv420p, bt709, tv range, AAC 128k, faststart (numbers in `projects/_starter/style.json`). ffprobe is how a claim about a file is checked: resolution, fps, pixel format, colour tags, duration, stream count. |
| yt-dlp | pinned in `requirements.txt` | fetch a reference film for `studio/reference-films/`. Nothing else. A reference is studied frame by frame and filed with its study; it is never cut into a video. |
| faster-whisper (Whisper) | pinned in `requirements.txt` | two jobs, and both are checks rather than conveniences: **transcribe** the narration to word timings that captions and word-anchored sound effects are placed against, and **verify sync** - the transcription is compared with the audio that is actually in the final file, so a cut or a drift shows up as words that do not match the picture instead of being assumed correct. |

Python: `pip install -r requirements.txt`. System: FFmpeg, ffprobe and Google Chrome (headless) must be on PATH.
Fonts are vendored in `assets/fonts/` and installed by `tools/setup.sh`.
