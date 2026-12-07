#!/usr/bin/env python3
"""The builder has to wire a declared chain, and nothing else proves it.

    python3 tools/test_builder.py

A chain block that no one builds renders as a still frame and every metadata check passes, so the wiring is asserted
here instead of hoped for: the composition loads chain.js, and a beat that declares a chain gets a binding appended
after its own script. Measured 2026-12-07: with the binding removed, the chain demo rendered a frozen badge
(probe motion peak 0.27, 0 of 77 frame pairs moving); with it, 4.88 and 56 of 77.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine import hfbuild  # noqa: E402

SCENE = ('<!doctype html><html><head><meta charset="utf-8"></head><body>'
         '<div id="root" data-composition-id="scene-01"></div>'
         '<script>window.__timelines = {"scene-01": gsap.timeline({paused:true})};</script></body></html>')


def main():
    fails = []
    if "js/chain.js" not in hfbuild.HEAD_LINKS:
        fails.append("HEAD_LINKS does not load js/chain.js, so HF is undefined inside a mounted composition")
    out = hfbuild.compose(SCENE, "scene-01", hfbuild.HEAD_LINKS, chain=True)
    if "HF.chain.build" not in out:
        fails.append("a composition that declares a chain got no binding: the beat would render as a still frame")
    if out.find("HF.chain.build") < out.find("data-composition-id"):
        fails.append("the binding is not appended after the beat's own script")
    if 'name = "scene-01"' not in out:
        fails.append("the binding does not address this composition's timeline")
    plain = hfbuild.compose(SCENE, "scene-02", hfbuild.HEAD_LINKS, chain=False)
    if "HF.chain.build" in plain:
        fails.append("a beat with no chain got a chain binding anyway")
    if "js/chain.js" not in plain:
        fails.append("a beat without a chain must still load chain.js, or a chain added later silently does nothing")
    if fails:
        print(f"BUILDER: {len(fails)} failure(s)")
        for f in fails:
            print("  ✗", f)
        return 1
    print("builder ok: chain.js in the head, binding appended for a declared chain, nothing for a beat without one")
    return 0


if __name__ == "__main__":
    sys.exit(main())
