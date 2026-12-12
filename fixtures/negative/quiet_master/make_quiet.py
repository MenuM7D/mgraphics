"""Generate the quiet-master negative in a caller-owned temporary directory.

The fixture is a delivered file far under the master target: 3 s of a quiet tone, tens of LU below -14. `loudness_gate` has
to fail it by naming the measured loudness against the target.

    python3 fixtures/negative/quiet_master/make_quiet.py /tmp/quiet
    python3 gates/loudness_gate.py --project /tmp/quiet
"""
import json
import subprocess
import sys
from pathlib import Path

out = Path(sys.argv[1]).resolve()
(out / "build").mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y",
                "-f", "lavfi", "-i", "color=s=160x90:r=60:d=3",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=3",
                "-af", "volume=-12dB", "-t", "3", "-c:v", "libx264", "-c:a", "aac",
                str(out / "quiet_60fps.mp4")], check=True)
(out / "build" / "timeline.json").write_text(json.dumps({"total": 3.0}, indent=1) + "\n", encoding="utf-8")
print("quiet_master: quiet_60fps.mp4 written, well under the master target")
