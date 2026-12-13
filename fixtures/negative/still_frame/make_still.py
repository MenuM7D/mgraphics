"""Generate the still-frame negative in a caller-owned temporary directory.

The fixture is a delivered-looking film that never moves: six seconds of one frame, with three caption lines on it. `still_frame_gate` has to fail it twice over - once for the run of still frames past the ceiling, and once per caption line that has nothing moving on the stage - instead of standing down because it found nothing to measure. It is generated here rather than committed, because no video lives in the repo (the same rule make_late.py and make_quiet.py follow).

    python3 fixtures/negative/still_frame/make_still.py /tmp/still
    python3 gates/still_frame_gate.py --video /tmp/still/still.mp4 --chunks /tmp/still/caption_chunks.json
"""
import json
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)

subprocess.run(["ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "color=c=0x141210:s=576x1024:r=30:d=6",
                "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30",
                str(out / "still.mp4")], check=True)

(out / "caption_chunks.json").write_text(json.dumps([
    {"start": 0.0, "text": "سطر أول ثابت"},
    {"start": 2.0, "text": "سطر تاني ثابت"},
    {"start": 4.0, "text": "سطر تالت ثابت"},
], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("still_frame: still.mp4 written, 6.0 s of a single frame under three caption lines")
