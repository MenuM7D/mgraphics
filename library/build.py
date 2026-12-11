#!/usr/bin/env python3
"""Build the component library out of an approved film.

The library is not a second style: it is the film that was approved, taken apart. Every component
here is read out of the film's own HTML (its markup, the CSS rules that actually reach that markup,
the timeline branch that animates it), so the library cannot drift from the picture that passed.

    python3 library/build.py --from projects/reel_ref_clone/film12.html --film film12

Writes, per component:

    library/components/<slug>/component.json   the contract: what it is, what triggers it, what it measured
    library/components/<slug>/markup.html      the template, exactly as the film carried it
    library/components/<slug>/style.css        the effective rules: last-wins per selector, dead rules dropped
    library/components/<slug>/timeline.js      the applyAnim branch that drives it from the voice clock

plus library/registry.json (the index a new film reads) and library/stage/base.css (frame, type, caption,
headline, rail, handle: the parts every film shares).

Why last-wins: film12.html carries five films of CSS. A selector defined in film9 and again in film12 is one
component with one final value; shipping both would ship the mistake the later film fixed.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# beat kind -> component slug. A kind that is not here is still built, under its own name, so a new
# film's new object shows up in the library instead of being dropped silently.
SLUGS = {
    "voicebar": "voice-note-bar",
    "convert": "convert-card",
    "choice": "choice-tiles",
    "chat": "chat-transcript",
    "clean": "clean-sheet",
    "stamps2": "word-timestamps",
    "strikes": "strike-rows",
    "stamps": "word-stamps",
    "checks": "checklist-rows",
    "record": "record-tile",
    "voice": "voice-card",
    "space": "space-card",
    "transcript": "transcript-lines",
    "rows": "row-list",
}
# stage classes: the parts of the frame that are not a beat
STAGE_CLASSES = {"root", "hlg", "hl", "l1", "l2", "inner", "dots", "handle", "capwrap", "pill", "accent", "kf", "on"}


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def css_rules(css):
    """(selector, decls) in document order. At-rule blocks (font-face, keyframes, media) are separated out."""
    rules, at, i = [], [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0:
            break
        sel = css[i:j].strip()
        depth, k = 1, j + 1
        while k < len(css) and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        body = css[j + 1:k - 1]
        sel = re.sub(r"/\*.*?\*/", "", sel, flags=re.S).strip()
        if not sel:
            i = k
            continue
        if sel.startswith("@"):
            at.append((sel, body.strip()))
        else:
            rules.append((sel, body.strip()))
        i = k
    return rules, at


def effective(rules):
    """last-wins per selector and property, in first-appearance order. The value that reaches the picture."""
    order, props = [], {}
    for sel, body in rules:
        sel = re.sub(r"\s+", " ", sel)
        if sel not in props:
            order.append(sel)
            props[sel] = {}
        for decl in body.split(";"):
            if ":" not in decl:
                continue
            k, v = decl.split(":", 1)
            k, v = k.strip(), v.strip()
            if k and v:
                props[sel][k] = v
    out = []
    for sel in order:
        if props[sel]:
            out.append((sel, props[sel]))
    return out


def classes_of(markup):
    return set(re.findall(r'class="([^"]*)"', markup)) and {
        c for group in re.findall(r'class="([^"]*)"', markup) for c in group.split()
    }


def selector_classes(sel):
    sel = re.sub(r"::?[a-z-]+(\([^)]*\))?", "", sel)   # drop pseudo classes and elements
    return set(re.findall(r"\.([A-Za-z0-9_-]+)", sel))


def keep(sel, allowed):
    """A rule belongs to a component when every class it names lives in that component's markup."""
    cs = selector_classes(sel)
    return bool(cs) and cs <= allowed


def js_branch(js, kind):
    """The applyAnim branch for one kind, brace matched, so the timeline ships with the component."""
    start = js.find('function applyAnim(')
    if start < 0:
        return ""
    m = re.search(r'if\s*\(\s*b\.kind\s*===\s*"%s"\s*\)\s*\{' % re.escape(kind), js[start:])
    if not m:
        return ""
    i = start + m.end() - 1
    depth, k = 0, i
    while k < len(js):
        if js[k] == "{":
            depth += 1
        elif js[k] == "}":
            depth -= 1
            if depth == 0:
                break
        k += 1
    return js[i:k + 1]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", default="projects/reel_ref_clone/film12.html")
    ap.add_argument("--film", default="film12")
    a = ap.parse_args(argv)

    src_path = os.path.join(ROOT, a.src)
    html = read(src_path)
    project = os.path.dirname(a.src)

    beats = json.loads(re.search(r"const BEATS = (\[.*?\]);\nconst WORDS", html, re.S).group(1))
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    script = re.search(r"<script>(.*)</script>", html, re.S).group(1)
    body = html[html.index("<body>") + 6:html.index("<script>")]
    body = re.sub(r"\s*<script>.*", "", body, flags=re.S)

    rules, at = css_rules(style)
    eff = effective(rules)

    # declared motion contracts, when the film has them: trigger and active span per beat
    decls = {}
    mpath = os.path.join(ROOT, project, "gates", "motion.json")
    if os.path.exists(mpath):
        for d in json.load(open(mpath, encoding="utf-8")).get("decls", []):
            decls.setdefault(d.get("beat"), []).append(d)

    stage_allowed = STAGE_CLASSES | classes_of(body)
    made = []

    # ---- the stage: everything that is not a beat
    stage_dir = os.path.join(HERE, "stage")
    os.makedirs(stage_dir, exist_ok=True)
    stage_css = [f"{sel} {{ {'; '.join('%s: %s' % (k, v) for k, v in props.items())}; }}"
                 for sel, props in eff if keep(sel, stage_allowed)]
    fonts = "\n".join("%s { %s }" % (sel, body_) for sel, body_ in at if sel.startswith("@font-face"))
    with open(os.path.join(stage_dir, "base.css"), "w", encoding="utf-8") as f:
        f.write("/* library/stage/base.css - generated by library/build.py from %s.\n"
                "   The frame every film shares: type, ground, headline, caption pill, rail, handle.\n"
                "   Font paths are relative to library/stage/. */\n" % a.src)
        f.write(fonts.replace('url("assets/fonts/', 'url("../assets/fonts/').replace(
            'url(assets/fonts/', 'url(../assets/fonts/'))
        f.write("\n\n" + "\n".join(stage_css) + "\n")
    with open(os.path.join(stage_dir, "stage.html"), "w", encoding="utf-8") as f:
        f.write("<!-- library/stage/stage.html - the frame, exactly as %s carries it.\n"
                "     A beat mounts into #inA / #inB; #gA/#gB carry the headline, #pill the caption. -->\n"
                % a.src)
        f.write(body.strip() + "\n")
    made.append({"slug": "stage", "kind": "stage", "rules": len(stage_css)})

    # ---- the beats
    for i, b in enumerate(beats):
        kind = b.get("kind") or "beat%d" % (i + 1)
        slug = SLUGS.get(kind, re.sub(r"[^a-z0-9]+", "-", kind.lower()).strip("-"))
        d = os.path.join(HERE, "components", slug)
        os.makedirs(d, exist_ok=True)
        markup = b["html"].strip()
        allowed = classes_of(markup)
        comp_css = [f"{sel} {{ {'; '.join('%s: %s' % (k, v) for k, v in props.items())}; }}"
                    for sel, props in eff if keep(sel, allowed)]
        with open(os.path.join(d, "markup.html"), "w", encoding="utf-8") as f:
            f.write("<!-- %s: %s, %s %.2f-%.2f s. Template only: the timeline sets the state. -->\n%s\n"
                    % (slug, kind, a.film, b["t0"], b["t1"], markup))
        with open(os.path.join(d, "style.css"), "w", encoding="utf-8") as f:
            f.write("/* %s: the rules that reach this markup in %s, last definition wins.\n"
                    "   Dead rules from earlier films are not copied. */\n" % (slug, a.src))
            f.write("\n".join(comp_css) + "\n")
        branch = js_branch(script, kind)
        with open(os.path.join(d, "timeline.js"), "w", encoding="utf-8") as f:
            f.write("// %s: the applyAnim branch from %s. b.t0 is the beat clock, b.cue the word times.\n"
                    % (slug, a.src))
            f.write(branch + "\n")

        decl = (decls.get(i) or [{}])[0]
        contract = {
            "id": slug,
            "kind": kind,
            "first_film": a.film,
            "source": "%s beat %d" % (a.src, i + 1),
            "beat": {"t0": round(b["t0"], 3), "t1": round(b["t1"], 3),
                     "dur": round(b["t1"] - b["t0"], 3)},
            "headline": b.get("hl"),
            "trigger": {"word": decl.get("trigger_name"), "at": decl.get("trigger"),
                        "selector": decl.get("selector"), "why": decl.get("why")},
            "active_end": decl.get("active_end"),
            "cue_words": b.get("cue"),
            "files": {"markup": "markup.html", "style": "style.css", "timeline": "timeline.js"},
            "measured": {"css_rules": len(comp_css), "timeline_lines": branch.count("\n") + 1},
            "gates": ["trigger_gate.py", "phrase_gate.py", "icon_gate.py"],
            "contract": "The component enters the library only after it passed the identity gates on a real film: "
                        "nothing moves before its trigger, a meter spans the phrase it belongs to, every icon is "
                        "vendored and draws. A film that reuses it must declare it in gates/motion.json.",
        }
        with open(os.path.join(d, "component.json"), "w", encoding="utf-8") as f:
            json.dump(contract, f, ensure_ascii=False, indent=2)
            f.write("\n")
        made.append({"slug": slug, "kind": kind, "rules": len(comp_css),
                     "timeline": bool(branch), "t0": round(b["t0"], 2), "t1": round(b["t1"], 2)})

    # ---- the icon set and the fonts the library carries
    icons_src = os.path.join(ROOT, project, "assets", "icons")
    icons = sorted(n[:-4] for n in os.listdir(icons_src) if n.endswith(".svg"))
    fonts_src = os.path.join(ROOT, project, "assets", "fonts")
    fonts = sorted(n for n in os.listdir(fonts_src) if n.lower().endswith((".ttf", ".otf")))

    reg = {
        "schema": 1,
        "film": a.film,
        "built_from": a.src,
        "note": "The starting set every film builds on. Read library/README.md, then take a component, "
                "never redraw one.",
        "stage": {"dir": "stage", "files": ["base.css", "stage.html"]},
        "icons": {"dir": "projects/%s/assets/icons" % os.path.basename(project), "library": "lucide",
                  "licence": "ISC", "licence_file": "LICENSE-lucide.txt", "names": icons,
                  "rule": "Icons are vendored files, never drawn. Missing one means adding and pinning another "
                          "library, not drawing."},
        "fonts": {"dir": "projects/%s/assets/fonts" % os.path.basename(project), "files": fonts},
        "components": [m for m in made if m["slug"] != "stage"],
        "gates": ["trigger_gate.py", "phrase_gate.py", "icon_gate.py"],
    }
    with open(os.path.join(HERE, "registry.json"), "w", encoding="utf-8") as f:
        json.dump(reg, f, ensure_ascii=False, indent=2)
        f.write("\n")

    print("library built from %s" % a.src)
    for m in made:
        print("  %-18s %-10s %3d rules  timeline=%s" % (m["slug"], m.get("kind", ""), m["rules"],
                                                        m.get("timeline", "n/a")))
    print("  icons: %d vendored (%s)" % (len(icons), ", ".join(icons)))
    print("  fonts: %d" % len(fonts))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
