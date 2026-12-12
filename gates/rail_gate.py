"""GATE rail: the progress device is in every beat, visible, and its printed index matches the beat number."""
import os
import re
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
SCENES = os.path.join(ROOT, PROJECT, "scenes")


def main():
    fails = []
    beats = 0
    print("beat  rail  index printed  visible")
    for name in sorted(os.listdir(SCENES)):
        if not re.match(r"(?:scene-\d+|beat_\d+)\.html$", name):
            continue
        beats += 1
        beat = int(re.search(r"(\d+)", name).group(1))
        src = open(os.path.join(SCENES, name), encoding="utf-8").read()
        has = 'id="chapter"' in src
        m = re.search(r'class="chapter-num"[^>]*>([^<]*)<', src)
        printed = m.group(1).strip() if m else ""
        idx = re.search(r"(\d+)\s*/", printed)
        visible = re.search(r"#chapter\s*\{[^}]*opacity:\s*1", src) is not None
        print("%3d   %-5s %-14s %s" % (beat, "yes" if has else "no", printed or "-", "yes" if visible else "no"))
        if not has:
            fails.append("beat %d: no rail - the viewer has no position" % beat)
            continue
        if not idx:
            fails.append("beat %d: the rail prints no index (%r)" % (beat, printed))
        elif int(idx.group(1)) != beat:
            fails.append("beat %d: the rail prints %s, the beat is %d" % (beat, idx.group(1), beat))
        if not visible:
            fails.append("beat %d: the rail is in the page but not visible" % beat)
    if fails:
        print("\nGATE rail: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    if beats == 0:
        print("\nGATE rail: FAIL - measured zero beats; a pass over nothing is not a pass")
        return 1
    print("\nGATE rail: PASS - %d beats measured, rail present, visible and correctly numbered" % beats)
    return 0


if __name__ == "__main__":
    sys.exit(main())
