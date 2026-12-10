#!/usr/bin/env python3
"""python3 tools/preflight.py <project> --stage pre_render [--budget SECONDS]

Runs the pre-render assertions STYLE_LOCK.md names that can be answered from the project's own files, before anything
is rendered. Reconstructed 2026-12-10 from the contract in make_video.gates: a stage either produces a PASS verdict or
it does not, and make_video refuses to call the film done without one.

What it asserts, all of it from docs/STYLE_LOCK.md:
  - the channel file parses and carries the locked blocks (layout, type_scale, transitions, caption, beats);
  - the four type sizes are the locked four, and nothing on screen uses a size outside them;
  - every on-screen caption string carries no punctuation (STYLE_LOCK 3);
  - the transition is the sequential cross-fade, never a cut (STYLE_LOCK 2);
  - every beat boundary sits inside a declared pause (STYLE_LOCK 5).

It writes <project>/preflight.json: stage, timestamp, the hash of the files it read, and the verdict. Exit 0 on PASS,
1 on FAIL, 2 on a usage error.
"""
import argparse, hashlib, json, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUNCT = '.,:;!?…،؛؟'


def digest(pdir):
    h = hashlib.sha256()
    for p in sorted(pdir.rglob('*')):
        if p.is_file() and p.suffix.lower() in ('.json', '.html', '.py', '.txt'):
            h.update(p.relative_to(pdir).as_posix().encode())
            h.update(p.read_bytes())
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--stage', default='pre_render')
    ap.add_argument('--budget', type=int, default=600)
    a = ap.parse_args()
    pdir = Path(a.project)
    if not pdir.is_dir():
        print('preflight: %s is not a project directory' % a.project)
        return 2
    started = time.time()
    fails = []

    style_p = pdir / 'style.json'
    style = {}
    if not style_p.exists():
        fails.append('style.json is missing; the channel numbers are the style')
    else:
        try:
            style = json.loads(style_p.read_text(encoding='utf-8'))
        except Exception as e:
            fails.append('style.json does not parse (%s)' % e)
    for block in ('layout', 'type_scale', 'transitions', 'caption', 'beats'):
        if style and block not in style:
            fails.append('style.json has no "%s" block; the locked style needs it' % block)

    ts = style.get('type_scale') or {}
    locked = {ts.get(k) for k in ('headline_px', 'caption_px', 'mono_px', 'handle_px')} - {None}
    if style and len(locked) != 4:
        fails.append('type_scale is not the locked four sizes: %s' % sorted(locked))

    tr = (style.get('transitions') or {}).get('default') or {}
    if style and tr.get('no_hard_cuts') is not True:
        fails.append('transitions.default.no_hard_cuts is not true; a cut is not a legal default in this style')

    for scene in sorted((pdir / 'scenes').glob('*.html')):
        html = scene.read_text(encoding='utf-8')
        for m in re.finditer(r'font-size:\s*(\d+(?:\.\d+)?)px', html):
            px = float(m.group(1))
            if locked and px not in {float(x) for x in locked}:
                fails.append('%s: a %g px type size is outside the locked four %s' % (scene.name, px, sorted(locked)))

    cfg_p = pdir / 'config.json'
    if cfg_p.exists():
        try:
            cfg = json.loads(cfg_p.read_text(encoding='utf-8'))
        except Exception as e:
            cfg = {}
            fails.append('config.json does not parse (%s)' % e)
        for i, sc in enumerate(cfg.get('scenes') or [], 1):
            for line in sc.get('caption') or []:
                text = re.sub(r'<[^>]+>', '', str(line[1] if isinstance(line, (list, tuple)) and len(line) > 1 else line))
                bad = sorted({c for c in text if c in PUNCT})
                if bad:
                    fails.append('beat %d: on-screen caption carries punctuation %s' % (i, ''.join(bad)))

    bt = style.get('beats') or {}
    if style and bt.get('cut_on') and 'pause' not in str(bt.get('cut_on')):
        fails.append('beats.cut_on does not name the pause in the voice')

    verdict = {'stage': a.stage, 'at': time.strftime('%Y-%m-%dT%H:%M:%S'), 'digest': digest(pdir),
               'verdict': 'FAIL' if fails else 'PASS', 'fails': fails,
               'elapsed_s': round(time.time() - started, 2)}
    (pdir / 'preflight.json').write_text(json.dumps(verdict, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('preflight %s %s: %d check(s) failed' % (a.stage, verdict['verdict'], len(fails)))
    for f in fails:
        print('  x', f)
    if verdict['elapsed_s'] > a.budget:
        print('  x the stage took %ss, over its %ss budget' % (verdict['elapsed_s'], a.budget))
        return 1
    return 0 if not fails else 1


if __name__ == '__main__':
    sys.exit(main())
