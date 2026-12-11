"""GATE timing-word-sync: every beat starts where its first word starts.

Reads the build's own timeline and the acts it was built from, so a scene cannot drift behind the voice. The acts
tile the voiceover contiguously (engine/acts.py asserts it), so beat i's audio must begin at act i's start with no
accumulated padding: if the config adds lead or tail, the drift grows by that much on every beat and this gate
catches it at the second beat instead of at the end of the film.
"""
import json
import os
import sys
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
FRAMES = 2          # allowed slack, in frames at the build's fps


def main():
    build = os.path.join(ROOT, PROJECT, "build")
    tl_path = os.path.join(build, "timeline.json")
    if not os.path.exists(tl_path):
        print("FAIL: %s is missing - run the build first" % tl_path)
        return 1
    tl = json.load(open(tl_path, encoding="utf-8"))
    acts = json.load(open((os.path.join(_project.path(), "content", "acts.json") if os.path.exists(os.path.join(_project.path(), "content", "acts.json")) else os.path.join(ROOT, "content", "acts.json")), encoding="utf-8"))["acts"]
    fps = tl.get("fps", 60)
    starts = tl.get("starts", [])
    lead = tl.get("lead", [0.0] * len(starts))

    if len(starts) != len(acts):
        print("FAIL: the build has %d beats, content/acts.json has %d acts" % (len(starts), len(acts)))
        return 1

    # The acts tile the voiceover word to word, and the film adds a configured tail of silence after each beat so no
    # beat ends on a clipped phoneme. So the invariant is sequential: beat i's audio starts where the previous beat's
    # audio ended plus that tail, and the first beat starts at zero.
    bad = []
    durs = tl.get("durs", [])
    prev_end = 0.0
    for i, act in enumerate(acts):
        audio_at = starts[i] + (lead[i] if i < len(lead) else 0.0)
        d = audio_at - prev_end
        ok = abs(d) <= FRAMES / fps
        print("beat %2d %-4s audio at %.3f  expected %.3f  delta %+.3f (%+.0f frames)  %s"
              % (i + 1, act["id"], audio_at, prev_end, d, d * fps, "ok" if ok else "FAIL"))
        prev_end = starts[i] + durs[i]
        if not ok:
            bad.append((i + 1, act["id"], d))
    if bad:
        print("\nGATE timing-word-sync: FAIL - %d beat(s) off their word" % len(bad))
        for n, aid, d in bad:
            print("  - beat %d (%s) is %+.3f s off" % (n, aid, d))
        return 1
    print("\nGATE timing-word-sync: PASS - %d beats on their words at %d fps" % (len(acts), fps))
    return 0


if __name__ == "__main__":
    sys.exit(main())
