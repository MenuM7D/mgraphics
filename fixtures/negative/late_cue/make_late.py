"""Generate the late-sync negative in a caller-owned temporary directory.

The fixture is a film whose plan is right and whose sound is late: one motion at 1.000 s, one cue on it, and a stem
whose first sample above -40 dBFS arrives 500 ms after the motion. `sync_gate` has to fail it by naming that offset
against the family's window - not because it found nothing to measure.

    python3 fixtures/negative/late_cue/make_late.py /tmp/late
    python3 gates/sync_gate.py --project /tmp/late
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

out = Path(sys.argv[1]).resolve()
build = out / "build"
(build / "stems").mkdir(parents=True, exist_ok=True)
(build / "motions.json").write_text(json.dumps({
    "motions": [{"i": 0, "type": "impact", "t": 1.0, "layers": 1}],
    "sfx": [{"at": 1.0, "k": "impact", "motion": 0, "family": "impact", "gain": -16.0}],
    "silent": [],
}, indent=1) + "\n", encoding="utf-8")

SR, SEC = 48000, 3.0
x = np.zeros(int(SR * SEC), np.float32)
i, n = int(1.5 * SR), int(0.02 * SR)                 # 500 ms after the motion at 1.000 s
x[i:i + n] = (10 ** (-16.0 / 20.0)) * np.hanning(n).astype(np.float32)
w = wave.open(str(build / "stems" / "cue_00.wav"), "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print("late_cue: motion 1.000s, onset 1.500s (+500 ms)")
