"""Preflight: run every gate that applies, and prove that every gate runs somewhere.

    python3 gates/preflight.py                          # the fixture, what CI measures first
    python3 gates/preflight.py --project projects/reel_ref_clone   # measure one real film
    python3 gates/preflight.py --coverage               # every current project + the fixture, and a table of which
                                                        # gate ran where. A gate that ran nowhere fails the run.

A gate that cannot run is not a pass: it stands down with the input it is missing, named. A gate that is not declared
in gates/needs.py is a failure - a gate that does not say what it measures cannot be trusted to have measured it. And
a gate that has never run on a real film is a failure too: green because nothing was measured is the one outcome
worse than red.
"""
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from needs import NEEDS  # noqa: E402

GATES = [
    "assets_gate.py",
    "codedraw_gate.py",
    "defects_gate.py",      # an open defect stops the build
    "encode_gate.py",       # one encode path, and it cannot write an unplayable file
    "icon_gate.py",         # every icon is vendored and draws
    "library_gate.py",      # the film builds from the library or declares what it adds
    "strings_gate.py",
    "centering_gate.py",
    "presence_gate.py",
    "subject_gate.py",
    "trigger_gate.py",      # nothing animates before its trigger
    "phrase_gate.py",       # a meter spans the phrase it belongs to
    "timing_gate.py",
    "sfx_gate.py",
    "loudness_gate.py",       # the delivered audio sits where the reference film sits
    "sound_source_gate.py",   # the sound is planned and voiced by the engine, not written by hand
    "object_gate.py",         # a beat is its own stage object, not a card with the content swapped
    "header_gate.py",         # the strip is identity, never browser chrome, and takes the film accent
    "deliverable_gate.py",    # the file that ships is the file the style promises
    "audio_format_gate.py",   # the delivered audio is 48 kHz stereo, like every other film
    "no_state_gate.py",       # a frame is a pure function of time: no timers, no randomness, no CSS transitions
    "keyword_gate.py",        # exactly one accent run per beat, measured where the line lives
    "manifest_gate.py",       # every asset has a source, a licence and a native size
    "contrast_gate.py",       # every word is readable against the colour actually behind it
    "collision_gate.py",      # a word may not sit on a box that is not its own container
    "clip_gate.py",           # nothing is cut by its container unless it is declared as a bleed
    "no_progress_gate.py",    # no bar in a film may read as a progress bar or a length indicator
    "motion_cue_gate.py",     # every declared motion has its sound, and no sound is off the table
    "cue_family_gate.py",     # the family is the one the table names for that motion type
    "cue_offset_gate.py",     # the offset is inside the table window, and the level is on the file
    "motion_rate_gate.py",    # 60 fps is measured on the frames: a 24 fps hold in a 60 fps file fails
    "palette_gate.py",          # the film's palette reproduces from its seed and is not the last film's
    "variety_gate.py",          # no sample over three cues, no family over 40%, eight seconds between repeats
    "ingest_gate.py",           # every file in the repo is signed; every external library is hashed
    "loudness_gate.py",         # the delivered file is at -14 LUFS and under -1 dBTP
    "still_frame_gate.py",      # no line of narration runs over a still frame (ceiling: the reference film)
    "sync_gate.py",             # each cue's own onset lands inside its family's window
    "visual_density_gate.py",  # the picture answers the voice as often as the approved film does, at every threshold
    "sentence_element_gate.py",  # every spoken sentence has an element that reacts on its own measured words
    "ink_gate.py",               # a frame uses enough of its scene band to read as a composition
    "word_shot_sync_gate.py",    # every caption line and declared element lands on its measured word
    "element_collision_gate.py", # no line of type sits on a card that is not its own
    "sound_gate.py",            # a narrated film ships with a bed and cues, and the mix keeps the hierarchy
    "word_sync_gate.py",        # every word on screen appears on its measured start in the take
    "rhythm_gate.py",              # the attention standard: measured against the reference's own numbers
    "cut_on_pause_gate.py",        # the attention standard: measured against the reference's own numbers
    "audio_breath_gate.py",        # the attention standard: measured against the reference's own numbers
    "audio_ceiling_gate.py",       # the attention standard: measured against the reference's own numbers
    "motion_mass_gate.py",         # the attention standard: measured against the reference's own numbers
    "entrance_choreography_gate.py", # the attention standard: measured against the reference's own numbers
    "settle_gate.py",              # the attention standard: measured against the reference's own numbers
    "safe_area_gate.py",           # the attention standard: measured against the reference's own numbers
    "text_density_gate.py",        # the attention standard: measured against the reference's own numbers
    "sfx_sync_gate.py",            # the attention standard: measured against the reference's own numbers
    "ducking_gate.py",             # the attention standard: measured against the reference's own numbers
]

FIXTURE = "fixtures/two_beats"


def pdir_of(project):
    return project if os.path.isabs(project) else os.path.join(ROOT, project)


def stage_of(gate):
    spec = NEEDS.get(gate) or {}
    return "render" if (spec.get("browser") or spec.get("stage") == "render") else "source"


def selected_gates(stage):
    if stage in (None, "", "all"):
        return list(GATES)
    if stage == "render":
        # A gate that needs a browser only on some subjects belongs to both stages: the source job runs it where it
        # reads a declaration, and this one measures the subjects it has to drive a browser for.
        return [g for g in GATES if stage_of(g) == "render" or (NEEDS.get(g) or {}).get("browser_if")]
    return [g for g in GATES if stage_of(g) == "source"]


def needs_browser(gate, pdir):
    """Does this gate drive a browser on this subject?

    A gate declared "browser_if" needs one only where that input exists: subject_gate reads a declaration on the mk.py
    path without a browser, and measures a built film through Chrome. That is what lets the source job stay
    browser-free and still run the gate on the films that declare their subjects.
    """
    spec = NEEDS.get(gate) or {}
    if spec.get("browser") or spec.get("stage") == "render":
        return True
    return any(glob.glob(os.path.join(pdir, p)) for p in spec.get("browser_if") or [])


def wrong_stage(gate, pdir, stage):
    """Why this gate does not run on this subject in this stage, or None when it does."""
    if stage not in ("source", "render"):
        return None
    wants = needs_browser(gate, pdir)
    if stage == "source" and wants:
        return "measures this subject through a browser - the render job does that"
    if stage == "render" and (NEEDS.get(gate) or {}).get("browser_if") and not wants:
        return "needs no browser for this subject - the source job measures it"
    return None


def standing_down(pdir, gate):
    """The inputs this gate needs and this project does not have. Empty list = the gate can run."""
    spec = NEEDS.get(gate)
    if spec is None:
        return ["(no declaration: add %s to gates/needs.py)" % gate]
    missing = []
    for pat in spec.get("all") or []:
        if not glob.glob(os.path.join(pdir, pat)):
            missing.append(pat)
    groups = spec.get("any") or []
    if groups:
        ok = any(all(glob.glob(os.path.join(pdir, p)) for p in grp) for grp in groups)
        if not ok:
            missing.append(" or ".join("/".join(g) for g in groups))
    return missing


# ADVISORY: the eleven gates of the attention standard run, print, and count in the coverage table, but a FAIL is not a
# failure of the build yet. The two proof films were made before the standard existed, so their numbers answer a
# question nobody asked them at the time. The owner's call (2026-12-18): stage 1 registers the measurement, stage 2
# renders a film to the standard, and the rule flips to blocking then. Nothing here is silently skipped: an advisory
# verdict is printed with its numbers and marked ADVISORY in the table, and the flip is deleting the name from this set.
ADVISORY = {
    "rhythm_gate.py",
    "cut_on_pause_gate.py",
    "audio_breath_gate.py",
    "audio_ceiling_gate.py",
    "motion_mass_gate.py",
    "entrance_choreography_gate.py",
    "settle_gate.py",
    "safe_area_gate.py",
    "text_density_gate.py",
    "sfx_sync_gate.py",
    "ducking_gate.py",
}

GATE_TIMEOUT = int(os.environ.get("MG_GATE_TIMEOUT", "240"))

# The proof film is the contract; a delivered film is a record. A gate is blocking on the golden pilot, because a gate
# that cannot pass the film it was built for is broken. On projects/* every verdict is a record, not a contract: the
# repo carries improvements, not films, so a film the owner has already accepted with measured deviations is not a
# reason to keep main red. The deviation is written down and the next render of that film answers it. The owner's rule
# (2026-12-14): «المشروع بيتسجل، البايلوت بيفشّل».


def recorded(gate, subject):
    """Is this gate's verdict on this subject a record rather than a verdict?

    Any gate, on any delivered film: the pilot is the only subject whose verdict can fail the build. `gate` is unused
    on purpose - the distinction is the subject, not the gate, and keeping the parameter means a future exception has
    one place to live."""
    return str(subject).startswith("projects/")


def run_gate(gate, project, quiet=False):
    """Run one gate in its own process group, so a gate that hangs cannot hang the build and its children die with it."""
    cmd = [sys.executable, os.path.join(HERE, gate)]
    if project:
        cmd += ["--project", project]
    p = subprocess.Popen(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        out, _ = p.communicate(timeout=GATE_TIMEOUT)
        rc = p.returncode
    except subprocess.TimeoutExpired:
        try:
            os.killpg(os.getpgid(p.pid), 9)
        except Exception:
            p.kill()
        out, _ = p.communicate()
        rc = 124
        out = (out or "") + "FAIL %s: still running after %d s - a gate that never finishes is not a pass\n" % (
            gate, GATE_TIMEOUT)
    out = out or ""
    if rc != 0 and "Traceback (most recent call last)" in out:
        last = [l for l in out.strip().splitlines() if l.strip()][-1]
        out = out.split("Traceback (most recent call last)")[0]
        out += "FAIL %s: crashed instead of naming what it was missing - %s\n" % (gate, last)
    if quiet:
        return rc, out
    sys.stdout.write(out)
    return rc


def rhythm_report(subj, pdir):
    """Print the reference table for a subject's film.

    The same measurements the gates make, side by side with the baseline the reference film gave us, so a number can be
    read next to what it is being compared to instead of only as a verdict. Cheap: film_probe caches per film, and the
    gates in this run have already measured it.
    """
    cands = sorted(glob.glob(os.path.join(pdir, "*.mp4"))) or sorted(glob.glob(os.path.join(pdir, "out", "*.mp4")))
    if not cands:
        return
    film = max(cands, key=os.path.getmtime)
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "rhythm_report.py"), film],
                       capture_output=True, text=True)
    print("\n# rhythm report: %s" % subj)
    print((r.stdout or r.stderr).rstrip())


def statuses():
    p = os.path.join(ROOT, "projects", "status.json")
    if not os.path.exists(p):
        print("FAIL: projects/status.json is missing - every project declares current or archived with a reason")
        sys.exit(1)
    return json.load(open(p, encoding="utf-8"))["projects"]


def current_projects():
    st = statuses()
    out = []
    for name in sorted(os.listdir(os.path.join(ROOT, "projects"))):
        d = os.path.join(ROOT, "projects", name)
        if not os.path.isdir(d) or name.startswith("."):
            continue
        rec = st.get(name)
        if rec is None:
            print("FAIL: projects/%s has no entry in projects/status.json (current, or archived with a reason)" % name)
            sys.exit(1)
        if rec.get("status") == "archived":
            print("archived: %-18s %s" % (name, rec.get("reason", "(no reason given)")))
            continue
        if rec.get("status") != "current":
            print("FAIL: projects/%s has status %r, which is neither current nor archived" % (name, rec.get("status")))
            sys.exit(1)
        out.append("projects/" + name)
    return out


# Fixtures that are subjects of a coverage run, with the stage each one belongs to. A fixture listed with a stage is
# invisible to the other stage: the golden pilot is a film built to be MEASURED, so it has no header, no strings and
# no accent by design, and letting the source stage see it would fail it for not being a film it was never meant to be.
FIXTURE_SUBJECTS = [
    (FIXTURE, None),                       # the two-beat build fixture: every source gate, both stages
    ("fixtures/captioned", None),          # captions and a measured take, so word_sync_gate runs somewhere
    ("fixtures/golden", None),             # a real encoded film, so deliverable_gate measures a real file
    ("fixtures/golden_pilot", "render"),   # the proof film for the gates that score the delivered picture
    ("fixtures/soundcheck", "render"),     # a second delivered film: engine sound, a real palette, the real master
                                           # chain, built by fixtures/soundcheck/make_soundcheck.py before this run
    # the motion-sound fixture: build/motions.json, the per-cue stems, mix-events.json and mix.wav, built by
    # fixtures/motion_sound/make_mix.py before this run. Those files are build output and are never committed, so
    # without this subject motion_cue, cue_family and cue_offset had nothing to measure on a checkout at all.
    ("fixtures/motion_sound", "source"),
]


# Documented stand-downs: a gate that cannot hold a subject for a reason we can name, listed here instead of being
# quietly skipped or forced to pass. A stand-down is not a pass and not a failure; it is printed in the table and
# repeated in the summary, and the gate still has to run somewhere else or the coverage run fails for it.
# The reason for each row lives in docs/GATE_GAPS.md, which is the file a person reads.
STANDDOWN = {
    ("ink_gate.py", "fixtures/golden"):
        "a 1.5 s encoded fixture: too thin to carry reference-grade ink (0.052 of the scene band at 0.50 s, floor 0.090)",
    ("audio_format_gate.py", "fixtures/golden"):
        "the reference master as the reference keeps it: 24 kHz mono, 1.5 s. It is the film the style is measured "
        "against, not a delivery, and re-encoding it would move the numbers every other gate compares to. The "
        "delivery format is proved on the golden pilot, which ships 48 kHz stereo like every film since 2026-12-18",
    ("ink_gate.py", "fixtures/soundcheck"):
        "a 4.5 s soundcheck built for loudness: it carries no composition to measure ink on",
}


def coverage_subjects(stage):
    out = []
    for subj, only in FIXTURE_SUBJECTS:
        if not os.path.isdir(os.path.join(ROOT, subj)):
            continue
        if only and only != stage:
            continue
        out.append(subj)
    return out


def main():
    argv = sys.argv[1:]
    stage = None
    if "--stage" in argv:
        stage = argv[argv.index("--stage") + 1]
    gates = selected_gates(stage)
    project = None
    if "--project" in argv:
        project = argv[argv.index("--project") + 1]
        os.environ["MG_PROJECT"] = project

    if "--coverage" in argv:
        subjects = current_projects()
        # a current film that says nothing about its sound has not been measured, and a missing declaration is not a
        # reason to stand the gate down: it is the failure the rule exists for
        for subj in subjects:
            if not os.path.exists(os.path.join(pdir_of(subj), "sound", "cues.json")):
                print("FAIL: %s is current and has no sound/cues.json - a film declares its mix, and a silent film "
                      "declares an empty one" % subj)
                return 1
        subjects.extend(coverage_subjects(stage))
        # and the soundcheck: a real 4.5 s film built by the job, because an integrated loudness needs 3 s and the
        # golden fixture is 1.5 s by design
        subjects.append("fixtures/soundcheck")

        # One subject at a time, subjects in parallel: the gates of one project share its build directory, so they
        # stay sequential, while four projects can be measured at once. The wall clock is what makes this runnable in
        # CI and on a laptop.
        import threading
        from concurrent.futures import ThreadPoolExecutor

        # A gate that drives a browser runs alone. Two browsers at once on a small runner is how a gate reports
        # "could not sample the film" instead of a verdict, and a runner is where this has to hold, so the rule lives
        # here and not in a local setting.
        BROWSER = {g for g, spec in NEEDS.items() if spec.get("browser") or spec.get("stage") == "render"}
        render_lock = threading.Lock()

        def measure(subj):
            log, row = [], {}
            for g in gates:
                down = STANDDOWN.get((g, subj))
                if down:
                    log.append("\n=== %s\nSTANDDOWN %s on %s: %s" % (g, g, subj, down))
                    row[g] = "standdown"
                    continue
                missing = standing_down(pdir_of(subj), g)
                if missing:
                    log.append("\n=== %s\nSKIP %s: needs %s" % (g, g, ", ".join(missing)))
                    row[g] = "skip"
                    continue
                off = wrong_stage(g, pdir_of(subj), stage)
                if off:
                    log.append("\n=== %s\nSKIP %s: %s" % (g, g, off))
                    row[g] = "skip"
                    continue
                log.append("\n=== %s" % g)
                if g in BROWSER or needs_browser(g, pdir_of(subj)):
                    with render_lock:
                        rc, out = run_gate(g, subj, quiet=True)
                else:
                    rc, out = run_gate(g, subj, quiet=True)
                log.append(out.rstrip())
                if rc not in (0, 77) and g in ADVISORY:
                    log.append("ADVISORY %s: measured, not fatal while the attention standard is stage 1 "
                               "(gates/preflight.py ADVISORY)" % g)
                    row[g] = "advise"
                    continue
                if rc not in (0, 77) and recorded(g, subj):
                    log.append("RECORDED %s: the findings above are recorded, not fatal - the proof film is the "
                               "contract, a delivered film is a record" % g)
                    row[g] = "record"
                    continue
                row[g] = {0: "pass", 77: "skip"}.get(rc, "FAIL")
            return subj, row, "\n".join(log)

        # a cold runner can lose the very first browser boot of a step, and every measurer boots its own: warm one up
        # here, with the same retry the measurers use, so the gates start against a browser that has already started
        if stage in (None, "", "all", "render"):
            warm = subprocess.run(["node", os.path.join(HERE, "warmup.mjs")], capture_output=True, text=True)
            for line in (warm.stdout + warm.stderr).strip().splitlines()[-4:]:
                print("warm-up: " + line)
        table = {}
        # One subject at a time. Coverage used to measure two at once, and on the runner the browser gates died there
        # ("could not sample the film") while the same gates passed when each subject ran in its own process: two
        # Chromes and two Python processes on a small runner is the whole difference. Serial costs wall clock and buys
        # a verdict, which is the trade this job exists to make.
        results = [measure(subj) for subj in subjects]
        for subj, row, log in results:
            if stage in (None, "", "all", "render"):
                rhythm_report(subj, pdir_of(subj))
            print("\n" + "#" * 70 + "\n# %s\n" % subj)
            print(log)
            for g, v in row.items():
                table.setdefault(g, {})[subj] = v
        print("\n" + "=" * 78)
        print("COVERAGE - which gate ran where")
        head = "gate".ljust(24) + "".join(s.replace("projects/", "")[:14].ljust(15) for s in subjects)
        print(head)
        never, failed = [], []
        for g in gates:
            row = table.get(g, {})
            cells = ""
            for s in subjects:
                v = row.get(s, "skip")
                cells += {"pass": "run", "FAIL": "FAIL", "skip": "-", "record": "rec",
                          "standdown": "down", "advise": "adv"}.get(v, v).ljust(15)
            print(g.ljust(24) + cells)
            if "FAIL" in row.values():
                failed.append(g)
            if not any(v in ("pass", "FAIL", "advise") for v in row.values()):
                never.append(g)
        print("=" * 78)
        advisories = [(g, s2, row.get(s2)) for g in sorted(ADVISORY) for s2 in subjects
                      if (row := table.get(g, {})).get(s2) == "advise"]
        for g, s2, v in advisories:
            print("ADVISORY (measured, not fatal yet): %s on %s - stage 1 of the attention standard" % (g, s2))
        downs = [(g, s2, why) for (g, s2), why in sorted(STANDDOWN.items()) if s2 in subjects]
        for g, s2, why in downs:
            print("STAND-DOWN (documented, not a pass): %s on %s - %s" % (g, s2, why))
        if never:
            print("COVERAGE: FAIL - %d gate(s) never ran anywhere: %s" % (len(never), ", ".join(never)))
        if failed:
            print("COVERAGE: FAIL - %d gate(s) failed: %s" % (len(failed), ", ".join(failed)))
        if never or failed:
            return 1
        print("COVERAGE: PASS - %d gates, every one ran on at least one subject, nothing failed" % len(gates))
        return 0

    failed, skipped, recorded_gates = [], [], []
    for g in gates:
        missing = standing_down(pdir_of(project or FIXTURE), g)
        if missing:
            print("\n=== %s\nSKIP %s: needs %s" % (g, g, ", ".join(missing)))
            skipped.append(g)
            continue
        off = wrong_stage(g, pdir_of(project or FIXTURE), stage)
        if off:
            print("\n=== %s\nSKIP %s: %s" % (g, g, off))
            skipped.append(g)
            continue
        print("\n=== %s" % g)
        rc = run_gate(g, project)
        if rc == 77:
            skipped.append(g)
        elif rc != 0 and recorded(g, project or ""):
            print("RECORDED %s: the findings above are recorded, not fatal on a delivered film" % g)
            recorded_gates.append(g)
        elif rc != 0:
            failed.append(g)
    print("\n" + "=" * 60)
    ran = len(gates) - len(skipped)
    if failed:
        print("PREFLIGHT: FAIL (%d of %d gates that ran)" % (len(failed), ran))
        for g in failed:
            print("  - " + g)
        return 1
    print("PREFLIGHT: PASS - %d %s gates green on %s, %d stood down%s"
          % (ran, stage or "all", project or "the fixture", len(skipped),
             (", %d recorded" % len(recorded_gates)) if recorded_gates else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
