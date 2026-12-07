#!/usr/bin/env python3
"""Hash of what a config changes in the PICTURE and the SOUND. Prose fields (style, concept: the written description of the
look and idea) are left out, so rewriting a description never makes a finished render look stale (owner-agent decision Dec 5:
the gate passed while the record lied, so the record is fixed and the gate must not punish a description edit).
  python3 tools/derived_hash.py hash <project>              print the hash of the project's config
  python3 tools/derived_hash.py record <project> <final>    write out/<final stem>.derived.json {config_pixel_hash} for a file that was rendered from this config
The record is written by step_encode at encode time. A hand-written record is only true if config.json has not changed since the render
(the gate DERIVED-DATA-FPS also requires every frame to be newer than the config, which proves that)."""
import hashlib, json, sys
from pathlib import Path
PROSE_KEYS = ('style', 'concept')

def pixel_hash(cfg):
    d = {k: v for k, v in cfg.items() if k not in PROSE_KEYS}
    return hashlib.sha256(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

def record_path(final):
    final = Path(final); return final.with_name(final.stem + '.derived.json')

def write_record(proj, final):
    cfg = json.loads((Path(proj) / 'config.json').read_text())
    p = record_path(final); p.write_text(json.dumps({'config_pixel_hash': pixel_hash(cfg), 'prose_keys_excluded': list(PROSE_KEYS)}, indent=1)); return p

if __name__ == '__main__':
    cmd, proj = sys.argv[1], sys.argv[2]
    if cmd == 'hash': print(pixel_hash(json.loads((Path(proj) / 'config.json').read_text())))
    elif cmd == 'record': print('wrote', write_record(proj, sys.argv[3]))
