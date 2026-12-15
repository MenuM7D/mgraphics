"""The fixture the three motion-sound gates are proved on, built here instead of kept in the repo.

`motion_cue_gate`, `cue_family_gate` and `cue_offset_gate` all read a film's build output: build/motions.json, the
per-cue stems, build/mix-events.json and build/mix.wav. Those files are produced by a build and never committed, so on
a fresh checkout the three gates had nothing to measure anywhere and the coverage run failed for it. The owner's rule
(2026-12-14): a gate that does not run is worse than no gate. So this builds the smallest film that gives them
something real to measure, out of the engine and the sound table and nothing else - no project, no voice, no picture.

    python3 fixtures/motion_sound/make_mix.py                  # the fixture the gates must pass
    python3 fixtures/motion_sound/make_mix.py --late 400       # the same fixture with one cue 400 ms late

The second form is the negative. It moves one planned cue past its family's measured window while the mix still
places exactly what the plan says, so the only thing wrong with it is the offset - and `cue_offset_gate` has to
refuse it and name the number.

Nothing is written outside the fixture directory, and `build/` there is a build output: it is not committed.
"""
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from engine import sfx as sfxmod            # noqa: E402
from engine import motion_sound             # noqa: E402

DUR = 8.0
SR_VOICE = 44100
SFX_GAIN = 0.55
# Seven motions over eight seconds, one of each shape the table can voice, including the quiet push at the end. The
# family on each row is the film's own choice from the measured ones; the table still decides the offset, the engine
# kind and the level.
MOTIONS = [
    {"t": 0.60, "type": "appears", "family": "tail", "label": "the first card appears"},
    {"t": 1.80, "type": "leaves", "family": "knock", "label": "a row leaves the frame"},
    {"t": 3.00, "type": "text_change", "family": "crack", "label": "the line changes"},
    {"t": 4.20, "type": "moves", "family": "tick", "label": "a block moves"},
    {"t": 5.40, "type": "state_swap", "family": "impact", "label": "the state swaps"},
    {"t": 6.60, "type": "ground_change", "family": "tail", "label": "the ground changes"},
    {"t": 7.20, "type": "camera_push", "family": "tail", "label": "the frame pushes"},
]


def silence(path, seconds):
    """a voice track of silence, exactly as long as the film: the fixture has no narration and says so"""
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR_VOICE)
        w.writeframes(b"\x00\x00" * int(round(seconds * SR_VOICE)))


def peak_db(path, at=None):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "48000", "-f", "f32le", "-"],
                       capture_output=True)
    a = np.frombuffer(r.stdout, dtype=np.float32)
    if at is None:
        i0, i1 = 0, len(a)
    else:
        i0 = max(0, int((at - 0.06) * 48000))
        i1 = min(len(a), int((at + 0.06) * 48000))
    pk = float(np.abs(a[i0:i1]).max()) if i1 > i0 else 0.0
    return 20 * math.log10(max(pk, 1e-9))


def main(argv):
    late_ms = 0
    if "--late" in argv:
        late_ms = int(argv[argv.index("--late") + 1])
    build = HERE / "build"
    build.mkdir(exist_ok=True)
    stems = build / "stems"
    stems.mkdir(exist_ok=True)
    for f in stems.glob("*.wav"):
        f.unlink()
    voice = build / "voice.wav"
    silence(voice, DUR)

    plan = motion_sound.plan(MOTIONS, film="motion_sound_fixture", sfx_gain=SFX_GAIN)
    if late_ms:
        # one cue, moved after its own motion and left there: the plan and the mix agree, so the only defect the gates
        # can find is the offset the table does not allow
        plan["sfx"][0]["at"] = round(plan["sfx"][0]["at"] + late_ms / 1000.0, 3)
        plan["sfx"].sort(key=lambda c: c["at"])
    tl = {"starts": [0.0], "durs": [DUR], "lead": [0.0], "total": DUR}

    def mix_with(cues, final=False):
        cfg = {"name": "motion_sound_fixture", "music": None, "scenes": [{"comp": None, "sfx": []}],
               "sfx_gain": SFX_GAIN, "absolute_levels": True, "skip_master": not final, "no_final_riser": True,
               "motion_plan": {"sfx": cues, "motions": plan["motions"]}}
        sfxmod._CNT.clear()
        sfxmod._PICKS.clear()
        sfxmod.mix(cfg, build, tl, str(voice))

    # the level is a property of the rendered stem, not of the gain we typed: each cue alone, its peak read off that
    # render, the gain corrected by the difference - the same loop a delivered film goes through
    for c in plan["sfx"]:
        mix_with([c])
        lv = peak_db(build / "sfx.wav")
        c["g"] = round(c["g"] * 10 ** ((c["gain_db"] - lv) / 20.0), 6)

    import shutil
    worst = 0.0
    for i, c in enumerate(plan["sfx"]):
        mix_with([c])
        shutil.copyfile(build / "sfx.wav", stems / ("cue_%02d.wav" % i))
        worst = max(worst, abs(peak_db(stems / ("cue_%02d.wav" % i)) - c["gain_db"]))

    # The three gates this fixture feeds measure cue timing, family and offset - not loudness. The master chain is
    # marginal on this content and depends on the encoder: it lands at -13.90 LUFS / -1.00 dBTP on one ffmpeg build and
    # -13.80 LUFS / +0.40 dBTP on another, so mastering here makes the fixture fail for a reason none of its gates
    # measure. Loudness is proved on the golden pilot, where it belongs. The fixture never masters, positive or negative.
    mix_with(plan["sfx"], final=False)
    (build / "motions.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    print("built %s: %d motions, %d cues, %d silent, %d suppressed, per-cue stems worst miss %.2f dB%s"
          % (HERE, len(plan["motions"]), len(plan["sfx"]), len(plan["silent"]),
             len(plan.get("suppressed") or []), worst,
             "" if not late_ms else " - with one cue %+d ms late" % late_ms))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
