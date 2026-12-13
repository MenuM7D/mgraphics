#!/usr/bin/env python3
"""GATE still frame: no line of narration runs over a frame that does not change.

The owner stopped the Gemini Transcribe film on 2026-12-13 with:

«هو تمام جدا التصميم والموشن جرافيك حلو بس ليه مش كل الكلام اللي بيتكلم بيبتشرح بالموشن جرافيك، يعني كاتم معين
بس اللي بيتشرح، وده بيسبب وجود فريمات ثابتة لوقت طويل. المفروض ميبقاش في كلام بيتكلم مش بيتشرحش على الشاشة، من
أقل تفصيلة لأكبر تفصيلة.»

Two things follow, and this gate measures both:

  1. **No dead frame.** Inside the narration, no run of frames may sit still longer than the ceiling.
  2. **Every line is drawn.** Every caption line has a change on the stage inside its own window — the caption
     swapping to the next line does not count, because the caption is the words, not the thing explaining them.

## Where the ceiling comes from

Not invented. Measured on the reference film the owner sent on 2026-12-13 (`/downloads/video-edf769ed.mp4`,
576x1024, 30 fps, 86.05 s, narration ends 84.70 s), with the same metric this gate uses:

    mean absolute frame-to-frame change, 160x284 grey, as a share of full scale
    a frame is "still" when that change is under 0.20% (half a level out of 255: a change nobody sees)

At that threshold the reference's longest still run inside its narration is **3.40 s** (it ends at 33.70 s). That
number is the ceiling: `CEILING_S = 3.40`. A film that holds longer than the reference did is failing the rule the
owner set, and the number it is failing against is the reference's own.

    python3 gates/still_frame_gate.py --project projects/gemini_transcribe
    python3 fixtures/negative/still_frame/make_still.py /tmp/still
    python3 gates/still_frame_gate.py --video /tmp/still/still.mp4 \\
        --chunks /tmp/still/caption_chunks.json        # must fail
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# measured on the owner's reference film, 2026-12-13 (see the docstring): 3.40 s at a 0.20% threshold
CEILING_S = 3.40
THRESHOLD_PCT = 0.20
W, H = 160, 284
# the caption band is not the stage: the words changing is the caption, not the film explaining the line
CAPTION_BAND = 0.68          # the stage is the top 68% of the frame


def video_for(project):
    if not os.path.isdir(project):
        return None
    names = [n for n in os.listdir(project) if n.lower().endswith(".mp4")]
    if not names:
        out = os.path.join(project, "out")
        if os.path.isdir(out):
            names = [os.path.join("out", n) for n in os.listdir(out) if n.lower().endswith(".mp4")]
    if not names:
        return None
    names.sort(key=lambda n: os.path.getmtime(os.path.join(project, n)), reverse=True)
    return os.path.join(project, names[0])


def delivered_films():
    """The films this repo delivers: the projects the manifest lists as current, plus the golden master.

    projects/status.json is the manifest of what this repo ships, and a film is delivered when it is current there.
    The other fixtures are not films with narration over a stage: fixtures/soundcheck is a 4.5 s tone built for the
    master rule, and the negatives are built to be failed on purpose, so this rule does not judge them.
    """
    try:
        status = json.load(open(os.path.join(ROOT, "projects", "status.json"), encoding="utf-8"))
    except (OSError, ValueError):
        return None
    films = {"fixtures/golden"}
    for name, meta in (status.get("projects") or {}).items():
        if isinstance(meta, dict) and meta.get("status") == "current":
            films.add(os.path.join("projects", name))
    return films


def grey(path, crop=None, w=W, h=H):
    import numpy as np
    vf = ("crop=iw:ih*%.3f:0:0," % crop if crop else "") + "scale=%d:%d,format=gray" % (w, h)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vf", vf, "-f", "rawvideo", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None, 0.0
    fr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                         "stream=avg_frame_rate,nb_frames", "-of", "json", str(path)],
                        capture_output=True, text=True)
    fps = 30.0
    try:
        d = json.loads(fr.stdout)["streams"][0]
        num, den = d["avg_frame_rate"].split("/")
        fps = float(num) / float(den or 1)
    except Exception:
        pass
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    n = len(a) // (w * h)
    return a[:n * w * h].reshape(n, h, w).astype("int16"), fps


def diffs(frames):
    import numpy as np
    if frames is None or len(frames) < 2:
        return None
    return np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2)) / 255.0 * 100.0


def narration_end(path):
    """Where the voice stops: a still frame after the last spoken word is not a line over a still frame."""
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                       capture_output=True)
    if not r.stdout:
        return None
    a = np.frombuffer(r.stdout, dtype="int16").astype("float") / 32768.0
    h = 1600
    env = np.sqrt(np.convolve(a ** 2, np.ones(h) / h, "same"))
    sp = np.where(env > 0.02)[0]
    return (sp[-1] / 16000.0) if len(sp) else None


def runs_of_still(d, limit, th):
    """Every run of consecutive still frames, as (start_frame, end_frame) pairs."""
    out, cur = [], None
    for i, v in enumerate(d[:limit]):
        if v < th:
            cur = i if cur is None else cur
        elif cur is not None:
            out.append((cur, i))
            cur = None
    if cur is not None:
        out.append((cur, min(limit, len(d))))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=None)
    ap.add_argument("--video", default=None)
    ap.add_argument("--chunks", default=None)
    a = ap.parse_args()

    project = os.path.abspath(a.project) if a.project else _project.path()
    if not a.video:
        # scope: this rule judges delivered films, so only a project the manifest lists as current (or the golden
        # master) is measured. Any mp4 in the tree is not a subject: fixtures/soundcheck is a flat tone built for the
        # master rule, and measuring it here reported the gate's own fixture as a broken film.
        films = delivered_films()
        rel = os.path.relpath(project, ROOT)
        if films is not None and rel not in films:
            print("SKIP still-frame: %s is not a delivered film (projects/status.json) - this rule does not judge it"
                  % rel)
            return 77
    video = a.video or video_for(project)
    if not video or not os.path.exists(video):
        print("still-frame: no .mp4 in %s - nothing has been delivered to measure"
              % os.path.relpath(project, ROOT))
        return 1
    chunks_path = a.chunks or os.path.join(project, "caption_chunks.json")

    frames, fps = grey(video)
    d = diffs(frames)
    if d is None:
        print("GATE still-frame: FAIL - %s cannot be read as frames" % os.path.basename(video))
        return 1
    end = narration_end(video)
    limit = len(d) if end is None else min(len(d), int(end * fps))
    fails = []

    # 1. no dead frame inside the narration
    long_runs = [(s, e) for s, e in runs_of_still(d, limit, THRESHOLD_PCT) if (e - s) / fps > CEILING_S]
    for s, e in long_runs:
        fails.append("still from %.2f s to %.2f s (frames %d-%d): %.2f s with no change above %.2f%%, "
                     "the reference never holds longer than %.2f s"
                     % (s / fps, e / fps, s, e, (e - s) / fps, THRESHOLD_PCT, CEILING_S))

    # 2. every caption line has something moving on the stage inside its own window
    stage, _ = grey(video, crop=CAPTION_BAND)
    ds = diffs(stage)
    if os.path.exists(chunks_path) and ds is not None:
        try:
            chunks = json.load(open(chunks_path, encoding="utf-8"))
        except ValueError:
            chunks = []
        chunks = chunks.get("chunks", chunks) if isinstance(chunks, dict) else chunks
        for i, c in enumerate(chunks):
            t0 = float(c.get("start", 0))
            t1 = float(chunks[i + 1].get("start", t0 + 2.0)) if i + 1 < len(chunks) else float(end or len(ds) / fps)
            i0, i1 = int(t0 * fps), max(int(t0 * fps) + 1, int(t1 * fps))
            seg = ds[i0:i1]
            if len(seg) and float(seg.max()) < THRESHOLD_PCT:
                fails.append("line %d at %.2f s (frames %d-%d) «%s»: nothing on the stage changes above %.2f%% "
                             "inside its window - the caption swaps, the film does not"
                             % (i + 1, t0, i0, i1, str(c.get("text", ""))[:48], THRESHOLD_PCT))

    print("still-frame: %s, %.1f fps, %d frames, narration ends %s, threshold %.2f%%, ceiling %.2f s"
          % (os.path.basename(video), fps, len(d) + 1,
             ("%.2f s" % end) if end else "unknown", THRESHOLD_PCT, CEILING_S))
    print("still-frame: %d run(s) longer than the ceiling, %d line(s) with a still stage"
          % (len(long_runs), len([f for f in fails if f.startswith("line ")])))
    if fails:
        print("\nGATE still-frame: FAIL - %d problem(s)" % len(fails))
        for f in fails[:20]:
            print("  - " + f)
        if len(fails) > 20:
            print("  ... and %d more" % (len(fails) - 20))
        return 1
    print("GATE still-frame: PASS - no frame holds longer than the reference, and every line moves the stage")
    return 0


if __name__ == "__main__":
    sys.exit(main())
