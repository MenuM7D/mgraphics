"""GATE assets-real: every icon or image is a real, high-quality file from outside.

Fails when: an asset used by the engine is not registered, a registered file is
missing or its measured size does not match, an asset is below the minimum
resolution for its kind, or an asset is marked as upscaled.
"""
import json
import os
import re
import sys
from PIL import Image
import _project

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PROJ_REG = os.path.join(_project.path(), "assets", "registry.json")
REG = _PROJ_REG if os.path.exists(_PROJ_REG) else os.path.join(HERE, "assets", "registry.json")
# paths inside a registry are relative to the directory that owns it: the project's own assets, or the repo's
REG_BASE = _project.path() if REG == _PROJ_REG else HERE
ENGINE = sorted(__import__("glob").glob(os.path.join(_project.rel(_project.path()), "scenes", "*.html")))


def used_assets():
    names = set()
    for f in ENGINE:
        p = os.path.join(HERE, f)
        if not os.path.exists(p):
            continue
        src = open(p, encoding="utf-8").read()
        for m in re.findall(r'["\']([A-Za-z0-9_\-]+\.(?:png|jpg|jpeg|webp))["\']', src):
            names.add(m)
        for m in re.findall(r'assets/([A-Za-z0-9_\-]+)\.(?:png|jpg|jpeg|webp)', src):
            names.add(m + ".png")
    return names


def unregistered(reg):
    """Rasters that exist in a project and are in no registry: an asset nobody declared is an asset nobody sourced."""
    import glob
    known = {os.path.basename(a.get("file", "")) for a in reg.get("assets", {}).values()}
    out = []
    proj_dir = _project.path()
    for f in glob.glob(os.path.join(proj_dir, "assets", "**", "*.*"), recursive=True):
        if not f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            continue
        base = os.path.basename(f)
        proj = os.path.basename(proj_dir)
        own = os.path.join(HERE, "projects", proj, "assets", "registry.json")
        if base in known:
            continue
        if os.path.exists(own):
            try:
                if base in {os.path.basename(a.get("file", "")) for a in json.load(open(own, encoding="utf-8")).get("assets", {}).values()}:
                    continue
            except Exception:
                pass
        out.append(os.path.relpath(f, HERE))
    return out


def main():
    reg = json.load(open(REG, encoding="utf-8"))
    mins = reg["min"]
    bad = []
    for f in unregistered(reg):
        bad.append("%s is a raster in the repo that no registry declares (no source, no size, no licence)" % f)
    if not reg["assets"]:
        print("assets: the root registry declares no shared raster; every project keeps its own")
    for name, a in reg["assets"].items():
        p = os.path.join(REG_BASE, a["file"])
        if not os.path.exists(p):
            bad.append("%s: file missing (%s)" % (name, a["file"]))
            continue
        w, h = Image.open(p).size
        if (w, h) != (a["w"], a["h"]):
            bad.append("%s: registry says %dx%d, file is %dx%d" % (name, a["w"], a["h"], w, h))
        need = max(mins.get(a["kind"], 128), 2 * int(a.get("display_px", 0)))
        if min(w, h) < need:
            bad.append("%s: %dx%d is below the floor of %dpx on the short side "
                       "(2x the %dpx it is drawn at)" % (name, w, h, need, a.get("display_px", 0)))
        if a.get("upscaled"):
            bad.append("%s: marked upscaled - a real source at native size is required" % name)
        if not a.get("source"):
            bad.append("%s: no source URL recorded" % name)
        if not a.get("library"):
            bad.append("%s: no source library recorded (icons must come from a named library)" % name)
    registered_files = {os.path.basename(a["file"]) for a in reg["assets"].values()}
    for f in used_assets():
        if f not in registered_files:
            bad.append("%s: used in the engine but not in assets/registry.json" % f)
    for b in bad:
        print("  FAIL " + b)
    if bad:
        print("\nGATE assets-real: FAIL - %d problem(s)" % len(bad))
        return 1
    if not reg["assets"]:
        # Zero rasters is the honest state of a designed film, and a lie for a film that shows captured pages.
        # So zero passes only when the film's own config declares no raster subject (docs/SOURCING.md).
        real = set()
        cfg = os.path.join(_project.path(), "config.json")
        if os.path.exists(cfg):
            for scene in json.load(open(cfg, encoding="utf-8")).get("scenes") or []:
                for sub in scene.get("subjects") or []:
                    if str(sub.get("kind", "")).strip().upper() in ("SCREENSHOT", "PRODUCT", "PHOTO"):
                        real.add(sub.get("name"))
        if real:
            print("GATE assets-real: FAIL - the film declares %d raster subject(s) but the registry is empty"
                  % len(real))
            return 1
        print("GATE assets-real: PASS - no raster asset in this film: every mark is a vendored SVG and every beat "
              "is designed, and the project declares no captured page")
        return 0
    print("GATE assets-real: PASS - %d registered assets, all real and above the floor, %d used in scenes"
          % (len(reg["assets"]), len(used_assets())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
