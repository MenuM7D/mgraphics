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
