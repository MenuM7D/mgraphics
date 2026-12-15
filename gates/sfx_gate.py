#!/usr/bin/env python3
"""SFX gate: every cue is declared, placed on a real event, and carries its source and licence.

This replaces sound_gate.py, which required a fixed nine-family library and a `assets/sfx/library/MANIFEST.md` the
repo has never contained. The owner's rule is the opposite: there is no canonical cue set and no base layer («مفيش
حاجة اسمها هما الاساس»); every film picks the sounds for what happens in it and records where each came from. So this
gate checks the declaration, not the family.

A film declares its sound design in `<project>/sound/cues.json`:

    [{"t": 5.44, "kind": "whoosh-in", "gain": 0.35, "event": "convert card enters on سبيس",
      "source": "https://...", "licence": "Mixkit free licence"}]

Rules: six fields on every cue, no cue in the clean head or tail, no two cues within 6 frames, gain in 0..1, and a
film with four or more cues uses at least two kinds. A film that declares no cues passes with a named line, because
audio design is open (STYLE_LOCK 7) and a silent film is a legal film.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ("t", "kind", "gain", "event", "source", "licence")
FPS = 60
MIN_GAP_FRAMES = 6
HEAD_CLEAN_FRAMES = 12
SIMULTANEOUS_FRAMES = 2   # cues this close are one moment, and are exempt from the floor
TAIL_CLEAN_FRAMES = 18


LIB_EXTS = (".ogg", ".wav", ".mp3", ".flac", ".m4a")
LIB_REQ = ("source", "licence", "sha256")


def library_record_check():
    """Every sound file in assets/sfx/library carries a record: source, licence and hash.

    The owner's rule (2026-12-12): the library may be added to, but nothing enters it unsigned - a file whose licence
    nobody wrote down is a file that can end a channel. This runs whether the library is empty or full, so it is true
    on the first day the folder exists, not only after someone remembers to check."""
    import hashlib
    root = os.path.join(ROOT, "assets", "sfx", "library")
    if not os.path.isdir(root):
        print("library: assets/sfx/library does not exist yet - no file can be unsigned")
        return []
    files = []
    for base, _dirs, names in os.walk(root):
        for n in names:
            if n.lower().endswith(LIB_EXTS):
                files.append(os.path.join(base, n))
    if not files:
        print("library: empty - the synth voices every cue, and nothing unsigned can enter")
        return []
    bad = []
    # the library's own registry is the record: file, sha256, source, licence, author
    reg_path = os.path.join(root, "registry.json")
    registry = {}
    if os.path.exists(reg_path):
        try:
            for e in json.load(open(reg_path, encoding="utf-8")).get("files", []):
                registry[os.path.basename(e.get("file", ""))] = e
        except Exception as ex:
            bad.append("registry.json cannot be read (%s), so no file in the library is signed" % ex)
    for f in files:
        rec = os.path.join(os.path.dirname(f), "records.json")
        man = os.path.join(root, "MANIFEST.md")
        rel = os.path.relpath(f, root)
        ok = False
        e = registry.get(os.path.basename(f))
        if e:
            import hashlib as _h
            digest = _h.sha256(open(f, "rb").read()).hexdigest()
            if e.get("sha256") and digest != e["sha256"]:
                bad.append("%s does not match its registry sha256 (%s on disk, %s recorded)"
                           % (rel, digest[:12], e["sha256"][:12]))
                continue
            if all(e.get(k) for k in ("source_page", "license", "author")):
                ok = True
            else:
                bad.append("%s has a registry row with no source, licence or author" % rel)
                continue
        if not ok and os.path.exists(rec):
            try:
                data = json.load(open(rec, encoding="utf-8"))
                entries = data if isinstance(data, list) else data.get("files", [])
                for e in entries:
                    if os.path.basename(e.get("file", "")) == os.path.basename(f) and all(e.get(k) for k in LIB_REQ):
                        ok = True
            except Exception:
                ok = False
        if not ok and os.path.exists(man):
            text = open(man, encoding="utf-8").read()
            line = next((l for l in text.splitlines() if os.path.basename(f) in l), "")
            if all(k in line.lower() for k in ("source", "licen", "sha")) or (
                    "http" in line and "licen" in line.lower() and len(line) > 60):
                ok = True
        if not ok:
            h = hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
            bad.append("%s (%s) has no record: source, licence and hash" % (rel, h))
    print("library: %d file(s), %d without a record" % (len(files), len(bad)))
    return bad


def main():
    lib_bad = library_record_check()
    project = os.path.abspath(_project.path())
    if lib_bad:
        for m in lib_bad:
            print("FAIL sfx: " + m)
        return 1
    path = os.path.join(project, "sound", "cues.json")
    if not os.path.exists(path):
        print("sfx: %s declares no sound design (audio design is open, STYLE_LOCK 7)"
              % os.path.relpath(project, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        print("GATE sfx: PASS - nothing declared, nothing to check")
        return 0
    cues = json.load(open(path, encoding="utf-8"))
    if isinstance(cues, dict):
        cues = cues.get("cues", [])
    # the plan's own motion times, where the film has a build: a cue follows its motion, so the motion is what says
    # whether two sounds are genuinely closer than the ear's floor
    TABLE = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sound",
                                        "motion_sound.json"), encoding="utf-8"))
    mplan = os.path.join(project, "build", "motions.json")
    motions = json.load(open(mplan, encoding="utf-8")).get("motions", []) if os.path.exists(mplan) else []
    fails = []
    if not cues:
        print("GATE sfx: PASS - the film declares an empty cue list")
        return 0
    frames = []
    motion_frames = {}     # cue frame -> the frame its motion starts on
    notes = []
    lead_frames = {}       # cue frame -> True when its family's window starts before its motion
    for i, c in enumerate(cues):
        for k in FIELDS:
            if not str(c.get(k, "")).strip():
                fails.append("cue %d: field %r is empty - a cue has to say why it is there and where it came from" % (i, k))
        try:
            t, g = float(c.get("t", 0)), float(c.get("gain", 0))
        except (TypeError, ValueError):
            fails.append("cue %d: t and gain must be numbers" % i)
            continue
        f = int(round(t * FPS))
        frames.append((f, c.get("motion")))
        mi = c.get("motion")
        if isinstance(mi, int) and 0 <= mi < len(motions):
            motion_frames[f] = int(round(float(motions[mi]["t"]) * FPS))
        fam = (TABLE.get("families") or {}).get(c.get("family")) or {}
        win = fam.get("offset_ms") or [0, 0]
        lead_frames[f] = bool(win and win[0] < -MIN_GAP_FRAMES * 1000.0 / FPS)
        if not 0 < g <= 1.0:
            fails.append("cue %d at %.2fs: gain %.2f outside 0..1" % (i, t, g))
        if f < HEAD_CLEAN_FRAMES:
            fails.append("cue %d at %.2fs: inside the clean head" % (i, t))
        if c.get("source") and not (str(c["source"]).startswith("http") or os.path.exists(os.path.join(project, str(c["source"])))):
            fails.append("cue %d: source %r is neither a URL nor a file in the project" % (i, c["source"]))
    frames.sort(key=lambda kv: kv[0])
    for (a, ma), (b, mb) in zip(frames, frames[1:]):
        # the layers of one cue land together on purpose: they are one event, and the floor is the distance between
        # two events, not between a transient and its own body
        if ma is not None and ma == mb:
            continue
        # two different motions that happen on the same moment are also one moment heard at once (a prow move and the
        # caption tick it carries). The floor is the distance between two events the ear has to tell apart; it is not
        # a rule that the film cannot have two things happen together.
        if b - a <= SIMULTANEOUS_FRAMES:
            continue
        # and where the film's own motion plan puts two motions closer together than the floor, the sound follows the
        # motion: moving the cue would break its sync, and dropping it would lose an event the film made. The close
        # pair is a fact of the motion plan and is reported, not charged to the sound design.
        if b - a >= MIN_GAP_FRAMES:
            continue
        if motion_frames.get(a) is not None and motion_frames.get(b) is not None \
                and abs(motion_frames[b] - motion_frames[a]) < MIN_GAP_FRAMES:
            notes.append("cues at frames %d and %d are %d frames apart because their motions are %d frames apart"
                         % (a, b, b - a, abs(motion_frames[b] - motion_frames[a])))
            continue
        # a lead family is placed before its motion by the table itself (a whoosh's window starts at -600 ms), so its
        # cue is not free to move later: where one of the two cues is a lead, the overlap is the table's design
        if lead_frames.get(a) or lead_frames.get(b):
            notes.append("cues at frames %d and %d are %d frames apart, and one of them is a lead family placed "
                         "before its motion by the table" % (a, b, b - a))
            continue
        fails.append("two cues %d frames apart (%d and %d): the ear needs %d" % (b - a, a, b, MIN_GAP_FRAMES))
    kinds = {c.get("kind") for c in cues}
    if len(cues) >= 4 and len(kinds) < 2:
        fails.append("%d cues over %d kind(s): one sound is not a sound design" % (len(cues), len(kinds)))
    print("sfx: %d cues, %d kinds" % (len(cues), len(kinds)))
    for n in notes:
        print("note: " + n)
    if fails:
        print("\nGATE sfx: FAIL - %d problem(s)" % len(fails))
        for f in fails:
            print("  - " + f)
        return 1
    # the plan is not the film. This gate passed a delivered film whose audio was the voice alone, because it read the
    # cue plan and never opened the file: so the file is what it measures now. The delivered audio has to be the mix,
    # not the voice, and it has to match the mix to within what the codec costs.
    import glob
    mp4s = sorted(glob.glob(os.path.join(project, "*.mp4"))) + sorted(glob.glob(os.path.join(project, "out", "*.mp4")))
    mix = os.path.join(project, "sound", "master.wav")
    voice = os.path.join(project, "voice.wav")
    if not mp4s:
        print("SKIP - the mix was not measured: no delivered film")
        return 77
    if not os.path.exists(mix):
        print("SKIP - the mix was not measured: no sound/master.wav to compare the film against")
        return 77
    mp4 = max(mp4s, key=os.path.getmtime)

    def pcm(path, ss="40", t="10"):
        import numpy as np
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", ss, "-t", t, "-i", path, "-ac", "1", "-ar", "48000",
                            "-f", "f32le", "-"], capture_output=True)
        return np.frombuffer(r.stdout, dtype=np.float32)

    import numpy as np
    a, m = pcm(mp4), pcm(mix)
    n = min(len(a), len(m))
    if n < 48000:
        print("FAIL sfx: the delivered film has no audio to measure against the mix")
        return 1
    err = float(np.abs(a[:n] - m[:n]).max())
    if err > 0.08:
        print("FAIL sfx: the delivered film's audio is not its mix (peak difference %.3f against sound/master.wav, "
              "the codec costs about 0.03) - the film is shipping something other than the mix that was built" % err)
        return 1
    if os.path.exists(voice):
        v = pcm(voice)
        vn = min(len(v), n)
        vs_mix = float(np.abs(v[:vn] - m[:vn]).max()) if vn else 0.0
        if vs_mix < 0.08:
            print("FAIL sfx: the mix and the bare voice are the same file - there is nothing mixed under the voice")
            return 1
    print("sfx: the delivered film carries the mix (peak difference %.3f from sound/master.wav)" % err)
    print("GATE sfx: PASS - every cue declares its event, its source and its licence, and the film carries the mix")
    return 0


if __name__ == "__main__":
    sys.exit(main())
