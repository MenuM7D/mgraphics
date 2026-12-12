"""GATE keyword: exactly one accent run in each beat's text - the eye needs one focal word, never zero, never two."""
import json
import os
import re
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
SCENES = os.path.join(ROOT, PROJECT, "scenes")
ACCENT = "#DE764F"


def _declared_film():
    p = os.path.join(ROOT, PROJECT, "gates", "motion.json")
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8")).get("film") or "film.html"
        except Exception:
            pass
    return "film.html"


def main():
    fails = []
    beats = 0
    print("beat  accent runs  where")
    for name in sorted(os.listdir(SCENES)):
        if not re.match(r"(?:scene-\d+|beat_\d+)\.html$", name):
            continue
        beat = int(re.search(r"(\d+)", name).group(1))
        beats += 1
        src = open(os.path.join(SCENES, name), encoding="utf-8").read()
        body = src.split("<body>")[-1].split("<script>")[0]
        if "accent" not in body:
            # the mk.py path keeps the headline in the film's BEATS, not in the beat page: read the line where it lives
            film = os.path.join(ROOT, PROJECT, _declared_film())
            if os.path.exists(film):
                fsrc = open(film, encoding="utf-8").read()
                i = fsrc.index("const BEATS = ")
                beats_json = json.loads(fsrc[i + len("const BEATS = "):fsrc.index(";\nconst WORDS", i)])
                if beat - 1 < len(beats_json):
                    body = " ".join(beats_json[beat - 1].get("hl") or [])
        runs = [m.group(1).strip() for m in re.finditer(r'class="[^"]*\baccent\b[^"]*"[^>]*>([^<]{1,60})', body)]
        runs += ["inline"] * len(re.findall(r"color:\s*%s" % ACCENT, body, re.I))
        print("%3d   %d           %s" % (beat, len(runs), ", ".join(runs[:3]) or "-"))
        if not runs:
            fails.append("beat %d: no accent keyword - the line has no focal word" % beat)
        elif len(runs) > 1:
            fails.append("beat %d: %d accent runs (%s) - the eye needs one" % (beat, len(runs), ", ".join(runs)))
    if fails:
        print("\nGATE keyword: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    if beats == 0:
        print("\nGATE keyword: FAIL - measured zero beats; a pass over nothing is not a pass")
        return 1
    print("\nGATE keyword: PASS - %d beats measured, each with exactly one accent keyword" % beats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
