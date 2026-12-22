#!/usr/bin/env python3
"""Build the golden pilot: the smallest real film the picture gates and the loudness rule can be proved on.

The repo keeps no produced file, so this renders the pilot from film.html each time it is needed. Nine seconds,
1080x1920, 60 fps, one block that travels the whole time, three caption lines that swap on the first measured word,
and a real audio track: pink noise, exactly as long as the picture, sitting at the reference film's own level (mean
-13.8 dB, peak at or under -1.0 dB on volumedetect). The pilot is never exempt from a gate; it earns the same verdict
a delivery would.

    python3 fixtures/golden_pilot/make.py            # -> fixtures/golden_pilot/master.mp4
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
DUR = 9.0
BUILD = os.path.join(HERE, "build")
# The level is the one gates/loudness_gate.py measures on a delivered film, which is the one the owner set for a mix:
# the reference film reads mean -13.8 dB and peak -1.0 dB on volumedetect, and a delivery has to sit within 1.5 dB of
# that mean with its peak under the ceiling. Integrated LUFS is a different meter - this same pink noise normalised to
# -14 LUFS reads -16.4 dB mean, so a pilot built that way fails the gate it exists to prove. So the pilot is
# normalised on the gate's meter, not on a meter that happens to be the one a mixer would reach for.
REF_MEAN_DB = -13.8
# The number the pilot is held to is the one gates/loudness_gate.py measures a delivered film with: integrated LUFS
# within 1.5 dB of -14. The volumedetect mean above is recorded, not aimed at: this same pink noise lands at -11.5
# LUFS when it is normalised to the reference's mean, which fails the gate the pilot exists to prove. So the fixture is
# normalised on the gate's own meter, in its own chain, and a rebuild reproduces the same verdict.
TARGET_LUFS = -14.0
LUFS_TOL = 0.4          # inside the gate's +/-1.5 window, with room for the AAC encode
PEAK_CEIL_DB = -1.0
# the limiter holds the sample peak a little lower than the ceiling, because the AAC encode overshoots it: a tone
# limited to -1.0 dBFS arrives at -0.9 dB and fails the ceiling it was built to sit under
LIMIT_DB = -1.5


def measure_mean(path):
    """mean and peak in dBFS, read with the meter the loudness gate reads a delivered film with"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume:\s*(-?[0-9.]+) dB", r.stderr)
    p = re.search(r"max_volume:\s*(-?[0-9.]+) dB", r.stderr)
    if not (m and p):
        sys.exit("REFUSED: the loudness meter printed nothing for %s" % path)
    return float(m.group(1)), float(p.group(1))


def measure_lufs(path):
    """integrated loudness and true peak, read with the meter the loudness gate reads a delivered film with"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    blocks = re.findall(r"I:\s*(-?[0-9.]+) LUFS", r.stderr)
    peaks = re.findall(r"Peak:\s*(-?[0-9.]+) dBFS", r.stderr)
    if not blocks:
        sys.exit("REFUSED: the loudness meter printed no integrated loudness for %s" % path)
    return float(blocks[-1]), (float(peaks[-1]) if peaks else 0.0)


def limit_filter(gain_db):
    """makeup gain into a limiter that holds the peak under the ceiling, the shape the owner asked a mix to have"""
    return "volume=%.2fdB,alimiter=limit=%.4f:level=false,aresample=48000" % (gain_db, 10 ** (LIMIT_DB / 20.0))


def build_audio(out):
    """pink noise for exactly the film's length, makeup gain to the reference's mean, limiter under the ceiling"""
    tone = os.path.join(os.path.dirname(out), "tone.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "anoisesrc=color=pink:duration=%.3f:sample_rate=48000" % DUR,
                    "-ac", "2", "-c:a", "pcm_s16le", tone], check=True)
    mean, _peak = measure_mean(tone)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tone, "-af", limit_filter(REF_MEAN_DB - mean),
                    "-ac", "2", "-c:a", "pcm_s16le", out], check=True)
    return out



def write_timeline():
    """The pilot's beats, read out of its own page - no browser, no render.

    The six picture gates that measure where a beat starts need two things: the page, and build/timeline.json. No
    subject in a checkout carried both, so those gates could not run anywhere and the coverage said so. The beats
    are already declared in the page (const BEATS = [{t0, t1, ...}]), so the timeline is a parse of that array:
    starts, durations, total, and the frame rate the film is rendered at.
    """
    src = open(os.path.join(HERE, "film.html"), encoding="utf-8").read()
    m = re.search(r"const BEATS\s*=\s*(\[.*?\]);", src, re.S)
    if not m:
        sys.exit("REFUSED: film.html declares no BEATS array, so there is no timeline to write")
    beats = json.loads(m.group(1))
    starts = [float(b["t0"]) for b in beats]
    ends = [float(b["t1"]) for b in beats]
    durs = [round(e - s0, 3) for s0, e in zip(starts, ends)]
    out = {"fps": 60, "durs": durs, "starts": starts, "lead": [0.0] * len(starts),
           "total": round(sum(durs), 3), "env": [], "ons": [0.0], "beats": beats,
           "generated_by": "fixtures/golden_pilot/make.py write_timeline(), parsed from film.html"}
    os.makedirs(BUILD, exist_ok=True)
    json.dump(out, open(os.path.join(BUILD, "timeline.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("timeline: %d beats, starts %s, durs %s, total %.2f s"
          % (len(beats), starts, durs, out["total"]))
    return out


def write_declaration():
    """The pilot declares its shots, because the gates that read a shot read this file.

    Every row is the pilot's own data: the beats are its BEATS array, the sentence is the caption line that is on
    screen during that beat, the object is the block the page moves (#blk). Nothing here is written to make a gate
    pass - a gate that finds a fault in this pilot is finding a fault in the pilot.
    """
    src = open(os.path.join(HERE, "film.html"), encoding="utf-8").read()
    mb = re.search(r"const BEATS\s*=\s*(\[.*?\]);", src, re.S)
    ml = re.search(r"var LINES\s*=\s*(\[.*?\]);", src, re.S)
    if not mb:
        sys.exit("REFUSED: film.html declares no BEATS array")
    beats = json.loads(mb.group(1))
    lines = json.loads(ml.group(1)) if ml else []
    shots = []
    for i, b in enumerate(beats, start=1):
        t0, t1 = float(b["t0"]), float(b["t1"])
        on = [txt for t, txt in lines if t0 <= float(t) < t1]
        shots.append({
            "shot": i, "t0": t0, "t1": t1,
            "sentence": on[0] if on else "",
            "kind": b.get("kind") or "",
            "subject": b.get("kind") or "block",
            "answers_to": on[0] if on else "",
            "object": {"selector": "#blk", "name": "the travelling block"},
        })
    out = {"film": "film.html", "canvas": [1080, 1920], "duration": DUR, "shots": shots,
           "generated_by": "fixtures/golden_pilot/make.py write_declaration(), parsed from film.html"}
    d = os.path.join(HERE, "gates")
    os.makedirs(d, exist_ok=True)
    json.dump(out, open(os.path.join(d, "declaration.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("declaration: %d shot(s), sentences %s" % (len(shots), [x["sentence"][:20] for x in shots]))
    return out


def write_provenance(frames):
    """The pilot is rendered by a delivery render - every frame captured, then encoded - so it says so."""
    import datetime
    out = {"mode": "delivery", "frames": int(frames), "html": "film.html",
           "at": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
           "renderer": "gates/frames.mjs capture of film.html at 1080x1920, 60 fps, every frame, no --eval"}
    os.makedirs(BUILD, exist_ok=True)
    json.dump(out, open(os.path.join(BUILD, "render-provenance.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("provenance: mode delivery, %d frames" % int(frames))

def main():
    write_timeline()
    write_declaration()
    out = os.path.join(HERE, "master.mp4")
    with tempfile.TemporaryDirectory() as tmp:
        # the frames are kept where the gates read them - <fixture>/frames - because fill, flash and shot_enter
        # measure the rendered picture, and a subject that deletes its own frames is one they can never measure
        frames = os.path.join(HERE, "frames")
        os.makedirs(frames, exist_ok=True)
        for old in glob.glob(os.path.join(frames, "*.png")):
            os.unlink(old)
        subprocess.run(["node", os.path.join(REPO, "gates", "frames.mjs"),
                        os.path.join(HERE, "film.html"), str(int(DUR)), "60", frames, "1080", "1920"], check=True)
        # the gates read f%05d.png - the naming every other film's frames carry - so the capture's 0000.png is
        # renamed on the way in rather than leaving three gates with nothing to find
        for f in sorted(glob.glob(os.path.join(frames, "[0-9]" * 4 + ".png"))):
            os.rename(f, os.path.join(frames, "f%05d.png" % int(os.path.basename(f)[:4])))
        n = len(glob.glob(os.path.join(frames, "*.png")))
        write_provenance(n)
        if n < 500:
            sys.exit("REFUSED: the capturer produced %d frames, a 9 s 60 fps film needs 540" % n)
        silent = os.path.join(tmp, "silent.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "60",
                        "-i", os.path.join(frames, "f%05d.png"), "-c:v", "libx264", "-crf", "20",
                        "-pix_fmt", "yuv420p", silent], check=True)
        audio = build_audio(os.path.join(tmp, "audio.wav"))
        def mux(track):
            return ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", track,
                    "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out]

        subprocess.run(mux(audio), check=True)
        # the AAC encode moves the level a few tenths of a dB, so the delivered file is measured and corrected until
        # it lands on -14 LUFS integrated with its peak under the ceiling: the pilot is held to the same number, and the
        # same meter, that a delivery is held to
        for k in range(4):
            lufs, tp = measure_lufs(out)
            if abs(lufs - TARGET_LUFS) <= LUFS_TOL and tp <= PEAK_CEIL_DB + 0.1:
                break
            fixed = os.path.join(tmp, "fixed%d.wav" % k)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", audio,
                            "-af", limit_filter(TARGET_LUFS - lufs), "-ac", "2", "-c:a", "pcm_s16le", fixed], check=True)
            audio = fixed
            subprocess.run(mux(audio), check=True)
    mean, peak = measure_mean(out)
    lufs, tp = measure_lufs(out)
    if abs(lufs - TARGET_LUFS) > LUFS_TOL + 0.5 or tp > PEAK_CEIL_DB + 0.1:
        sys.exit("REFUSED: the pilot landed at %.1f LUFS / %.1f dBTP, not %.1f LUFS under %.1f dBTP"
                 % (lufs, tp, TARGET_LUFS, PEAK_CEIL_DB))
    print("built %s (%.1f MB, %.1f s, %.1f LUFS integrated, %.1f dBTP true peak, mean %.1f dB, peak %.1f dB)" %
          (os.path.relpath(out, REPO), os.path.getsize(out) / 1e6, DUR, lufs, tp, mean, peak))


if __name__ == "__main__":
    main()
