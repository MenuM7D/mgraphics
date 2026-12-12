#!/usr/bin/env python3
"""Add one real asset to the project's own library, with its record, once.

The library is `library/assets/marks/` (a brand's own mark) and `library/assets/screens/` (a captured page), each file
sitting next to a `<id>.json` record: source URL, licence, capture date, sha256, and the measured size. A project then
declares `"lib": "<id>"` instead of a path, so the same mark is fetched once, measured once, and its provenance is
written once.

Owner's cap (12 Dec 2026): 2 MB per asset, marks and screens only, no video, and every file carries its record.

    python3 tools/asset_add.py --from https://upload.wikimedia.org/.../Nvidia_logo.svg \
        --name nvidia-mark --kind mark --source https://www.nvidia.com/ --licence "trademark, shown as the mark itself"
"""
import argparse
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

LIB = Path(__file__).resolve().parent.parent / "library" / "assets"
KINDS = {"mark": "marks", "screen": "screens"}
CAP = 2 * 1024 * 1024
EXT_OK = (".svg", ".png", ".jpg", ".jpeg", ".webp")


def measure(p):
    if p.suffix.lower() == ".svg":
        src = p.read_text(encoding="utf-8", errors="ignore")[:2000]
        import re
        w = re.search(r'width="([0-9.]+)', src)
        h = re.search(r'height="([0-9.]+)', src)
        vb = re.search(r'viewBox="0 0 ([0-9.]+) ([0-9.]+)', src)
        if w and h:
            return int(float(w.group(1))), int(float(h.group(1)))
        if vb:
            return int(float(vb.group(1))), int(float(vb.group(2)))
        return 0, 0
    from PIL import Image
    return Image.open(p).size


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--kind", required=True, choices=sorted(KINDS))
    ap.add_argument("--source", required=True, help="where it came from, the page a human can open")
    ap.add_argument("--licence", required=True)
    ap.add_argument("--date", required=True)
    ap.add_argument("--what", default="", help="one line: what this is and where it is allowed to appear")
    a = ap.parse_args(argv)

    folder = LIB / KINDS[a.kind]
    folder.mkdir(parents=True, exist_ok=True)
    ext = Path(a.src).suffix.lower() if not a.src.startswith("http") else Path(a.src.split("?")[0]).suffix.lower()
    if ext not in EXT_OK:
        raise SystemExit("not an image this library takes: %s (marks and screens only, no video)" % ext)
    dest = folder / (a.name + ext)
    if a.src.startswith("http"):
        with urllib.request.urlopen(a.src, timeout=30) as r:
            blob = r.read()
    else:
        blob = Path(a.src).read_bytes()
    if len(blob) > CAP:
        raise SystemExit("%s is %.1f MB, over the 2 MB cap" % (a.name, len(blob) / 1e6))
    dest.write_bytes(blob)
    w, h = measure(dest)
    rec = {"id": a.name, "kind": a.kind, "file": str(dest.relative_to(LIB)), "source": a.source,
           "licence": a.licence, "date": a.date, "what": a.what, "w": w, "h": h,
           "bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest()}
    (folder / (a.name + ".json")).write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    rows = LIB / "SOURCES.md"
    line = "- %s | %s | %s | %s | %s | %s | %s\n" % (a.name, a.kind.upper(), rec["file"], a.source, a.licence,
                                                     a.date, a.what or "")
    with open(rows, "a", encoding="utf-8") as f:
        f.write(line if rows.exists() and rows.stat().st_size else
                "# The project's own asset library\n\n- name | kind | file | source | licence | date | what\n" + line)
    print("%s: %s (%dx%d, %.1f KB, sha256 %s)" % (a.kind, a.name, w, h, len(blob) / 1e3, rec["sha256"][:12]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
