#!/usr/bin/env python3
"""Write a project's assets/registry.json from the files that are actually there.

assets_gate.py measures every registered asset against the registry: the size it claims, the floor for its kind, and
the 2x rule for the size it is drawn at. This script is what puts those numbers there, so the registry is measured
instead of hand-kept.

    python3 tools/registry.py projects/nvidia72_pre
    python3 tools/registry.py projects/nvidia72_pre --display logo=120 --source logo=https://... --library logo=Simple Icons

A project with no raster assets (a designed film, where every mark is a vendored SVG) gets an empty registry with a
note saying so. That is the honest state, not a missing file: assets_gate reads the note and the film's own
config.json before it decides whether zero is a failure.
"""
import argparse
import json
import os
import sys
from pathlib import Path

from PIL import Image

RASTER = (".png", ".jpg", ".jpeg", ".webp")
FLOOR = {"logo": 128, "icon": 96, "screenshot": 720, "photo": 720, "product": 480}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--display", action="append", default=[], help="name=px, the size it is drawn at")
    ap.add_argument("--source", action="append", default=[], help="name=url")
    ap.add_argument("--library", action="append", default=[], help="name=library")
    ap.add_argument("--kind", action="append", default=[], help="name=kind")
    a = ap.parse_args(argv)

    def pairs(rows):
        out = {}
        for r in rows:
            if "=" in r:
                k, v = r.split("=", 1)
                out[k] = v
        return out

    display, source, library, kinds = pairs(a.display), pairs(a.source), pairs(a.library), pairs(a.kind)
    pdir = Path(a.project)
    assets = {}
    for p in sorted((pdir / "assets").rglob("*")):
        if p.suffix.lower() not in RASTER or not p.is_file():
            continue
        name = p.stem
        w, h = Image.open(p).size
        kind = kinds.get(name, "screenshot" if w >= 720 else "icon")
        assets[name] = {"file": str(p.relative_to(pdir)), "w": w, "h": h, "kind": kind,
                        "display_px": int(display.get(name, 0)),
                        "source": source.get(name, ""), "library": library.get(name, ""),
                        "upscaled": False}
    reg = {"min": FLOOR, "assets": assets}
    if not assets:
        reg["note"] = ("no raster asset in this project: every mark is a vendored SVG and every beat is designed "
                       "(docs/SOURCING.md, the smart image policy)")
    (pdir / "assets").mkdir(exist_ok=True)
    out = pdir / "assets" / "registry.json"
    out.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    print("%s: %d raster asset(s) -> %s" % (pdir.name, len(assets), os.path.relpath(out, pdir)))
    for name, row in assets.items():
        missing = [k for k in ("source", "library") if not row[k]]
        if missing:
            print("  ! %s has no %s; assets_gate will refuse it" % (name, " or ".join(missing)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
