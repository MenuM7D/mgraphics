"""The motion plan of a film: what gen.py wrote from the table, and what the gates read."""
import json
import os

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "sound", "motion_sound.json")


def table():
    return json.load(open(TABLE, encoding="utf-8"))


def plan(project=None):
    """The built plan, when there is one this code can read.

    build/motions.json is a build output: it is not in the repo, and a project that still has one on a laptop may
    have one written by an older engine - cues with no `at`, motions with no `type`. A gate that read that file
    and raised KeyError reported a crash where it owed a verdict, so a plan in a shape this code cannot read is
    answered as "no plan here" and the gate stands down with its reason.
    """
    p = os.path.join(project or _project.path(), "build", "motions.json")
    if not os.path.exists(p):
        return None
    try:
        d = json.load(open(p, encoding="utf-8"))
    except ValueError:
        return None
    if not isinstance(d, dict):
        return None
    if any("at" not in c for c in (d.get("sfx") or [])):
        return None
    if any("type" not in m and "i" not in m for m in (d.get("motions") or [])):
        return None
    return d


def declared(project=None):
    """The committed declaration, sound/cues.json, in the plan's shape - what a checkout has instead of a build."""
    p = os.path.join(project or _project.path(), "sound", "cues.json")
    if not os.path.exists(p):
        return None
    try:
        rows = json.load(open(p, encoding="utf-8"))
    except ValueError:
        return None
    rows = rows.get("cues", rows) if isinstance(rows, dict) else rows
    if not rows:
        return {"motions": [], "sfx": [], "silent": [], "declared": True}
    sfx = []
    for r in rows:
        gain = float(r.get("gain") or 0.0)
        sfx.append({"at": float(r.get("t") or 0.0), "k": r.get("kind"), "type": r.get("kind"),
                    "family": r.get("family"), "sample": r.get("sample"), "role": r.get("role"),
                    "motion": r.get("motion"), "g": gain,
                    "gain_db": (20.0 * __import__("math").log10(gain) if gain > 0 else -99.0)})
    return {"motions": [], "sfx": sfx, "silent": [], "declared": True}


def families_of(spec):
    f = spec.get("family")
    if f is None:
        return []
    return list(f) if isinstance(f, list) else [f]
