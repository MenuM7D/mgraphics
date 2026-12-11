"""Which project a gate measures.

Every gate takes one project directory: the first bare argument, else $MG_PROJECT, else the fixture that ships with
the repo. The fixture exists so CI always has a real subject to measure - a two-beat sample with its own assets, its
own approved strings and its own declared inversion. Locally we point the same gates at the live film:

    python3 gates/run_all.py --project projects/mesh3arf_reel_achird
    MG_PROJECT=projects/mesh3arf_reel_achird python3 gates/keyword_gate.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT = "fixtures/two_beats"


def path(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    for i, a in enumerate(argv):
        if a == "--project" and i + 1 < len(argv):
            return _abs(argv[i + 1])
        if a.startswith("--project="):
            return _abs(a.split("=", 1)[1])
    for a in argv:
        if not a.startswith("-") and os.path.isdir(os.path.join(ROOT, a)):
            return _abs(a)
    env = os.environ.get("MG_PROJECT")
    if env:
        return _abs(env)
    return _abs(DEFAULT)


def _abs(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def rel(p):
    return os.path.relpath(p, ROOT)


def strip_project(argv):
    """argv without the project selector, so a gate's own flags survive."""
    out = []
    skip = False
    for i, a in enumerate(argv):
        if skip:
            skip = False
            continue
        if a == "--project":
            skip = True
            continue
        if a.startswith("--project="):
            continue
        out.append(a)
    return out
