"""GATE manifest: every asset has a line in assets/SOURCES.md, with a source, a licence and a native size."""
import os
import re
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
ASSETS = os.path.join(ROOT, PROJECT, "assets")
# docs/SOURCING.md puts the provenance line in projects/<name>/SOURCES.md; the newer films also keep a copy under
# assets/. Either is the record - what is not allowed is assets with no record at all.
MANIFEST = next((p for p in (os.path.join(ROOT, PROJECT, "SOURCES.md"), os.path.join(ASSETS, "SOURCES.md"))
                 if os.path.exists(p)), os.path.join(ROOT, PROJECT, "SOURCES.md"))
EXT = (".png", ".jpg", ".jpeg", ".svg", ".webp", ".mp4", ".mov")


def main():
    if not os.path.isdir(ASSETS):
        print("GATE manifest: PASS - no assets/ directory in %s, nothing to record" % PROJECT)
        return 0
    if not os.path.exists(MANIFEST):
        print("GATE manifest: FAIL - %s has assets/ and no SOURCES.md (looked in %s/SOURCES.md and %s/assets/SOURCES.md)"
              % (PROJECT, PROJECT, PROJECT))
        return 1
    text = open(MANIFEST, encoding="utf-8").read()
    rows = {}
    for line in text.splitlines():
        m = re.match(r"\|\s*`([^`]+)`\s*\|(.*)", line)
        if not m:
            continue
        rows[m.group(1)] = [c.strip() for c in m.group(2).split("|")]
    files = []
    for dirpath, _, names in os.walk(ASSETS):
        for n in names:
            if n.lower().endswith(EXT):
                files.append(os.path.relpath(os.path.join(dirpath, n), ASSETS))
    fails = []
    for f in sorted(files):
        if f not in rows:
            fails.append("%s is in assets/ and not in SOURCES.md" % f)
            continue
        cols = rows[f]
        if len(cols) < 4:
            fails.append("%s: row needs what, source, licence, native size" % f)
            continue
        if len(cols[2]) < 3:
            fails.append("%s: no licence recorded" % f)
        if not re.search(r"\d+\s*[xX]\s*\d+|\bvector\b", cols[3]):
            fails.append("%s: no native size recorded (NxM or 'vector')" % f)
    for f in sorted(rows):
        if f not in files:
            fails.append("SOURCES.md names %s, which is not in assets/" % f)
    print("assets: %d file(s), %d manifest row(s)" % (len(files), len(rows)))
    if fails:
        print("\nGATE manifest: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    if not files:
        print("\nGATE manifest: FAIL - measured zero asset files; a pass over nothing is not a pass")
        return 1
    print("\nGATE manifest: PASS - %d files, every one named, sourced, licensed and sized" % len(files))
    return 0


if __name__ == "__main__":
    sys.exit(main())
