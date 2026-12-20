"""GATE deliverable: the file that ships is the file the style promises.

1080x1920, 60 fps, h264 with yuv420p (the only pixel format the platforms and the encode gate accept), an audio track,
and a duration that matches the timeline the film was built on. A film with no encoded file cannot pass: the gate is
measuring the deliverable, not the intention.

    python3 gates/deliverable_gate.py --project projects/shopping3
"""
import json
import os
import subprocess
import sys

import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The project path is taken as given, absolute or relative to the repo root. A gate that only works on paths inside
# projects/ cannot be measured against a throwaway project, and a gate that cannot be tested is a gate nobody trusts.
PDIR = _project.path()
PROJECT = _project.rel(PDIR) if PDIR.startswith(ROOT) else PDIR
W, H, FPS = 1080, 1920, "60/1"
TOL = 0.35


def probe(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt",
                        "-show_entries", "format=duration", "-of", "json", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    return json.loads(r.stdout)


def main():
    tl = os.path.join(PDIR, "build", "timeline.json")
    mp4s = sorted(f for f in os.listdir(PDIR) if f.endswith(".mp4")) if os.path.isdir(PDIR) else []
    if not mp4s:
        # Nothing encoded yet is a stage that has not been reached, not a film that failed its delivery: a project
        # cannot have a delivered file before its first render, and a gate that refuses to be measured here blocks
        # that first render through preflight. A file that exists and has no provenance is still a failure.
        print("SKIP - not measured: no .mp4 in %s yet; nothing has been encoded" % PROJECT)
        return 77
    mp4 = os.path.join(PDIR, mp4s[-1])
    # A file is a deliverable only if a delivery render produced it. An --eval run measures the DOM and writes no
    # frames at all, and it cannot write into out/; a file with no record, or with a record that says eval, is refused.
    prov_path = os.path.join(PDIR, "build", "render-provenance.json")
    prov = {}
    if os.path.exists(prov_path):
        try:
            prov = json.load(open(prov_path, encoding="utf-8"))
        except Exception:
            prov = {}
    if not prov:
        print("FAIL deliverable: %s has no build/render-provenance.json - nothing records that a delivery render "
              "produced it (an eval run never writes this file)" % mp4s[-1])
        return 1
    if prov.get("mode") != "delivery" or int(prov.get("frames") or 0) <= 0:
        print("FAIL deliverable: %s was produced by a %r run with %r frames - only a delivery render ships"
              % (mp4s[-1], prov.get("mode"), prov.get("frames")))
        return 1
    info = probe(mp4)
    if info is None:
        print("FAIL deliverable: ffprobe cannot read %s" % _project.rel(mp4))
        return 1
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    bad = []
    if not v:
        bad.append("no video stream")
    else:
        if (v.get("width"), v.get("height")) != (W, H):
            bad.append("frame is %sx%s, the style is %dx%d" % (v.get("width"), v.get("height"), W, H))
        if v.get("r_frame_rate") != FPS:
            bad.append("rate is %s, the style is %s" % (v.get("r_frame_rate"), FPS))
        if v.get("codec_name") != "h264":
            bad.append("video codec is %s, not h264" % v.get("codec_name"))
        if v.get("pix_fmt") != "yuv420p":
            bad.append("pixel format is %s, not yuv420p" % v.get("pix_fmt"))
    if not a:
        bad.append("no audio stream: a narrated film ships with its voice")
    if os.path.exists(tl):
        total = json.load(open(tl, encoding="utf-8")).get("total")
        dur = float(info["format"]["duration"])
        if total and abs(dur - float(total)) > TOL:
            bad.append("file runs %.2f s, the timeline is %.2f s" % (dur, float(total)))
        print("%s: %.2f s, %sx%s @ %s, %s/%s" % (mp4s[-1], dur, v.get("width"), v.get("height"),
                                                 v.get("r_frame_rate"), v.get("codec_name"), v.get("pix_fmt")))
    else:
        bad.append("no build/timeline.json: the file cannot be checked against the film it came from")
    for m in bad:
        print("FAIL deliverable: " + m)
    if bad:
        return 1
    print("PASS deliverable: %s is the file the style promises" % mp4s[-1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
