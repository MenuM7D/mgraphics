#!/usr/bin/env python3
"""Prove the library is the film, not a redrawing of it.

Three checks, all of them round trips against the film the library was built from:

  1. every selector in a component's style.css exists in that film's effective CSS with the same declarations,
  2. every component's markup and timeline branch are literally in the film's own source,
  3. every component the registry lists has its three files, and every component directory is in the registry.

Run it after `library/build.py`, and after any hand edit to a component: an edit that is not in the film is an
invention, and an invention belongs in the film first.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import build as B


def main():
    reg = json.load(open(os.path.join(HERE, "registry.json"), encoding="utf-8"))
    src = os.path.join(ROOT, reg["built_from"])
    html = open(src, encoding="utf-8").read()
    # the film carries its beats as JSON, so a template appears there with escaped quotes and on one line
    flat = re.sub(r"\s+", " ", html.replace('\\"', '"'))
    style = re.search(r"<style>(.*?)</style>", html, re.S).group(1)
    eff = dict(B.effective(B.css_rules(style)[0]))
    fails = []

    listed = {c["slug"] for c in reg["components"]}
    on_disk = {n for n in os.listdir(os.path.join(HERE, "components"))
               if os.path.isdir(os.path.join(HERE, "components", n))}
    for s in sorted(listed - on_disk):
        fails.append("registry lists %r but library/components/%s does not exist" % (s, s))
    for s in sorted(on_disk - listed):
        fails.append("library/components/%s is not in the registry - run library/build.py" % s)

    for c in reg["components"]:
        d = os.path.join(HERE, "components", c["slug"])
        for f in ("component.json", "markup.html", "style.css"):
            if not os.path.exists(os.path.join(d, f)):
                fails.append("%s: missing %s" % (c["slug"], f))
        css = open(os.path.join(d, "style.css"), encoding="utf-8").read()
        n = 0
        for sel, body in re.findall(r"(?m)^([^\s/][^{]*?)\s*\{([^}]*)\}", css):
            sel = sel.strip()
            if sel not in eff:
                fails.append("%s: selector %r is not in %s" % (c["slug"], sel, reg["built_from"]))
                continue
            for decl in body.split(";"):
                if ":" not in decl:
                    continue
                k, v = decl.split(":", 1)
                if eff[sel].get(k.strip()) != v.strip():
                    fails.append("%s: %s { %s } is %r in the library and %r in the film"
                                 % (c["slug"], sel, k.strip(), v.strip(), eff[sel].get(k.strip())))
            n += 1
        markup = "\n".join(l for l in open(os.path.join(d, "markup.html"), encoding="utf-8").read().splitlines()
                           if not l.strip().startswith("<!--"))
        if markup.strip() and re.sub(r"\s+", " ", markup).strip() not in flat:
            fails.append("%s: markup.html is not literally in the film" % c["slug"])
        tl_lines = open(os.path.join(d, "timeline.js"), encoding="utf-8").read().splitlines()
        while tl_lines and tl_lines[0].strip().startswith("//"):   # the header build.py adds
            tl_lines.pop(0)
        tl = "\n".join(tl_lines)
        if tl.strip() and re.sub(r"\s+", " ", tl).strip() not in flat:
            fails.append("%s: timeline.js is not literally in the film" % c["slug"])
        print("  %-18s %2d rules round-tripped, markup and timeline found" % (c["slug"], n))

    if fails:
        print("\nLIBRARY CHECK: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    print("\nLIBRARY CHECK: PASS - %d components, every rule, template and timeline branch is the film's own"
          % len(reg["components"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
