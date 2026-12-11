"""One-time migration: move every hand-typed position and font size out of the beats and into layout.json.

After it, a beat carries `/* LAYOUT:BEGIN n */ ... /* LAYOUT:END */` and nothing else that places an element;
`engine/layout.py --write` fills the block from layout.json. The proof that the move changed nothing is a pixel diff of
the same frames before and after (gates/frame_grab.mjs).

    python3 tools/migrate_layout.py projects/mesh3arf_reel_achird
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACE = {"position", "top", "left", "right", "bottom", "inset", "inset-inline-start", "inset-inline-end"}
PX = re.compile(r"^-?[\d.]+px$")
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
COMMENT = re.compile(r"/\*.*?\*/", re.S)
TAG = re.compile(r'<div\s+id="([A-Za-z0-9_-]+)"([^>]*)>')


def split_decls(body):
    out = []
    for chunk in body.split(";"):
        if ":" not in chunk:
            continue
        k, v = chunk.split(":", 1)
        out.append([k.strip(), v.strip()])
    return out


def is_placement(k, v):
    if k in PLACE:
        return True
    return k in ("width", "height") and bool(PX.match(v))


def transform_css(css):
    comments = []

    def stash(m):
        comments.append(m.group(0))
        return "\x00%d\x00" % (len(comments) - 1)

    text = COMMENT.sub(stash, css)
    rects, types, kept = [], {}, []

    def repl(m):
        sel, body = m.group(1).strip(), m.group(2)
        keep, place, size = [], [], None
        for k, v in split_decls(body):
            if is_placement(k, v):
                place.append([k, v])
            elif k == "font-size" and PX.match(v):
                size = v
            else:
                keep.append([k, v])
        if place:
            rects.append({"sel": sel, "decls": place})
        if size:
            types[sel] = size
        if keep:
            kept.append("%s { %s }" % (sel, "; ".join("%s: %s" % (k, v) for k, v in keep)))
        return ""

    text = RULE.sub(repl, text)
    rest = text.strip()
    out = "\n  ".join(kept)
    if rest:
        out += "\n  " + rest
    for i, c in enumerate(comments):
        out = out.replace("\x00%d\x00" % i, c)
    return out, rects, types


def transform_inline(body_html):
    """Placement inside a tag's style attribute becomes a rule for that tag's own id."""
    rects = []

    def repl(m):
        eid, attrs = m.group(1), m.group(2)
        sm = re.search(r'style="([^"]*)"', attrs)
        if not sm:
            return m.group(0)
        decls = split_decls(sm.group(1))
        place = [[k, v] for k, v in decls if is_placement(k, v)]
        rest = [[k, v] for k, v in decls if not is_placement(k, v)]
        if not place:
            return m.group(0)
        rects.append({"sel": "#" + eid, "decls": place})
        attrs2 = attrs[:sm.start()] + (('style="%s"' % ";".join("%s:%s" % (k, v) for k, v in rest))
                                       if rest else "") + attrs[sm.end():]
        attrs2 = re.sub(r'\s+>', '>', attrs2)
        return '<div id="%s"%s>' % (eid, attrs2.rstrip())

    return TAG.sub(repl, body_html), rects


def main(project):
    pdir = (ROOT / project) if not Path(project).is_absolute() else Path(project)
    lay_path = pdir / "layout.json"
    lay = json.loads(lay_path.read_text(encoding="utf-8"))
    lay.setdefault("beats", {})
    for n in range(2, 17):
        comp = "scenes/scene-%02d.html" % n
        p = pdir / comp
        html = p.read_text(encoding="utf-8")
        a = html.index("<style>") + len("<style>")
        b = html.index("</style>")
        css, rects, types = transform_css(html[a:b])
        tail, inline_rects = transform_inline(html[b:])
        rects = rects + inline_rects
        beat = lay["beats"].setdefault(str(n), {"comp": comp})
        beat["rects"] = rects
        beat["type"] = types
        beat.pop("place", None)
        beat.pop("type_roles", None)
        markers = "\n  /* LAYOUT:BEGIN beat %d */\n  /* LAYOUT:END */\n" % n
        p.write_text(html[:a] + markers + css + "\n" + tail, encoding="utf-8")
        print("beat %-2d  %2d rect(s), %d size(s)" % (n, len(rects), len(types)))
    lay_path.write_text(json.dumps(lay, ensure_ascii=False, indent=2), encoding="utf-8")
    print("wrote", lay_path)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "projects/mesh3arf_reel_achird")


# ---------------------------------------------------------------- the generator
GEN_LIT = re.compile(r'(BASE = """|css=""")(.*?)(""")', re.S)
CALL = re.compile(r'surface\(("[A-Za-z0-9_-]+"), ("[^"]+"), -?\d+, -?\d+, -?\d+, -?\d+(, "[^"]*")?\)')
SURF_DEF = re.compile(r'def surface\(eid, src, left, top, w, h, extra=""\):.*?\n\n\n', re.S)
NEW_DEF = '''def surface(eid, src, extra=""):
    """A real capture, cropped by its own box. cover keeps the pixels honest: we never stretch, we crop.

    No geometry here: the box comes from layout.json, through the beat's LAYOUT block."""
    return ('    <div id="%s" class="clip" data-start="0" data-duration="{{DUR}}" style="overflow:hidden;%s">'
            '<img src="assets/%s" alt="" style="width:100%%;height:100%%;object-fit:cover;object-position:50%% 0%%;display:block">'
            '</div>' % (eid, extra, src))


'''


def migrate_generator(project):
    """gen_v3.py stops holding placements: the literals move to layout.json, the generator emits LAYOUT markers."""
    pdir = (ROOT / project) if not Path(project).is_absolute() else Path(project)
    src = (pdir / "gen_v3.py").read_text(encoding="utf-8")
    moved = [0, 0]

    def lit(m):
        head, body, tail = m.group(1), m.group(2), m.group(3)
        new, rects, types = transform_css(body)
        moved[0] += len(rects)
        moved[1] += len(types)
        return head + new + tail

    src2 = GEN_LIT.sub(lit, src)
    src2 = CALL.sub(lambda m: 'surface(%s, %s%s)' % (m.group(1), m.group(2), m.group(3) or ""), src2)
    src2, ndef = SURF_DEF.subn(NEW_DEF, src2)
    src2 = src2.replace('{css}\n</style>', '{css}\n{lay}\n</style>')
    src2 = src2.replace('html = DOC.format(css=BASE + b["css"], n=n, body=b["body"], timeline=tlsrc)',
                        'html = DOC.format(css=BASE + b["css"], n=n, body=b["body"], timeline=tlsrc,\n'
                        '                          lay="/* LAYOUT:BEGIN beat %d */\\n  /* LAYOUT:END */" % n)')
    src2 = src2.replace('        print("wrote scene-%02d.html  dur %.2f" % (n, tl["durs"][n - 1]))',
                        '        print("wrote scene-%02d.html  dur %.2f" % (n, tl["durs"][n - 1]))\n'
                        '    from engine import layout as _layout\n'
                        '    _layout.write(str(HERE))')
    (pdir / "gen_v3.py").write_text(src2, encoding="utf-8")
    print("gen_v3.py: %d literal block(s) stripped (%d rects, %d sizes), surface() def %d"
          % (len(GEN_LIT.findall(src)), moved[0], moved[1], ndef))
