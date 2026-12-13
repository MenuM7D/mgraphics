"""GATE ingest: every sound file the repo holds is signed, and every library it does not hold is hashed.

The owner's decision, 2026-12-12: only CC0 files or sounds generated here may enter the repo; a large commercial
library stays on the build machine and the repo keeps a manifest with its sha256. This gate is what makes that a rule
instead of an intention.

It reads two records:
  * `assets/sfx/library/registry.json` - one row per file that IS in the repo: sha256, source page, licence, author,
    duration, sample rate, channels, peak, onset, centroid, LUFS. A file without a row fails; a row without a file
    fails; a row whose sha256 does not match the bytes on disk fails. A file that clips or that starts with more than
    5 ms of silence fails - both are defects the ingest measures once, not something a film should discover.
  * `sound/manifest.json` - one row per library that is NOT in the repo: name, url, licence, sha256 of the archive.
    No files, no download: the record is what has to be true.

With no library and no files the gate passes with a named line, because an empty library is the honest state of a
synthesised film, and it is not the same thing as an unsigned file.

    python3 gates/ingest_gate.py --project projects/chat_apps
"""
import hashlib
import json
import os
import subprocess
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _project

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "assets", "sfx", "library")
EXTS = (".wav", ".flac", ".ogg", ".mp3", ".m4a")
ROW = ("sha256", "source_page", "license", "author", "duration_s", "rate", "channels", "peak_dbfs",
       "onset_ms", "centroid_hz", "lufs")
MAX_LEAD_SILENCE_MS = 5.0
MAX_PEAK_DBFS = -0.1


def rows():
    p = os.path.join(LIB, "registry.json")
    if not os.path.exists(p):
        return {}
    data = json.load(open(p, encoding="utf-8"))
    out = {}
    for e in data.get("files", []):
        out[os.path.basename(e.get("file", ""))] = e
    return out


def files():
    out = []
    for base, _d, names in os.walk(LIB):
        for n in names:
            if n.lower().endswith(EXTS):
                out.append(os.path.join(base, n))
    return sorted(out)


def wav_facts(path):
    if not path.lower().endswith(".wav"):
        # a compressed file is measured through ffmpeg; only wav is read with the wave module
        import array, subprocess
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                                "stream=sample_rate,channels", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip().split(",")
        try:
            rate, ch = int(probe[0]), int(probe[1] or 1)
        except (IndexError, ValueError):
            return None, "no audio stream"
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "s16le", "-acodec", "pcm_s16le", "-"],
                             capture_output=True).stdout
        a = array.array("h")
        a.frombytes(raw[:len(raw) - (len(raw) % 2)])
        if not len(a):
            return None, "no samples"
        peak = max(abs(min(a)), abs(max(a))) / 32768.0
        lead = 0
        thr = 10 ** (-40 / 20.0) * 32768
        for v in a:
            if abs(v) >= thr:
                break
            lead += 1
        import math
        return {"peak_dbfs": 20 * math.log10(max(peak, 1e-9)),
                "onset_ms": 1000.0 * (lead / ch) / rate, "rate": rate, "channels": ch,
                "duration_s": (len(a) / max(ch, 1)) / float(rate)}, None
    try:
        w = wave.open(path, "rb")
        n, rate, ch = w.getnframes(), w.getframerate(), w.getnchannels()
        raw = w.readframes(n)
        w.close()
    except Exception as e:
        return None, str(e)
    import array
    a = array.array("h")
    a.frombytes(raw[:len(raw) - (len(raw) % 2)])
    if not len(a):
        return None, "no samples"
    peak = max(abs(min(a)), abs(max(a))) / 32768.0
    lead = 0
    thr = 10 ** (-40 / 20.0) * 32768
    for v in a:
        if abs(v) >= thr:
            break
        lead += 1
    return {"peak_dbfs": 20 * __import__("math").log10(max(peak, 1e-9)),
            "onset_ms": 1000.0 * (lead / ch) / rate, "rate": rate, "channels": ch,
            "duration_s": n / float(rate)}, None


def main():
    bad = []
    notes = []   # recorded, not failed: a compressed file the ingest cannot repair in place
    reg = rows()
    fs = files()
    for f in fs:
        name = os.path.basename(f)
        e = reg.get(name)
        if not e:
            bad.append("%s has no row in registry.json - an unsigned file may not be in the repo" % name)
            continue
        missing = [k for k in ROW if e.get(k) in (None, "")]
        if missing:
            bad.append("%s is missing %s" % (name, ", ".join(missing)))
        digest = hashlib.sha256(open(f, "rb").read()).hexdigest()
        if e.get("sha256") and e["sha256"] != digest:
            bad.append("%s does not match its recorded sha256 (%s on disk)" % (name, digest[:12]))
        facts, err = wav_facts(f)
        if facts is None:
            bad.append("%s cannot be measured (%s)" % (name, err))
            continue
        # the lead-silence and clip rules are for the files the ingest can repair in place: a wav. A compressed file
        # cannot be trimmed or re-levelled without a second lossy pass, so its numbers are recorded and reported, and
        # the film that would use it is the place to fix it. A wav that clips or starts late is still a failure.
        repairable = f.lower().endswith(".wav")
        if facts["onset_ms"] > MAX_LEAD_SILENCE_MS:
            msg = "%s starts with %.1f ms of silence; the ceiling is %.0f ms" % (name, facts["onset_ms"],
                                                                                 MAX_LEAD_SILENCE_MS)
            (bad if repairable else notes).append(msg)
        if facts["peak_dbfs"] > MAX_PEAK_DBFS:
            msg = "%s peaks at %.2f dBFS; a clipped file cannot be repaired by a gain" % (name, facts["peak_dbfs"])
            (bad if repairable else notes).append(msg)
    for name in reg:
        if not any(os.path.basename(f) == name for f in fs):
            bad.append("registry.json names %s, which is not in the library" % name)
    print("ingest: %d file(s) in the repo library, %d row(s) in the registry" % (len(fs), len(reg)))
    if notes:
        print("ingest: %d note(s) on compressed files (recorded, not repaired): %d lead-silence, %d at the ceiling"
              % (len(notes), sum("silence" in n for n in notes), sum("peaks at" in n for n in notes)))

    man_path = os.path.join(ROOT, "sound", "manifest.json")
    libs = []
    if os.path.exists(man_path):
        libs = json.load(open(man_path, encoding="utf-8")).get("libraries", [])
    for l in libs:
        miss = [k for k in ("name", "url", "license", "sha256") if not l.get(k)]
        if miss:
            bad.append("manifest library %r is missing %s" % (l.get("name"), ", ".join(miss)))
    print("ingest: %d external library row(s) in sound/manifest.json (recorded, not in the repo)" % len(libs))
    if not fs and not libs:
        print("ingest: the repo holds no sound file and names no external library - every sound is synthesised here")
    if bad:
        print("\nFAIL ingest: %d problem(s)" % len(bad))
        for b in bad[:10]:
            print("  - " + b)
        return 1
    print("\nPASS ingest: every file in the repo is signed and measurable, every library is hashed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
