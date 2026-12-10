#!/usr/bin/env python3
"""python3 tools/style_check.py [config.json]
No argument: print the last 3 rows of docs/STYLE_LOG.md. With a config: compare the film's palette against them.

One ground and one accent per video, and neither may repeat the last three videos. The palette comes from
style.json (palette.pick when the film chose its own, else palette.channel_default) - the channel file wins.
The old checks for atmospheres, environments and concept backgrounds went with the drawing engine: a film is
no longer designed by choosing a backdrop, so there is nothing to vary there.
"""
import json, re, sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent


def rows():
    out = []
    for l in (R / 'docs/STYLE_LOG.md').read_text().splitlines():
        if l.startswith('|') and not l.startswith('|---') and not l.startswith('| video'):
            out.append([c.strip() for c in l.strip('|').split('|')])
    return out


def rgb(s):
    s = (s or '').strip()
    m = re.match(r'#([0-9a-fA-F]{6})', s)
    if m:
        h = m.group(1); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)', s)
    return tuple(int(x) for x in m.groups()) if m else None


def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** .5 if a and b else 999


def palette(st):
    """bg and accent, from either shape of the channel file: the locked one measured off the approved film
    (ground stops, ink, accent, card, chip) or the older flat one (pick / channel_default)."""
    pal = (st or {}).get('palette') or {}
    pick = pal.get('pick') or pal.get('channel_default') or {}
    g = pal.get('ground') or {}
    return pick.get('bg') or g.get('mid') or '', pick.get('accent') or pal.get('accent') or ''


def show():
    print('PREVIOUS VIDEOS (docs/STYLE_LOG.md): the palette must differ from the last three')
    for x in rows()[-3:]:
        print(' -', ' | '.join(x))


def check(cfg, name, st=None):
    """Returns (errors, warnings). Errors stop a build only when cfg.enforce_style is set."""
    st = st if st is not None else json.loads((R / 'projects' / name / 'style.json').read_text()) if (R / 'projects' / name / 'style.json').exists() else {}
    prev = [r for r in rows() if r[0] != name][-3:]
    errs, warns = [], []
    bg, ac = palette(st)
    if not bg or not ac:
        warns.append('style.json has no palette (neither palette.ground/ink/accent nor palette.pick): the film falls back to the engine default')
        return errs, warns
    for r in prev:
        cell = next((c for c in r if c.count('/') == 1 and c.startswith('#')), '')
        if not cell:
            continue
        pb, pa = (rgb(x) for x in cell.split('/')[:2])
        if dist(rgb(bg), pb) < 60 and dist(rgb(ac), pa) < 90:
            errs.append(f"palette (bg {bg}, accent {ac}) is close to {r[0]}'s ({cell}): one ground and one accent per video, and not the last three")
    return errs, warns


if __name__ == '__main__':
    if len(sys.argv) > 1:
        c = json.load(open(sys.argv[1]))
        e, w = check(c, c.get('name'))
        print('\n'.join(['ERROR: ' + x for x in e] + ['warning: ' + x for x in w]) or 'style ok')
        sys.exit(1 if e else 0)
    show()
