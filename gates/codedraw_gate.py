"""GATE no-coded-icons: nothing that is a real thing may be drawn with code.

Every drawing helper the engine calls must be registered in content/codedraw.json.
chrome = allowed UI furniture. asset = must be backed by a real file. Unlisted = fail.
"""
import json, os, re, sys
import _project
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    reg = json.load(open((os.path.join(_project.path(), "content", "codedraw.json") if os.path.exists(os.path.join(_project.path(), "content", "codedraw.json")) else os.path.join(HERE, "content", "codedraw.json")), encoding="utf-8"))
    called = {}
    for f in sorted(__import__("glob").glob(os.path.join(_project.rel(_project.path()), "scenes", "*.html"))):
        src = open(os.path.join(HERE, f), encoding="utf-8").read()
        for m in re.findall(r"\b([a-z_][a-z0-9_]{2,})\(", src):
            called.setdefault(m, 0)
            called[m] += 1
    helpers = {"folder_icon", "check_circle", "starburst", "panel", "claude_mark", "paste_mark"}
    bad = []
    for h in sorted(helpers & set(called)):
        e = reg.get(h)
        if e is None:
            bad.append("%s: drawn with code but not registered" % h)
        elif e["decision"] == "asset":
            a = e.get("asset")
            if not a:
                bad.append("%s: marked asset but no asset id" % h)
            else:
                rp = os.path.join(HERE, "assets", "registry.json")
                if a not in json.load(open(rp, encoding="utf-8"))["assets"]:
                    bad.append("%s: asset %r is not in the registry" % (h, a))
        print("  %-14s %-6s %s" % (h, e["decision"] if e else "?", (e or {}).get("why", "")))
    for b in bad:
        print("  FAIL " + b)
    if bad:
        print("\nGATE no-coded-icons: FAIL - %d problem(s)" % len(bad))
        return 1
    print("\nGATE no-coded-icons: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
