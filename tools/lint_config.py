#!/usr/bin/env python3
"""Standing-rule lint for this repo: the rules a film may not break, checked before anything renders.

    python3 tools/lint_config.py            check every project
    python3 tools/lint_config.py --json     machine-readable

Exit 0 when clean, 1 with every failure named. No dependencies beyond the standard library and git.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import sourcing  # noqa: E402  (the sourced-imagery gate, docs/SOURCING.md)
URL = re.compile(r'(https?://|www\.|t\.me/|@[A-Za-z0-9_]{3,}\b)')
SOURCE_WORDS = re.compile(r'(المصدر|مصدر\s*:|source\s*:|credit\s*:)', re.I)
POSTER_PX = 90              # a font size at or above this in a beat is poster type, not a caption
BREAK_OK = ('؟', '،', '.', '!', ':', '…', '؛', '?', ',')
SECRET_PATTERNS = [
    (re.compile(r'BEGIN [A-Z ]*PRIVATE KEY'), 'a private key'),
    (re.compile(r'AKIA[0-9A-Z]{16}'), 'an AWS access key id'),
    (re.compile(r'sk-[A-Za-z0-9]{24,}'), 'an API secret key'),
    (re.compile(r'gh[pousr]_[A-Za-z0-9]{30,}'), 'a GitHub token'),
    (re.compile(r'xox[baprs]-[A-Za-z0-9-]{10,}'), 'a Slack token'),
    (re.compile(r'(?i)\b(password|passwd|secret|api[_-]?key|token)\b\s*[:=]\s*["\'][^"\']{8,}["\']'),
     'a hard-coded credential'),
]
SPEED = re.compile(r'(atempo|aspeed|rubberband|setpts=.*speed)', re.I)
SKIP_SECRET_SCAN = {'.git', 'node_modules', 'build', 'out', '.venv', 'skills'}


def tracked():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True)
    return [ROOT / p for p in out.stdout.splitlines() if p.strip()]


def project_status():
    """The same declaration the preflight reads (projects/status.json): every project says current or archived, with a
    reason. One place decides which projects exist for a tool, so two tools cannot disagree about it."""
    f = ROOT / 'projects' / 'status.json'
    if not f.exists():
        return {}
    return (json.loads(f.read_text(encoding='utf-8')).get('projects') or {})


def projects():
    if not (ROOT / 'projects').exists():
        return []
    st = project_status()
    out = []
    for p in sorted((ROOT / 'projects').iterdir()):
        if not (p / 'config.json').exists():
            continue
        rec = st.get(p.name) or {}
        if rec.get('status') == 'archived':
            # 20 Dec 2026: the lint stops checking a film that has been archived with its evidence on the record, the
            # same way the preflight already did. The rules it checks are unchanged; the scope follows one declaration
            # instead of two. A project with no entry is still linted, so nothing can hide by staying undeclared.
            print('archived: %-16s %s' % (p.name, rec.get('reason', '(no reason given)')))
            continue
        out.append(p)
    return out


def declared_worlds(style):
    pal = style.get('palette') or {}
    grounds, accents = set(), set()
    for key in ('channel_default', 'dark_world'):
        w = pal.get(key) or {}
        if w.get('bg'):
            grounds.add(w['bg'].upper())
        if w.get('accent'):
            accents.add(w['accent'].upper())
    for g in pal.get('measured_grounds') or []:
        grounds.add(str(g.get('hex', '')).upper())
    for a in pal.get('measured_accents') or []:
        accents.add(str(a.get('hex', '')).upper())
    return grounds, accents


def lint_project(pdir, fails):
    cfg = json.loads((pdir / 'config.json').read_text(encoding='utf-8'))
    style = json.loads((pdir / 'style.json').read_text(encoding='utf-8')) if (pdir / 'style.json').exists() else {}
    name = pdir.name

    # 1. palette must be a declared world, not an invented one
    pal = (style.get('palette') or {})
    pick = pal.get('pick') or {}
    if pick:
        grounds, accents = declared_worlds(style)
        if str(pick.get('bg', '')).upper() not in grounds:
            fails.append(f'{name}: palette.pick bg {pick.get("bg")} is not a declared world ground')
        if str(pick.get('accent', '')).upper() not in accents:
            fails.append(f'{name}: palette.pick accent {pick.get("accent")} is not a declared world accent')

    for i, scene in enumerate(cfg.get('scenes') or [], start=1):
        where = f'{name} beat {i}'
        caps = scene.get('caption') or []
        # 2. a URL or a source credit never goes in frame text
        for _, html in caps:
            if URL.search(html or ''):
                fails.append(f'{where}: caption carries a link or handle: {html!r}')
            if SOURCE_WORDS.search(html or ''):
                fails.append(f'{where}: caption carries a source credit: {html!r}')
        # 3. poster type and captions do not share a beat
        comp = scene.get('comp')
        if comp and (pdir / comp).exists():
            html = (pdir / comp).read_text(encoding='utf-8')
            sizes = [float(x) for x in re.findall(r'font-size:\s*([0-9.]+)px', html)]
            if caps and any(s >= POSTER_PX for s in sizes):
                fails.append(f'{where}: poster type ({max(sizes):.0f} px) and a caption in the same beat')
            for m in re.finditer(r'>([^<>{}]{2,})<', html):
                text = m.group(1).strip()
                if text and URL.search(text):
                    fails.append(f'{where}: frame text carries a link: {text!r}')
        # 4. a spoken sentence breaks only at ؟ ، or a full stop
        script = scene.get('script')
        if script and (pdir / script).exists():
            for ln, line in enumerate((pdir / script).read_text(encoding='utf-8').splitlines(), start=1):
                t = line.strip()
                if t and not t.endswith(BREAK_OK):
                    fails.append(f'{where}: {script}:{ln} breaks a sentence mid-phrase: ...{t[-24:]!r}')
        # 5. a caption chunk ends at punctuation, and the captions cover the line they caption. A chunk that breaks at a
        # space chosen by length cuts a spoken sentence and drops its tail, and every metadata check passes on the
        # broken frames (measured 2026-12-07 on the Ergo build: a question beat shipped without its last half and no ؟).
        plain_caps = []
        for _, html in caps:
            plain = ' '.join(re.sub(r'<[^>]+>', ' ', html or '').replace('&nbsp;', ' ').split())
            if not plain:
                continue
            plain_caps.append(plain)
            if not plain.endswith(BREAK_OK):
                fails.append(f'{where}: caption chunk ends mid-phrase, not at punctuation: ...{plain[-28:]!r}')
        if script and (pdir / script).exists() and plain_caps:
            spoken = ' '.join((pdir / script).read_text(encoding='utf-8').split())
            letters = lambda t: sum(1 for ch in t if ch.isalpha())  # noqa: E731
            have, need = letters(' '.join(plain_caps)), letters(spoken)
            if need and have < 0.9 * need:
                fails.append(f'{where}: the caption is shorter than the line it captions ({have} of {need} letters), '
                             f'so the tail of the line is missing')


    # 6. an interaction declares a contact and a consequence, or it is choreography (engine/interact.py refuses it)
    sys.path.insert(0, str(ROOT))
    for i, scene in enumerate(cfg.get('scenes') or [], start=1):
        comp = scene.get('comp')
        if not comp or not (pdir / comp).exists():
            continue
        try:
            from engine.interact import plan as interact_plan
            ip = interact_plan((pdir / comp).read_text(encoding='utf-8'))
        except SystemExit as e:
            fails.append(f'{name} beat {i}: {e}')
            continue
        if ip and not scene.get('consequence_region'):
            fails.append(f'{name} beat {i}: an interaction needs consequence_region [x,y,w,h] so the consequence can be '
                         f'measured on the delivered file')

    # 7. sound variety: one sound id for the whole film is not a soundtrack.
    # The mix that ships is <project>/sound/cues.json. engine.sfx.plan_ids is a derived plan (one transition cue per
    # beat), so reading it as the soundtrack measures a plan instead of the film: a film with 32 cues in seven kinds
    # showed up as seven cues, six of them one family. Read cues.json when the project has one, fall back to plan_ids
    # when it does not. The thresholds are unchanged either way.
    try:
        from engine.sfx import plan_ids
        cue_file = pdir / 'sound' / 'cues.json'
        if cue_file.exists():
            raw = json.loads(cue_file.read_text(encoding='utf-8'))
            rows = raw.get('cues', raw) if isinstance(raw, dict) else raw
            cues = [{'id': r.get('id') or r.get('sound') or r.get('kind'),
                     'cat': r.get('family') or r.get('cat') or r.get('kind')}
                    for r in rows if (r.get('id') or r.get('sound') or r.get('kind'))]
        else:
            cues = [c for c in plan_ids(cfg, pdir) if c.get('id')]
        if len(cues) >= 4:
            ids = [c['id'] for c in cues]
            distinct = len(set(ids))
            top = max(ids.count(i) for i in ids) / len(ids)
            fams = [c['cat'] for c in cues]
            fam_top = max(fams.count(f) for f in fams) / len(fams)
            if distinct < 4:
                fails.append(f'{name}: {len(ids)} sound cues use only {distinct} distinct sounds; a film needs at least 4')
            motion_scored = isinstance(raw, dict) and raw.get('scoring') == 'motion_table' if cue_file.exists() else False
            if motion_scored and len(set(fams)) < 3:
                fails.append(f'{name}: motion table mix needs at least 3 sound families, got {len(set(fams))}')
            if fam_top > (0.5 if motion_scored else 0.6):
                worst_fam = max(set(fams), key=fams.count)
                fails.append(f'{name}: {100 * fam_top:.0f}% of the sound cues are the {worst_fam} family '
                             f'({fams.count(worst_fam)} of {len(fams)}); one sound for the whole film is the failure '
                             f'this rule exists for')
            if top > 0.5:
                worst = max(set(ids), key=ids.count)
                fails.append(f'{name}: {worst} is {100 * top:.0f}% of all cues ({ids.count(worst)} of {len(ids)}); '
                             f'one sound for the whole film is the failure this rule exists for')
    except Exception as e:
        fails.append(f'{name}: the sound-variety gate could not run ({e})')

    # 8. sourced imagery: a named thing shows a real image with a provenance line (docs/SOURCING.md)
    try:
        src_fails, _rows, _total, _ok = sourcing.check_project(pdir, cfg)
        fails.extend(src_fails)
    except Exception as e:  # a broken checker must fail the gate, never pass it silently
        fails.append(f'{name}: the sourcing gate could not run ({e})')


def archived_prefixes():
    """The directories of projects archived in projects/status.json. One declaration decides which projects exist, and a
    repo-wide rule about what a live film may carry does not reach into a film that is kept as reference (RULES.md 9)."""
    st = project_status()
    return tuple('projects/%s/' % name for name, rec in st.items() if (rec or {}).get('status') == 'archived')


def lint_repo(fails):
    files = tracked()
    keep = archived_prefixes()
    # 5. no produced video is committed
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if rel.startswith(keep):
            continue
        if rel.startswith(('out/', 'projects/')) and rel.endswith(('.mp4', '.mov', '.m4a')):
            fails.append(f'{rel}: a produced media file is committed; out/ and build/ belong outside the repo')
        # fixtures/golden/master.mp4 is the one committed video on purpose: a real 1.5 s render with its provenance,
        # kept so deliverable_gate measures a real file on every run. It is a fixture, not a delivery.
        if f.suffix.lower() in ('.mp4', '.mov') and not rel.startswith(('studio/reference-films/', 'fixtures/golden/')):
            fails.append(f'{rel}: a video outside studio/reference-films/ and fixtures/golden/ is committed')
        try:
            if f.stat().st_size > 8 * 1024 * 1024:
                fails.append(f'{rel}: {f.stat().st_size / 1e6:.1f} MB is over the 8 MB file cap')
        except OSError:
            pass
    # 6. no secret in a file, and no speed change in the pipeline
    for f in files:
        rel = f.relative_to(ROOT).as_posix()
        if any(part in SKIP_SECRET_SCAN for part in f.parts):
            continue
        if rel.endswith(('.ttf', '.wav', '.mp4', '.png', '.jpg', '.jpeg', '.pdf')):
            continue
        try:
            text = f.read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        for pat, what in SECRET_PATTERNS:
            if pat.search(text):
                fails.append(f'{rel}: {what} in the file')
        if rel in ('make_video.py',) or rel.startswith('engine/'):
            for m in SPEED.finditer(text):
                fails.append(f'{rel}: a speed change ({m.group(1)}) in the render path; the voice runs at natural speed')


def main():
    fails = []
    for p in projects():
        lint_project(p, fails)
    lint_repo(fails)
    if '--json' in sys.argv:
        print(json.dumps({'ok': not fails, 'fails': fails}, ensure_ascii=False, indent=1))
    elif fails:
        print(f'LINT: {len(fails)} rule(s) broken')
        for f in fails:
            print('  ✗', f)
    else:
        print(f'lint ok: {len(projects())} project(s), {len(tracked())} tracked files, every standing rule holds')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
