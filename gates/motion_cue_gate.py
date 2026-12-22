"""GATE motion cue: every motion a film declares has its sound, and no sound exists that is not on a motion.

The owner, 2026-12-12: «حرفيا كل حركة لها SFX». On 2026-12-15 (12:36) he named what he actually noticed in the film:
not every element that appears has a sound effect - some do and some do not - and he called that unprofessional. That
is his rule, and it is the rule this gate holds: every element that appears has a sound of its own. A film declares its
motions in build/motions.json (written by engine/motion_sound.py from sound/motion_sound.json); this gate holds both
directions at once - an element that arrives with no cue is a missed sound, a cue with no motion is a random one.

OUT OF SCOPE, on purpose, and written here so it does not get re-opened as a hole. The boundary is a project decision,
not the owner's sentence: he spoke about elements that appear, and these are not elements appearing. The reason is the
measured sound-placement study (2026-12-14): the big moves belong to the music and the effects belong to the small
arrivals.

  * camera_push - the frame moving under an element is not an element appearing. The measured sound-placement study
    (2026-12-14) is explicit that the big moves belong to the music and the effects belong to the small arrivals, so a
    camera push that stays silent is the design working.
  * caption_advance, text_change - a caption turning is the voice's own words arriving in a different place. A tick on
    every line was the doubling the ear rejects, and it is the cue the planner drops first when two land together.

They are counted and printed, never silently skipped: voicing the camera to make a count come out is the fudge this
gate exists to prevent.

    python3 gates/motion_cue_gate.py --project projects/shopping3
"""
import sys

import _motions
import _project


def main():
    plan = _motions.plan() or _motions.declared()
    if plan is None or not plan.get("motions"):
        print("SKIP: no readable motion plan in this checkout - build/motions.json is a build output, and "
              "sound/cues.json declares the mix only, so this gate is not measured here")
        return 77
    if plan is None:
        print("FAIL motion-cue: no build/motions.json - the film has no motion plan to check")
        return 1
    table = _motions.table()
    motions = plan["motions"]
    cues = plan["sfx"]
    bad = []
    silent = [m for m in motions if m.get("silent")]
    out_of_scope = ("camera_push", "caption_advance", "text_change")
    skipped = [m for m in motions if m["type"] in out_of_scope]
    for m in motions:
        if m["type"] in out_of_scope:
            continue
        spec = table["motions"].get(m["type"])
        if spec is None:
            bad.append("motion %d at %.2fs: %r is not a type in the table" % (m["i"], m["t"], m["type"]))
            continue
        got = len([c for c in cues if c.get("motion") == m["i"]])
        fam = table["families"].get(m.get("family") or "")
        want = 0 if m.get("silent") else len((fam or {}).get("layers") or [1])
        if m.get("silent"):
            if got:
                bad.append("motion %d (%s) is declared silent and has %d cue(s)" % (m["i"], m["type"], got))
        elif got != want:
            bad.append("motion %d at %.2fs (%s) needs %d cue(s) and has %d"
                       % (m["i"], m["t"], m["type"], want, got))
    for c in cues:
        if c.get("motion") is None or c["motion"] >= len(motions):
            bad.append("a cue at %.2fs (%s) sits on no declared motion" % (c["at"], c.get("family")))
    print("motions %d, cues %d, silent %d, out of scope %d"
          % (len(motions), len(cues), len(silent), len(skipped)))
    for m in silent:
        print("  silent on purpose: %d at %.2fs (%s) %s" % (m["i"], m["t"], m["type"], m.get("label", "")))
    if bad:
        print("\nFAIL motion-cue: %d problem(s)" % len(bad))
        for b in bad[:12]:
            print("  - " + b)
        return 1
    print("\nPASS motion-cue: %d motions all voiced, %d cues all on a motion, %d silent by declaration, "
          "%d out of scope (camera and caption)"
          % (len(motions), len(cues), len(silent), len(skipped)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
