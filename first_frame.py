#!/usr/bin/env python3
"""Render one frame. This is the whole point of the first commit: a repo that cannot render cannot make a video.

  python3 first_frame.py                     # projects/smoke, frame 60 (t = 1.0 s)
  python3 first_frame.py projects/x --frame 90

It writes projects/<name>/build/ (timeline.json, project.js, video.html + the engine files) and calls the real
renderer (engine/render.py) for a single frame. No audio, no word timings, no gates: those enter the repo when a
build needs them, and each one is recorded in TAKEN.md on the day it arrives.
"""
import json, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
argv = sys.argv[1:]
frame = int(argv[argv.index('--frame') + 1]) if '--frame' in argv else 60   # 1.0 s in: past the entrance
pos = [a for i, a in enumerate(argv) if not a.startswith('-') and (i == 0 or argv[i - 1] != '--frame')]
pdir = Path(pos[0]) if pos else ROOT / 'projects' / 'smoke'

cfg = json.loads((pdir / 'config.json').read_text(encoding='utf-8'))
fps = int(cfg.get('fps', 60))
dur = float(cfg.get('duration', 4.0))
build = pdir / 'build'
build.mkdir(parents=True, exist_ok=True)

# A one-scene timeline. The real pipeline builds this from the audio durations (engine/audio.py); a single frame
# needs only the shape engine.js reads: fps, starts, durs, lead, total, caps.
timeline = {'fps': fps, 'durs': [dur], 'starts': [0], 'lead': [0.0], 'total': dur, 'env': [], 'ons': [], 'caps': None}
(build / 'timeline.json').write_text(json.dumps(timeline))

for f in ('engine.js', 'engine.css', 'effects.js', 'moves.js'):
    shutil.copyfile(ROOT / 'engine' / f, build / f)
shutil.copyfile(ROOT / 'engine' / 'template.html', build / 'video.html')
(build / 'caption_style.js').write_text('window.CAPSTYLE=null;\n')
(build / 'project.js').write_text(
    'const PROJECT=' + json.dumps(cfg, ensure_ascii=False) + ';\nconst CFG=' + (build / 'timeline.json').read_text() + ';')

subprocess.run([sys.executable, '-m', 'engine.render', str(build), str(frame), str(frame + 1), '1',
                str(build / 'frames')], cwd=ROOT, check=True)
print('frame:', build / 'frames' / f'f{frame:05d}.jpg')
