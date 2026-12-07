#!/usr/bin/env python3
"""python3 tools/new_project.py <name>   -> scaffold projects/<name>/ from projects/_starter.

Copies the starter's gen_config.py, style.json and the two example beats in scenes/. Then put narration in
audio/a<N>.wav and the same words in script/s<N>.txt, write each beat's composition, and run
    python3 make_video.py projects/<name>
"""
import shutil, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
name = sys.argv[1] if len(sys.argv) > 1 else sys.exit('usage: tools/new_project.py <name>')
p = R / 'projects' / name
if p.exists():
    sys.exit(f'{p.relative_to(R)} already exists')
for d in ('audio', 'script', 'scenes'):
    (p / d).mkdir(parents=True)
shutil.copy(R / 'projects/_starter/gen_config.py', p / 'gen_config.py')
shutil.copy(R / 'projects/_starter/style.json', p / 'style.json')
for f in (R / 'projects/_starter/scenes').glob('*.html'):
    shutil.copy(f, p / 'scenes' / f.name)
(p / 'MUSIC.md').write_text(f'# Music credits, {name}\n- Music: generated in code (engine/synth.py), mood/BPM/key in gen_config.py MUSIC. No third-party track.\n')
print(f'created {p.relative_to(R)}. Next: narration in audio/a<N>.wav + script/s<N>.txt, beats in scenes/scene-NN.html, then\n'
      f'  python3 make_video.py projects/{name}')
