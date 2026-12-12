"""The motion plan of a film: what gen.py wrote from the table, and what the gates read."""
import json
import os

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "sound", "motion_sound.json")


def table():
    return json.load(open(TABLE, encoding="utf-8"))


def plan(project=None):
    p = os.path.join(project or _project.path(), "build", "motions.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))


def families_of(spec):
    f = spec.get("family")
    if f is None:
        return []
    return list(f) if isinstance(f, list) else [f]
