#!/usr/bin/env python3
"""Sourced imagery: a film that names a thing shows the real thing, and says where it came from.

    python3 tools/sourcing.py check projects/<name>     # what the lint runs for every project
    python3 tools/sourcing.py list projects/<name>      # the named things the detector finds, per beat

The rule this enforces is the owner's, ported from the m7d-character repo (AGENTS.md "Real images first", owner
Nov 30; docs/SHOT_PLANNING.md; docs/VOICE.md "Internet assets"): for anything a video talks about - a tool, a product,
a company, a model, a benchmark, a place - use a real image from a real source, log the URL and the licence, and only
draw a stand-in with a written reason that no real source exists. A drawn logo of a real product is the one thing a
drawn stand-in must never be, because the mark is the recognition.

How a beat declares its subjects (config.json, one entry per named thing the beat shows):

    "subjects": [{"name": "Claude", "kind": "LOGO", "file": "img/claude-mark.svg",
                  "source": "https://www.anthropic.com/", "licence": "trademark, shown as the mark itself",
                  "date": "2026-12-08", "shown_px": [220, 220]}]

or, when nothing real exists:

    "subjects": [{"name": "the queue", "kind": "DRAWN",
                  "why_drawn": "no product or place exists for an abstract queue; the idea is the movement"}]

and projects/<name>/SOURCES.md carries one provenance line per subject:

    - Claude | LOGO | img/claude-mark.svg | https://www.anthropic.com/ | trademark, shown as the mark itself | 2026-12-08 | beat 2, 220x220

Exit 0 clean, 1 with every failure named. Standard library only: it runs in CI with no install step.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ALLOW_FILE = ROOT / 'tools' / 'sourcing_allow.txt'
BRAND_FILE = ROOT / 'tools' / 'brands.txt'
LATIN = re.compile(r'[A-Za-z][A-Za-z0-9.+#_-]*[A-Za-z0-9+#]|[A-Za-z]')
TAG = re.compile(r'<[^>]+>')
NON_TEXT = re.compile(r'<(script|style)\b[^>]*>.*?</\1>', re.S | re.I)
URL = re.compile(r'https?://\S+')
IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.svg', '.gif', '.avif')
MIN_WORDS_DRAWN = 6           # designed is the default now; the reason only has to say why design carries it
MIN_BYTES = 1024              # smaller than this is a placeholder, not an image
MIN_BYTES_SVG = 400           # a mark drawn as paths is a few hundred bytes and is not a placeholder


def brand_list():
    if not BRAND_FILE.exists():
        return set()
    out = set()
    for line in BRAND_FILE.read_text(encoding='utf-8').splitlines():
        t = line.split('#', 1)[0].strip()
        if t:
            out.add(t.lower())
    return out


def allow_list():
    if not ALLOW_FILE.exists():
        return set()
    words = set()
    for line in ALLOW_FILE.read_text(encoding='utf-8').splitlines():
        t = line.split('#', 1)[0].strip()
        if t:
            words.add(t.upper())
    return words


def plain(text):
    """Only what a viewer reads: CSS and script bodies are machinery, not things the film talks about."""
    return ' '.join(TAG.sub(' ', NON_TEXT.sub(' ', text or '')).replace('&nbsp;', ' ').split())


def beat_text(pdir, cfg, i, scene):
    """Everything the beat says: its spoken script, its captions, and the words inside its composition."""
    bits = []
    script = scene.get('script')
    if script and (pdir / script).exists():
        bits.append((pdir / script).read_text(encoding='utf-8'))
    if scene.get('text'):
        bits.append(str(scene['text']))
    for _, html in (scene.get('caption') or []):
        bits.append(plain(html))
    comp = scene.get('comp')
    if comp and (pdir / comp).exists():
        bits.append(plain((pdir / comp).read_text(encoding='utf-8')))
    return '\n'.join(bits)


def named_things(text, allow, brands=None):
    """Latin tokens the film says out loud or shows, minus the ones that are the language of the medium.

    This is a floor, not a ceiling: a thing the detector misses still has to be declared, because the author knows the
    subject and the detector only sees letters."""
    brands = brands if brands is not None else brand_list()
    out = []
    for tok in LATIN.findall(text or ''):
        t = tok.strip('.,:;!?')
        if not t or t.upper() in allow or not t[0].isalpha():
            continue
        # A named thing is written like a name (a capital) or is on the brand list. A lowercase Latin word inside Arabic
        # is a technical word the film says, not a product it shows - the author declares it if it is one.
        if not (t[0].isupper() or t.lower() in brands):
            continue
        if t not in out:
            out.append(t)
    return out


def library_record(asset_id):
    """A library asset's own record: the file, and where it came from. One place, written once (tools/asset_add.py)."""
    for folder in ('marks', 'screens'):
        p = ROOT / 'library' / 'assets' / folder / (asset_id + '.json')
        if p.exists():
            rec = json.loads(p.read_text(encoding='utf-8'))
            rec['file'] = str(Path('library') / 'assets' / folder / Path(rec['file']).name)
            return rec
    return None


def sources_lines(pdir):
    p = pdir / 'SOURCES.md'
    if not p.exists():
        return None
    return [ln.strip() for ln in p.read_text(encoding='utf-8').splitlines() if ln.strip().startswith('-')]


def check_project(pdir, cfg=None):
    pdir = Path(pdir)
    cfg = cfg if cfg is not None else json.loads((pdir / 'config.json').read_text(encoding='utf-8'))
    allow, brands = allow_list(), brand_list()
    fails, rows = [], []
    lines = sources_lines(pdir)
    declared_any = False
    detected_total = declared_ok = 0
    for i, scene in enumerate(cfg.get('scenes') or [], start=1):
        where = f'{pdir.name} beat {i}'
        things = named_things(beat_text(pdir, cfg, i, scene), allow, brands)
        subjects = scene.get('subjects') or []
        if subjects:
            declared_any = True
        by_name = {}
        for s in subjects:
            by_name[str(s.get('name', '')).strip()] = s
        detected_total += len(things)
        # 1. every named thing the beat says is declared
        for t in things:
            if t in by_name:
                declared_ok += 1
                continue
            near = [n for n in by_name if n and (n.lower() == t.lower() or t.lower() in n.lower())]
            if near:
                declared_ok += 1
                continue
            fails.append(f'{where}: names {t!r} with no sourced image declared (add it to the beat\'s subjects)')
        # 2. every declared subject is really there, and is sourced or has a written reason
        for s in subjects:
            name = str(s.get('name', '')).strip()
            kind = str(s.get('kind', '')).strip().upper()
            if not name:
                fails.append(f'{where}: a subject entry has no name')
                continue
            if kind in ('DRAWN', 'DESIGNED'):
                why = str(s.get('why_drawn') or s.get('why_designed') or '').strip()
                # a brand mark is the one thing design cannot stand in for: the mark itself is the recognition.
                # A brand NAME listed as text (a chip, a licence title) is not a mark, and says so with "mark": false.
                if brands and name.strip().lower() in {b.lower() for b in brands} and s.get('mark', True) is not False:
                    fails.append(f'{where}: {name!r} is a brand; show the official mark as LOGO, or set '
                                 f'"mark": false if the name is only listed as text (docs/SOURCING.md)')
                if len(why.split()) < MIN_WORDS_DRAWN:
                    fails.append(f'{where}: {name!r} is designed with no written reason ({len(why.split())} words, '
                                 f'{MIN_WORDS_DRAWN} needed) - say why design carries it')
                rows.append((name, kind, why))
                continue
            status = str(s.get('status') or '').strip().lower()
            if status == 'requested':
                fails.append(f'{where}: {name!r} was requested by the owner and is still not sourced - the film '
                             f'cannot ship with an unsourced pick (tools/apply_choice.py --sourced)')
                continue
            lib = str(s.get('lib') or '').strip()
            if lib:
                rec = library_record(lib)
                if not rec:
                    fails.append(f'{where}: {name!r} points at library asset {lib!r}, which has no record')
                    continue
                s = dict(s, file=rec['file'], source=s.get('source') or rec['source'],
                         licence=s.get('licence') or rec['licence'], date=s.get('date') or rec['date'])
            rel = str(s.get('file') or '').strip()
            if not rel:
                fails.append(f'{where}: {name!r} declares no image file')
                continue
            f = pdir / rel
            if not f.exists():
                fails.append(f'{where}: {name!r} points at {rel}, which does not exist')
            elif f.stat().st_size < (MIN_BYTES_SVG if f.suffix.lower() == '.svg' else MIN_BYTES):
                fails.append(f'{where}: {rel} is {f.stat().st_size} bytes, a placeholder rather than an image')
            elif f.suffix.lower() not in IMAGE_EXT:
                fails.append(f'{where}: {rel} is not an image ({f.suffix})')
            # planned is not shipped: the image has to reach the frame
            refs = [rel, Path(rel).name]
            haystack = ''
            comp = scene.get('comp')
            if comp and (pdir / comp).exists():
                haystack += (pdir / comp).read_text(encoding='utf-8')
            haystack += json.dumps(scene, ensure_ascii=False)
            if not any(r in haystack for r in refs):
                fails.append(f'{where}: {rel} is declared for {name!r} but the beat never uses it')
            src = str(s.get('source') or '').strip()
            lic = str(s.get('licence') or s.get('license') or '').strip()
            date = str(s.get('date') or '').strip()
            if not URL.match(src):
                fails.append(f'{where}: {name!r} has no source URL')
            if not lic:
                fails.append(f'{where}: {name!r} has no licence recorded')
            if not re.match(r'\d{4}-\d{2}-\d{2}$', date):
                fails.append(f'{where}: {name!r} has no capture date (YYYY-MM-DD)')
            # 3. the provenance line lives in SOURCES.md, not only in the config
            if lines is None:
                fails.append(f'{pdir.name}: SOURCES.md is missing; every sourced image gets a provenance line there')
            elif not any(name in ln and rel in ln and URL.search(ln) for ln in lines):
                fails.append(f'{where}: SOURCES.md has no provenance line for {name!r} ({rel} + source URL)')
            rows.append((name, kind or 'IMAGE', rel))
    if detected_total and not declared_any and lines is None:
        fails.append(f'{pdir.name}: the film names things but has no SOURCES.md')
    return fails, rows, detected_total, declared_ok


def main(argv):
    if not argv or argv[0] not in ('check', 'list'):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    dirs = [Path(p) for p in rest] if rest else sorted(
        p for p in (ROOT / 'projects').iterdir() if (p / 'config.json').exists())
    bad = 0
    for pdir in dirs:
        cfg = json.loads((pdir / 'config.json').read_text(encoding='utf-8'))
        if cmd == 'list':
            allow, brands = allow_list(), brand_list()
            print(f'## {pdir.name}')
            for i, scene in enumerate(cfg.get('scenes') or [], start=1):
                things = named_things(beat_text(pdir, cfg, i, scene), allow, brands)
                print(f'  beat {i}: {things if things else "-"}')
            continue
        fails, rows, total, ok = check_project(pdir, cfg)
        cov = (100.0 * ok / total) if total else 100.0
        print(f'{pdir.name}: {len(rows)} subject(s), real-asset coverage {cov:.0f}% '
              f'({ok} of {total} named things declared)')
        for f in fails:
            print('  ✗', f)
        bad += len(fails)
    if bad:
        print(f'SOURCING: {bad} failure(s)')
        return 1
    print('sourcing ok')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
