#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GATE absolute-path: no project may name a file by an absolute path.

wa_tg_senses' sound/gen.py read its voice from /downloads/speech-20261219-122729-91077178.wav - a path that
exists on the machine the film was built on and nowhere else. The project declared no sources, so
tools/project_sources.py called it ready, the mix step ran on a runner, and it died there with nothing to say:
the job went red under a message about the coverage step. A path is not a source declaration.

The rule the owner set (2026-12-22): a project never references a file by an absolute path. What it needs from
outside the repo it declares in sources.json and reads by a path relative to the project, or from an
environment variable the workflow sets. Then a checkout without the file says "skipped: missing source"
instead of failing, and the same code runs on a laptop and on a runner.

What is measured: the project's own code, config, script and page files, one line at a time. Comments and
docstrings are read like any other text, because the next person copies the line they find. A URL is not a
path. Generated output (build/, out/, __pycache__) is not the project's declaration and is not read.

    python3 gates/absolute_path_gate.py --project projects/wa_tg_senses
"""
import os
import re
import sys

import _project

ROOT = _project.ROOT
PROJECT = _project.rel(_project.path())
PDIR = os.path.join(ROOT, PROJECT)

READ = (".py", ".json", ".html", ".js", ".mjs", ".txt", ".sh", ".yml", ".yaml", ".cfg", ".ini")
SKIP_DIRS = {"build", "out", "__pycache__", "node_modules", ".git", "assets", "fonts", "content", "frames"}

# a filesystem path that starts at the root of some machine: /downloads, /Users/..., /home/..., C:\...
# /tmp and /var are scratch: they exist on every POSIX machine and a project may write its own log or a temp
# file there. What this refuses is a path into somebody's home, downloads, mounted volume or another machine's
# drive - a path that names a file the checkout was never going to have.
ABS = re.compile(r"""(?<![\w:/.])           # not the tail of a word, a URL scheme or a relative path
                     (?:
                        /(?:downloads|Users|home|mnt|media|opt|root|srv|private|Volumes|workspace)/[^\s"'`)<>\]]*
                      | /downloads(?=["'\s])
                      | [A-Za-z]:\\\\?[^\s"'`)<>\]]+
                     )""", re.X)


def files(pdir):
    for base, dirs, names in os.walk(pdir):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for n in names:
            if n.endswith(READ):
                yield os.path.join(base, n)


def main():
    bad = []
    read = 0
    for f in sorted(files(PDIR)):
        read += 1
        try:
            text = open(f, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if "http://" in line or "https://" in line:
                line = re.sub(r"https?://\S+", "", line)
            for m in ABS.finditer(line):
                bad.append("%s:%d names %s - a project reads its files relative to itself, or from an "
                           "environment variable, and declares what it needs in sources.json"
                           % (_project.rel(f), i, m.group(0)))
    print("read %d file(s) in %s" % (read, PROJECT))
    if bad:
        print("\nFAIL absolute-path: %d absolute path(s)" % len(bad))
        for b in bad[:20]:
            print("  - " + b)
        return 1
    print("\nPASS absolute-path: no file in %s is named by an absolute path" % PROJECT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
