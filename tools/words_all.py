#!/usr/bin/env python3
"""Word timestamps for every scene voiceover of a project: python3 tools/words_all.py projects/<p>/config.json
Writes projects/<p>/build/words/a<N>.json (scene-local seconds from the start of the narration). SFX use them via {"word": "..."}."""
import sys, json, subprocess
from pathlib import Path
cfg = json.load(open(sys.argv[1])); pdir = Path(sys.argv[1]).parent; out = pdir / 'build' / 'words'; out.mkdir(parents=True, exist_ok=True)
lang = cfg.get('lang', 'ar'); tool = Path(__file__).parent / 'words.py'
for i, s in enumerate(cfg['scenes']):
    wav = pdir / 'build' / 'audio' / f'a{i+1}.wav'
    r = subprocess.run([sys.executable, str(tool), str(wav), lang], capture_output=True, text=True)
    (out / f'a{i+1}.json').write_text(r.stdout or '[]'); print(i + 1, len(json.loads(r.stdout or '[]')), 'words')
