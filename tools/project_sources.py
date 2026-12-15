#!/usr/bin/env python3
"""Which of a project's sources are not in this checkout?

The repo carries improvements, not films. A project's voice, its media and its renders stay out of git, so a job that
runs `projects/<name>/mk.py` or its sound generator on a fresh checkout asks for a file that was never going to be
there. The owner's rule (2026-12-14): «الـCI مينفعش يعتمد على أي حاجة في projects/* ... المشروع اللي ملفاته ناقصة
يتخطى ويتسجل skipped: missing source، مش يفشّل الـrun. العقد الوحيد اللي بيفشّل هو البايلوت.»

A project declares the sources it needs and git cannot carry in `sources.json` beside its config, and says which build
step needs each one:

    {"sources": ["voice.wav"], "needed_by": {"voice.wav": ["sound/gen.py"]}}

`needed_by` matters: a voice is needed to rebuild a mix and is not needed to rebuild `film.html` from a timing file
that is committed. A source with no `needed_by` row is needed by every step, which is the safe reading.

Nothing declared means nothing is missing: a project that builds from committed files alone is always ready. The
declaration is the project's own, so a new project says what it needs once instead of a workflow learning its name.

    python3 tools/project_sources.py projects/shopping3                   # exit 0 ready, 10 missing, 1 not a project
    python3 tools/project_sources.py projects/shopping3 --for mk.py       # only what mk.py needs
    python3 tools/project_sources.py --all                  # every project, one line each
    python3 tools/project_sources.py --current              # the current projects, one path per line, for a shell loop

--current is what a workflow loops over: an archived project is not rebuilt, and a project that is not in the repo at
all cannot be, so neither one is asked for a mix or a film.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def declared(pdir):
    """the sources this project says it needs and git does not carry"""
    path = os.path.join(pdir, "sources.json")
    if not os.path.exists(path):
        return []
    try:
        data = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        raise SystemExit("REFUSED: %s is not json (%s)" % (path, e))
    items = data.get("sources", []) if isinstance(data, dict) else data
    return [str(s) for s in items or []]


def needed_for(pdir, step):
    """the sources this project says the named build step needs: a row with no `needed_by` is needed by all of them"""
    if step is None:
        return declared(pdir)
    path = os.path.join(pdir, "sources.json")
    rows = {}
    if os.path.exists(path):
        try:
            data = json.load(open(path, encoding="utf-8"))
        except ValueError:
            data = {}
        rows = (data.get("needed_by") or {}) if isinstance(data, dict) else {}
    return [s for s in declared(pdir) if step in rows.get(s, [step])]


def missing(pdir, step=None):
    """the sources that are not here, in declaration order"""
    if not os.path.isdir(pdir):
        return ["(no such project: %s)" % pdir]
    return [s for s in needed_for(pdir, step) if not os.path.exists(os.path.join(pdir, s))]


def report(pdir, step=None):
    """0 ready, 10 missing source, 1 not a project - and it says which file, never just that something is wrong"""
    rel = os.path.relpath(pdir, ROOT) if os.path.isabs(pdir) else pdir
    if not os.path.isdir(pdir):
        print("%s: not a project directory" % rel)
        return 1
    gone = missing(pdir, step)
    if gone:
        print("%s: skipped: missing source (%s)" % (rel, ", ".join(gone)))
        return 10
    print("%s: ready for %s (%s)" % (rel, step or "every step",
                                     ", ".join(needed_for(pdir, step)) or "nothing declared, builds from committed files"))
    return 0


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 64
    if argv[0] == "--current":
        status = os.path.join(ROOT, "projects", "status.json")
        if not os.path.exists(status):
            print("projects/status.json is missing: no project declares itself current", file=sys.stderr)
            return 1
        recs = json.load(open(status, encoding="utf-8"))["projects"]
        for name in sorted(recs):
            pdir = os.path.join(ROOT, "projects", name)
            if (recs[name] or {}).get("status") == "current" and os.path.isdir(pdir):
                print("projects/" + name)
        return 0
    if argv[0] == "--all":
        worst = 0
        for pdir in sorted(glob.glob(os.path.join(ROOT, "projects", "*"))):
            if not os.path.isdir(pdir) or os.path.basename(pdir).startswith("."):
                continue
            rc = report(pdir)
            worst = max(worst, rc)
        return worst
    step = argv[argv.index("--for") + 1] if "--for" in argv else None
    projects = [a for a in argv if not a.startswith("--") and a != step]
    return max(report(p, step) for p in projects)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
