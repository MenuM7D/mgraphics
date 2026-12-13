"""GATE palette: the film's sound palette is its own, it reproduces from its seed, and it is not the last film's.

The defect this exists for: every film drew from the same table with the same voices, so two films sounded like one
library used twice. The owner, 2026-12-12: each film gets its own sound.

What it holds:
  * `sound/palette.json` exists and is what `engine/palette.py` builds from the film's own slug and version - the
    fingerprint has to come out identical, or the palette is not reproducible and "the same film" is not the same sound;
  * every family holds at least six variants (a film repeats a family a lot; six is the floor the design sets);
  * the processing numbers are inside the archetype bounds, not invented per film;
  * no film in the last five shares more than 30% of its samples with this one (mean Jaccard per family).

    python3 gates/palette_gate.py --project projects/chat_apps
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from engine import palette as palmod     # noqa: E402

MIN_POOL = 6


def main():
    project = _project.path()
    path = os.path.join(project, "sound", "palette.json")
    if not os.path.exists(path):
        print("FAIL palette: %s has no sound/palette.json - the film has no palette of its own"
              % _project.rel(project))
        return 1
    pal = json.load(open(path, encoding="utf-8"))
    bad = []

    # 1. reproducible: the generator, run again, has to produce this exact palette
    slug = pal.get("film") or os.path.basename(os.path.normpath(project))
    rebuilt = palmod.rebuild(slug, pal.get("seed"), int(pal.get("version", palmod.VERSION)))
    if rebuilt["fingerprint"] != pal.get("fingerprint"):
        bad.append("re-running engine/palette.py for %r gives %s, the film declares %s - the palette does not "
                   "reproduce from its seed" % (slug, rebuilt["fingerprint"][:12], str(pal.get("fingerprint"))[:12]))

    # 2. a pool big enough to carry the film without repeating itself
    fams = sorted(palmod.families())
    for f in fams:
        pool = pal.get("pools", {}).get(f) or []
        if len(pool) < MIN_POOL:
            bad.append("family %s has %d variant(s), the floor is %d" % (f, len(pool), MIN_POOL))
        if len(set(pool)) != len(pool):
            bad.append("family %s names the same variant twice" % f)

    # 3. the processing is inside the bounds the archetypes declare
    bounds = palmod.archetypes()["bounds"]
    proc = pal.get("processing") or {}
    for key in ("pitch_st", "eq_tilt_db", "reverb_db", "sat_drive_db", "trim_db"):
        lo, hi = bounds[key]
        v = float(proc.get(key, 0.0))
        if not (lo - 1e-6 <= v <= hi + 1e-6):
            bad.append("%s = %s is outside %s..%s" % (key, v, lo, hi))
    if proc.get("room") not in bounds["room"]:
        bad.append("room = %r is not one of %s" % (proc.get("room"), bounds["room"]))
    if pal.get("archetype") not in palmod.archetypes()["archetypes"]:
        bad.append("archetype %r is not one of the four" % pal.get("archetype"))

    # 4. not the last five films
    hist = [h for h in palmod.history() if h.get("film") != slug and h.get("pools")][:palmod.HISTORY_DEPTH]
    worst, who = 0.0, None
    for h in hist:
        s = palmod.similarity(pal, h)
        if s > worst:
            worst, who = s, h.get("film")
    print("palette: %s, seed %s, archetype %s, %d families x %d variants"
          % (slug, str(pal.get("seed"))[:12], pal.get("archetype"), len(fams),
             min(len(pal.get("pools", {}).get(f) or []) for f in fams)))
    print("palette: worst similarity to the last %d films %.1f%%%s (allowed %.0f%%)"
          % (len(hist), worst * 100, (" (%s)" % who) if who else "", palmod.MAX_SIMILARITY * 100))
    if hist and worst > palmod.MAX_SIMILARITY + 1e-9:
        bad.append("the palette shares %.1f%% of its samples with %s; the ceiling is %.0f%%"
                   % (worst * 100, who, palmod.MAX_SIMILARITY * 100))
    if bad:
        print("\nFAIL palette: %d problem(s)" % len(bad))
        for b in bad[:10]:
            print("  - " + b)
        return 1
    print("\nPASS palette: reproducible from its seed, in bounds, and not the last film's")
    return 0


if __name__ == "__main__":
    sys.exit(main())
