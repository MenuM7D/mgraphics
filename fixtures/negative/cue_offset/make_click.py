"""Generate the late-cue negative in a caller-owned temporary directory."""
from pathlib import Path
import shutil
import subprocess
import sys

out = Path(sys.argv[1]).resolve()
(out / 'build').mkdir(parents=True, exist_ok=True)
shutil.copyfile(Path(__file__).parent / 'build' / 'motions.json', out / 'build' / 'motions.json')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'color=s=160x90:r=60:d=8',
                '-f', 'lavfi', '-i', 'sine=frequency=900:sample_rate=48000:duration=0.05',
                '-af', 'adelay=5400,apad=whole_dur=8', '-t', '8', '-c:v', 'libx264',
                '-c:a', 'aac', str(out / 'click.mp4')], check=True)
# the cue's own stem, at the level the table asks for, so the only thing wrong with this fixture is the offset
import math
import numpy as np
sr, sec = 48000, 8.0
x = np.zeros(int(sr * sec), np.float32)
i, n = int(5.6 * sr), int(0.02 * sr)
x[i:i + n] = (10 ** (-16.0 / 20.0)) * np.hanning(n).astype(np.float32)
stems = out / 'build' / 'stems'
stems.mkdir(parents=True, exist_ok=True)
import wave
w = wave.open(str(stems / 'cue_00.wav'), 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
