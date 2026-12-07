#!/usr/bin/env python3
"""python3 tools/style_check.py [config.json]
No argument: print the last 3 rows of docs/STYLE_LOG.md. With a config: compare against the last 3 rows.
ERRORS (stop the build when cfg['enforce_style']): atmosphere name repeated in the last 3 rows; theme bg AND accent both close (colour distance) to any of the last 3 rows
(so a renamed but identical look is caught). WARNINGS: same capFont as the last row; same music style+BPM as the last row (allowed if it fits the video)."""
import sys, json, re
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
    if m: h = m.group(1); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    m = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)', s)
    return tuple(int(x) for x in m.groups()) if m else None
def dist(a, b): return sum((x - y) ** 2 for x, y in zip(a, b)) ** .5 if a and b else 999
def show():
    print('PREVIOUS VIDEOS (docs/STYLE_LOG.md): your new video must differ on every axis')
    for x in rows()[-3:]: print(' -', ' | '.join(x))
def channel_identity(cfg):
    """Owner ruling Dec 5 (relayed by main): the set IS the channel identity - the teal tiled wall and the teal
    accent are meant to be shared across videos; only the words and the edge dressing change per video. A config
    that marks identity=channel is allowed to reuse the channel palette."""
    return (cfg.get('style') or {}).get('identity') == 'channel'


def fingerprint(cfg):
    t = cfg.get('theme') or {}; return t.get('bg', ''), t.get('accent', '')
def check_concept(cfg, strict):
    """Structure checks for the bespoke-background rule (owner rule Nov 29: background is generated in code per video from the video's own idea)."""
    out = []; c = cfg.get('concept') or {}
    if not c: return ['no "concept" brief (topic, motif, keywords, bg_story): write it BEFORE designing the background (kit.concept)']
    if not c.get('topic') or 'REPLACE' in str(c.get('topic')) or 'REPLACE' in str(c.get('motif', '')): out.append('concept topic/motif is still a placeholder (REPLACE...)')
    kw = [str(k).lower() for k in c.get('keywords', [])]
    if len(kw) < 3: out.append('concept needs 3+ keywords of the motif')
    n = len(cfg.get('scenes', []))
    if n >= 3 and len(c.get('bg_story', [])) < 2: out.append('concept bg_story needs 2+ beats (background must change with the story)')
    th = cfg.get('theme') or {}; L = th.get('bglayers') or []
    if len([x for x in L if x.get('label')]) < 2: out.append('theme.bglayers needs 2+ labelled layers (kit.layer) drawn for this topic')
    labels = ' '.join(str(x.get('label', '')).lower() for x in L)
    for k in kw:
        if k not in labels: out.append(f"concept keyword '{k}' appears in no background layer label")
    # a declared STILL set is a choice, not an omission: motion is a per-video decision (owner Dec 6, "static set, the motion
    # comes from the objects"), so a written reason on background_motion mode=still satisfies this the same way "moving" does
    _bm = (cfg.get('theme') or {}).get('background_motion') or {}
    _still_ok = str(_bm.get('mode', '')).lower() == 'still' and len(str(_bm.get('why', '')).strip()) > 20
    if n >= 3 and len({round(float(x.get('t0', 0)), 1) for x in L}) < 2 and not _still_ok:
        out.append('background layers all start at the same time: it must change over the video, or declare '
                   'theme.background_motion mode=still with a written reason')
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent)); from engine import kit
        for k, a in kit.ATMOSPHERES.items():
            if th.get('bg') == a.get('bg') and th.get('accent') == a.get('accent'): out.append(f"theme is the preset atmosphere '{k}': presets are not the answer, build the background from the concept")
    except Exception: pass
    return out
def words(t):
    """Content words of a staging line: lowercase, 4+ characters, no punctuation. Short words (of, the, one) carry no pattern."""
    strip = '.,:;!?()[]{}"\'\u00ab\u00bb'
    return {w.strip(strip) for w in str(t or '').lower().split() if len(w.strip(strip)) >= 4}


def jac(a, b):
    """Share of the two staging vocabularies that is the same words (1.0 = the same pattern)."""
    A, B = words(a), words(b)
    if not A or not B: return 0.0
    return len(A & B) / len(A | B)


def check(cfg, name, warn=False):
    st = cfg.get('style') or {}; prev = [r for r in rows() if r[0] != name][-3:]
    if not st: return (['config has no "style" block (atmosphere, music_style, bpm). See projects/_starter/gen_config.py'], [])
    errs, warns = [], []
    nb, na = (rgb(x) for x in fingerprint(cfg))
    for r in prev:
        if st.get('atmosphere') and st['atmosphere'] in r[2]: errs.append(f"atmosphere '{st['atmosphere']}' already used by {r[0]}")
        if len(r) > 9 and '/' in r[9]:
            pb, pa = (rgb(x) for x in r[9].split('/')[:2])
            if dist(nb, pb) < 60 and dist(na, pa) < 90 and not channel_identity(cfg):
                errs.append(f"theme colours (bg {fingerprint(cfg)[0]}, accent {fingerprint(cfg)[1]}) look like {r[0]}'s ({r[9]})")
    # E6 staging vocabulary (Dec 7): the choreography rule that went with the character section, back with a place to live.
    # The config says in words what this video's stagings are; the last 3 STYLE_LOG rows carry theirs in column 14.
    stg = ' '.join(str(st.get('staging') or '').split())
    if cfg.get('enforce_style'):
        if len(stg.split()) < 6:
            errs.append('style.staging missing (E6: one line naming the arrangements used, the entrance animations and the '
                        'close-up beat, 6+ words; `python3 tools/scene_variety.py --vocab projects/<p>` prints the vocabulary)')
        else:
            for r in prev:
                if len(r) > 13 and r[13]:
                    j = jac(stg, r[13])
                    if j >= 0.6:
                        errs.append(f"staging vocabulary is {100 * j:.0f}% the same words as {r[0]}'s cell ({r[13][:70]}): "
                                    'the same staging pattern cannot repeat video after video (E6, docs/STYLE_LOG.md)')
    if prev:
        p = prev[-1]
        if st.get('music_style') and st['music_style'].lower() in p[7].lower() and str(st.get('bpm', '')) in p[7]: warns.append(f"music {st['music_style']}/{st.get('bpm')} same as {p[0]} (OK only if it fits this video)")
        f = (cfg.get('theme') or {}).get('capFont')
        if f and len(p) > 4 and f.split(',')[0].lower() in p[4].lower(): warns.append(f"caption font '{f.split(',')[0]}' same as {p[0]}: vary weight/size/colour or use the other font")
    # R1/R2 (owner rule Dec 2): every video is its own physical ENVIRONMENT with its own layout and camera, not a recoloured template
    if cfg.get('enforce_style'):
        for k in ('environment', 'layout_archetype', 'camera'):
            if not st.get(k): errs.append(f'style.{k} missing (R1: name the physical environment, the layout archetype and the camera language, see docs/STYLE_LOG.md "Environment rule")')
        if len(st.get('environment_props') or []) < 4: errs.append('style.environment_props needs 4+ named props that exist as backdrop layers (R2)')
        for r in prev:
            if len(r) > 12:
                if st.get('environment') and st['environment'].lower() == r[11].lower(): errs.append(f"environment '{st['environment']}' already used by {r[0]}")
                if st.get('layout_archetype') and st['layout_archetype'].lower() == r[12].lower(): errs.append(f"layout archetype '{st['layout_archetype']}' already used by {r[0]}")
        # R3 (owner rule Dec 2 18:40): environment + layout must follow the video's idea and mood, with a written one-line rationale - never random variety
        rat = str(st.get('rationale') or '').strip()
        if not rat:
            errs.append('style.rationale missing (R3: one written line tying the environment and layout to this video\'s idea and mood, see docs/STYLE_LOG.md "Environment rule")')
        else:
            nw = len(rat.split())
            if nw < 12: errs.append(f'style.rationale too short ({nw} words, need 12+: name the idea and why this environment and layout fit it)')
            idea = str(cfg.get('concept') or '') + ' ' + str(cfg.get('lead') or '')
            for sc in (cfg.get('scenes') or []):
                if isinstance(sc, dict):
                    for cap in (sc.get('caption') or []):
                        idea += ' ' + re.sub('<[^>]+>', ' ', ' '.join(str(x) for x in (cap if isinstance(cap, list) else [cap])))
            strip_p = '.,:;!?()[]{}"\'«»'
            toks = {w.strip(strip_p).lower() for w in idea.split() if len(w.strip(strip_p)) >= 4}
            rtoks = {w.strip(strip_p).lower() for w in rat.split()}
            if toks and not (toks & rtoks): warns.append("style.rationale shares no content word with the video's idea/scenes: check it really references this video, not a generic line")
    ce = check_concept(cfg, cfg.get('enforce_style'))
    (errs if cfg.get('enforce_style') else warns).extend(ce)
    return errs, warns
if __name__ == '__main__':
    if len(sys.argv) > 1:
        c = json.load(open(sys.argv[1])); e, w = check(c, c.get('name'))
        print('\n'.join(['ERROR: ' + x for x in e] + ['warning: ' + x for x in w]) or 'style ok'); print('theme bg/accent for the log row:', '/'.join(fingerprint(c))); sys.exit(1 if e else 0)
    show()
