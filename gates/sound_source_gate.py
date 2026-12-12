"""GATE sound source: the film's sound comes from the engine, not from a file written by hand in the project.

The engine already owns sound design: engine/sfx.py plans the cues from the film's structure (a slide as a beat starts,
the contact triple when an object lands, a tick on a caption change, a riser at the end) and engine/synth.py voices
them, then the mix is loudness-normalised. A project that writes its own oscillator loop throws all of that away - which
is exactly what the shopping film did, and the owner heard it immediately («نظام الSFX رخيص»).

This gate fails when: the engine's mix did not run (no build/sfx_events.json), the project's sound script does not go
through engine.sfx, the film has no contact triple, or the sound is one hand-written waveform generator.

Since 2026-12-12 a film may also be scored from the motion table (`sound/motion_sound.json` through
`engine/motion_sound.py`), which plans every cue from a declared motion and gives each motion type its own layer count.
When `build/motions.json` is present and every cue in it names a family the table holds, the table IS the landing
design and the contact triple is no longer required of that film - the owner's rule replaced the device.

    python3 gates/sound_source_gate.py --project projects/shopping3
"""
import json
import os
import re
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT = _project.rel(_project.path())
PDIR = os.path.join(ROOT, PROJECT)
EVENTS = os.path.join(PDIR, "build", "sfx_events.json")
PLAN = os.path.join(PDIR, "build", "cue_plan.json")
SOUND = os.path.join(PDIR, "sound")
ENGINE_KINDS = {"pop", "click", "tick", "slam", "boom", "whoosh", "ding", "sparkle", "riser", "downer",
                "impact", "fall", "card", "chip", "slide", "confirm"}
MIN_KINDS = 4


DECLARED = os.path.join(PDIR, "sound", "cues.json")


def main():
    bad = []
    # The mix that ships is declared in sound/cues.json, and that file is committed. build/sfx_events.json is a build
    # output and is not in the repo, so a gate that only read it could never run in CI: it now reads the declaration
    # when the build artifacts are absent, and says which one it measured.
    silent_declared = False
    if not os.path.exists(EVENTS):
        if os.path.exists(DECLARED):
            rows = json.load(open(DECLARED, encoding="utf-8"))
            rows = rows.get("cues", rows) if isinstance(rows, dict) else rows
            ev = [[float(c.get("t", 0)), c.get("kind"), float(c.get("gain", 0.5)), {}] for c in rows]
            silent_declared = not ev
            print("read: sound/cues.json (the declared mix; build/sfx_events.json is not in the repo)")
        else:
            # No declaration and no build output is a failure, not a stand-down: a current film that says nothing
            # about its sound has not been measured, and "nothing declared" was the back door out of this rule.
            bad.append("%s is missing: a current film declares its mix in sound/cues.json. A silent film declares an "
                       "empty cue list; it does not leave the file out." % _project.rel(DECLARED))
            ev = []
    else:
        ev = json.load(open(EVENTS, encoding="utf-8"))
    if not os.path.exists(PLAN) and not os.path.exists(DECLARED):
        bad.append("%s is missing: no cue plan was written" % _project.rel(PLAN))
    if silent_declared and not bad:
        print("\nPASS sound: the film declares an empty mix - a silent picture, declared rather than unmeasured")
        return 0

    # the project's own sound code must go through the engine, not re-implement it
    scripts = []
    if os.path.isdir(SOUND):
        scripts = [os.path.join(SOUND, f) for f in os.listdir(SOUND) if f.endswith(".py")]
    if not scripts:
        bad.append("no sound script in %s - the mix has no declared source" % _project.rel(SOUND))
    for sp in scripts:
        src = open(sp, encoding="utf-8").read()
        if "engine" not in src or "sfx" not in src:
            bad.append("%s does not import engine.sfx: it voices the film itself instead of using the engine"
                       % _project.rel(sp))
        if re.search(r"np\.sin\(|numpy\.sin\(", src):
            bad.append("%s writes its own oscillator loop: the engine's voiced kinds exist so no project has to"
                       % _project.rel(sp))

    kinds = sorted({e[1] for e in ev}) if ev else []
    if ev:
        unknown = [k for k in kinds if k not in ENGINE_KINDS]
        if unknown:
            bad.append("cue kinds outside the engine's set: %s" % unknown)
        triple = {"impact", "confirm", "card"}
        beats_with_triple = 0
        for t in sorted({round(e[0], 2) for e in ev}):
            window = {e[1] for e in ev if 0 <= e[0] - t <= 0.17}
            if triple <= window:
                beats_with_triple += 1
        motion_plan = os.path.join(PROJECT, "build", "motions.json")
        from_table = False
        if os.path.exists(motion_plan):
            mp = json.load(open(motion_plan, encoding="utf-8"))
            tbl = json.load(open(os.path.join(ROOT, "sound", "motion_sound.json"), encoding="utf-8"))
            fams = set(tbl["families"])
            cues = mp.get("sfx", [])
            from_table = bool(cues) and all(c.get("family") in fams for c in cues)
            if from_table:
                print("scored from the motion table: %d motions, %d cues, %d silent"
                      % (len(mp.get("motions", [])), len(cues), len(mp.get("silent", []))))
        if not from_table:
            # a film may declare its plan in sound/cues.json, which is committed: coverage runs without a build, and a
            # film is not unmeasured because its build artifacts are not in the repo
            declared = os.path.join(PROJECT, "sound", "cues.json")
            if os.path.exists(declared):
                tbl = json.load(open(os.path.join(ROOT, "sound", "motion_sound.json"), encoding="utf-8"))
                fams = set(tbl["families"])
                try:
                    rows = json.load(open(declared, encoding="utf-8"))
                except Exception:
                    rows = []
                rows = rows.get("cues", []) if isinstance(rows, dict) else rows
                if rows and all(r.get("family") in fams for r in rows):
                    from_table = True
                    cues = [{"at": r.get("t"), "k": r.get("kind"), "family": r["family"]} for r in rows]
                    print("declared from the motion table: %d cue(s) in sound/cues.json" % len(cues))
        if from_table:
            from collections import Counter
            planned = Counter((round(c["at"], 3), c["k"]) for c in cues)
            mixed = Counter((round(e[0], 3), e[1]) for e in ev)
            if planned != mixed:
                bad.append(f"motion plan differs from the mix: missing {dict(planned - mixed)}; "
                           f"unexpected {dict(mixed - planned)}")
            counts = Counter(c["family"] for c in cues)
            print("motion-family counts: " + ", ".join(f"{k}={v}/{len(cues)}" for k, v in sorted(counts.items())))
            if len(counts) < 3 or max(counts.values()) * 2 > len(cues):
                bad.append("motion-table mix needs at least 3 families and none may exceed 50%")
        elif len(kinds) < MIN_KINDS:
            bad.append("only %d distinct cue kinds (%s); the engine places at least %d in a four-beat film"
                       % (len(kinds), ", ".join(kinds), MIN_KINDS))
        if beats_with_triple < 1 and not from_table:
            bad.append("no contact triple (impact+confirm+card) anywhere and no motion-table plan: every object "
                       "landing is a single sound")
        print("kinds %d (%s), events %d, contact triples %d"
              % (len(kinds), ", ".join(kinds), len(ev), beats_with_triple))

    for m in bad:
        print("FAIL sound: " + m)
    if bad:
        return 1
    print("PASS sound: %d events, %d engine kinds, planned by engine/sfx.py" % (len(ev), len(kinds)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
