#!/usr/bin/env python3
"""python3 tools/new_project.py <name> [--demo]   -> scaffold projects/<name>/ from projects/_starter.
--demo copies the 2 sample narration wavs + scripts from projects/sample-html-intro so the pipeline runs end to end immediately."""
import sys, shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent; name = sys.argv[1]; p = R / 'projects' / name
for d in ('audio', 'script', 'music'): (p / d).mkdir(parents=True, exist_ok=True)
shutil.copy(R / 'projects/_starter/gen_config.py', p / 'gen_config.py')
shutil.copy(R / 'projects/_starter/style.json', p / 'style.json')
(p / 'MUSIC.md').write_text(f'# Music credits, {name}\n- Music: generated in code (engine/synth.py), mood/BPM/key in gen_config.py MUSIC. No third-party track.\n')
if '--demo' in sys.argv:
    for i in (1, 2):
        shutil.copy(R / f'projects/sample-html-intro/audio/a{i}.wav', p / f'audio/a{i}.wav'); shutil.copy(R / f'projects/sample-html-intro/script/s{i}.txt', p / f'script/s{i}.txt')
if '--demo' in sys.argv:   # demo concept + two layers so the dry run passes the concept check
    g = (p / 'gen_config.py').read_text()
    # A demo is intentionally synthetic, so give style_check a fresh label.
    g = g.replace('THEME = kit.theme(ATMOSPHERE)', 'THEME = kit.theme(ATMOSPHERE)\nATMOSPHERE = "demo_blueprint"')
    for a, b in (('REPLACE: one line, what this video is about', 'demo: an HTML intro'), ('REPLACE: the visual idea taken from the topic (e.g. a website wireframe that draws itself on drafting paper)', 'demo: tags floating like code rain'),
                 ('["REPLACE1", "REPLACE2", "REPLACE3"]', '["tag", "page", "code"]'), ('REPLACE what the background shows at the start', 'tag rain'), ('REPLACE how it changes with the story', 'page frame appears')):
        g = g.replace(a, b)
    demo = ('THEME = dict(THEME, bg="#3a1d12", accent="#7ee8c0")\n'
            'THEME["bglayers"] = [kit.layer(\'<svg width="1080" height="1920"><text x="80" y="500" font-size="90" fill="#ffffff22">&lt;html&gt;</text></svg>\', "tag rain code", t0=0, t1=6),\n'
            '                     kit.layer(\'<svg width="1080" height="1920"><rect x="60" y="300" width="960" height="1300" fill="none" stroke="#ffffff33" stroke-width="4"/></svg>\', "page frame", t0=4)]\n')
    g = g.replace('GOLD = THEME["accent"]', demo + 'GOLD = THEME["accent"]', 1)
    (p / 'gen_config.py').write_text(g)
import subprocess; subprocess.run([sys.executable, str(R / 'tools/style_check.py')])
print('VARIETY CHECKLIST: new atmosphere, palette, typography, layout, motion language, music mood/BPM/key, SFX flavor, motion language, typography; then add a row to docs/STYLE_LOG.md')
print(f'created {p}. Next: put narration in audio/a<N>.wav + script/s<N>.txt, edit gen_config.py, then:\n  python3 projects/{name}/gen_config.py && python3 make_video.py projects/{name}/config.json --workers 4')
