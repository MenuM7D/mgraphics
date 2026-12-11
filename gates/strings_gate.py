"""GATE strings-approved: no on-screen Arabic string may appear that was not reviewed."""
import json, os, re, sys
import _project
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


ARABIC_RUN = re.compile(r"[\u0600-\u06FF][\u0600-\u06FF\s\u060C\u061F\u00AB\u00BB0-9.\-]*")


def current():
    """The Arabic that actually reaches the screen: tags and attributes are stripped first, so a class name can
    never be mistaken for copy, and one line of type is one string however the markup wraps it."""
    out = set()
    for f in sorted(__import__("glob").glob(os.path.join(_project.rel(_project.path()), "scenes", "*.html"))):
        src = open(os.path.join(HERE, f), encoding="utf-8").read()
        text = re.sub(r"<[^>]*>", "\n", src)
        for m in ARABIC_RUN.findall(text):
            m = " ".join(m.split()).strip(" .-")
            if len(m) > 1:
                out.add(m)
    return out


def main():
    raw = json.load(open((os.path.join(_project.path(), "content", "strings.json") if os.path.exists(os.path.join(_project.path(), "content", "strings.json")) else os.path.join(HERE, "content", "strings.json")), encoding="utf-8"))
    # Two states, because a string that ran in an experiment is not a string signed off for publishing. A film may
    # record either; the gate refuses anything in neither, and prints how many are only experimental.
    if isinstance(raw, dict):
        approved = set(raw.get("approved") or [])
        experiment = set(raw.get("experiment") or [])
        reviewed = approved | experiment
    else:
        approved, experiment, reviewed = set(raw), set(), set(raw)
    seen = current()
    new = sorted(seen - reviewed)
    print("read: %d approved, %d experiment-only, %d string(s) on screen"
          % (len(approved), len(experiment - approved), len(seen)))
    for s in new:
        print("  NEW  %s" % s)
    if new:
        print("\nGATE strings-approved: FAIL - %d unreviewed string(s)" % len(new))
        return 1
    if not seen:
        print("GATE strings-approved: FAIL - measured zero strings on screen; a pass over nothing is not a pass")
        return 1
    print("GATE strings-approved: PASS - %d approved, %d experiment-only, %d on screen, all reviewed"
          % (len(approved), len(experiment - approved), len(seen)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
