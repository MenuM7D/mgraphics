"""Shared measurement core for the mgraphics film gates.

Everything the gates need is measured from the mp4 itself: no timeline JSON, no
sidecar files, no project conventions. Requirements: python3 stdlib + numpy,
and ffmpeg/ffprobe on PATH.

Normalisation, so a number means the same thing on a 30 fps 576x1024 reference
and on a 60 fps 1080x1920 deliverable:
  * video is resampled to ANALYSIS_FPS and ANALYSIS_W wide;
  * every spatial measure is a fraction of the frame, never a pixel count;
  * audio is decoded to mono 48 kHz float.

Known limits of measuring a compressed mp4:
  * frame-to-frame difference is a proxy for the animation curve, not the curve
    itself: a 300 ms ease-out and a 300 ms linear move of the same distance have
    similar total energy. Peak-position ratio is used as the ease-out proxy and
    is documented in entrance_choreography_gate.
  * "moving elements" are connected groups of active cells on a GRID_COLS grid,
    not vector objects. It is a mass proxy, not an object count.
  * text metrics come from dark-pixel row bands, calibrated for dark type on a
    light ground (what both our film and the reference use). A light caption on
    a light background would not be seen.
"""

import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

ANALYSIS_FPS = 30
ANALYSIS_W = 288
GRID_COLS = 24
CHANGE_LEVEL = 8      # gray levels that count as a visible change
TEXT_FPS = 4
TEXT_W = 360


def _run(cmd):
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        sys.stderr.write(p.stderr.decode("utf-8", "replace")[-2000:])
        raise RuntimeError("command failed: %s" % " ".join(cmd))
    return p.stdout



def resolve(argv):
    """The film to measure.

    The gates document a positional path, and that is what a person types. The preflight calls every gate the same way
    - `--project <dir>` - so this resolves that too: the newest *.mp4 in the project, at its root or in out/. A subject
    with no film says so instead of measuring nothing.
    """
    if "--project" in argv:
        pdir = argv[argv.index("--project") + 1]
        cands = sorted(glob.glob(os.path.join(pdir, "*.mp4"))) or sorted(glob.glob(os.path.join(pdir, "out", "*.mp4")))
        if not cands:
            sys.stderr.write("SKIP: no .mp4 in %s - there is no delivered film to measure\n" % pdir)
            sys.exit(77)
        return max(cands, key=os.path.getmtime)
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        sys.stderr.write("usage: <gate>.py <film.mp4> | --project <dir>\n")
        sys.exit(2)
    return args[0]

def meta(path):
    raw = _run(["ffprobe", "-v", "error", "-show_format", "-show_streams",
                "-of", "json", path])
    d = json.loads(raw)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if v is None:
        raise RuntimeError("no video stream in %s" % path)
    num, den = v["r_frame_rate"].split("/")
    fps = float(num) / float(den or 1)
    return {
        "path": path,
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": fps,
        "frames": int(v.get("nb_frames") or 0),
        "duration": float(d["format"]["duration"]),
        "vcodec": v["codec_name"],
        "pix_fmt": v.get("pix_fmt"),
        "acodec": a["codec_name"] if a else None,
        "sample_rate": int(a["sample_rate"]) if a else None,
        "channels": int(a["channels"]) if a else None,
        "has_audio": a is not None,
    }


def video_frames(path, width=ANALYSIS_W, fps=ANALYSIS_FPS):
    """Yield gray frames, resampled to `width` wide and `fps`."""
    h = int(round(width * meta(path)["height"] / meta(path)["width"] / 2.0)) * 2
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf",
                          "fps=%g,scale=%d:%d" % (fps, width, h),
                          "-pix_fmt", "gray", "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    fs = width * h
    while True:
        buf = p.stdout.read(fs * 60)
        if not buf:
            break
        a = np.frombuffer(buf, dtype=np.uint8)
        a = a[: len(a) // fs * fs].reshape(-1, h, width)
        for f in a:
            yield f
    p.wait()


def _blobs(d, h, w):
    """Count groups of active GRID_COLS cells, and how many are big."""
    m = d > CHANGE_LEVEL
    ch, cw = h // GRID_COLS, w // GRID_COLS
    if ch < 1 or cw < 1:
        return 0, 0
    cells = m[: ch * GRID_COLS, : cw * GRID_COLS].reshape(GRID_COLS, ch, GRID_COLS, cw).mean(axis=(1, 3))
    active = cells > 0.05
    if not active.any():
        return 0, 0
    seen = np.zeros_like(active)
    n = big = 0
    cell_frac = 1.0 / (GRID_COLS * GRID_COLS)
    for i in range(GRID_COLS):
        for j in range(GRID_COLS):
            if active[i, j] and not seen[i, j]:
                n += 1
                stack = [(i, j)]
                seen[i, j] = True
                size = 0
                while stack:
                    y, x = stack.pop()
                    size += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = y + dy, x + dx
                            if 0 <= yy < GRID_COLS and 0 <= xx < GRID_COLS and active[yy, xx] and not seen[yy, xx]:
                                seen[yy, xx] = True
                                stack.append((yy, xx))
                if size * cell_frac >= 0.004:
                    big += 1
    return n, big


def motion_series(path):
    """Per-frame motion measures at ANALYSIS_FPS."""
    m = meta(path)
    diff, changed, big, small = [], [], [], []
    prev = None
    h = w = 0
    for f in video_frames(path):
        if prev is not None:
            d = np.abs(f.astype(np.int16) - prev.astype(np.int16)).astype(np.uint8)
            h, w = d.shape
            diff.append(float(d.mean()) / 255.0)
            changed.append(float((d > CHANGE_LEVEL).mean()))
            nb, nbig = _blobs(d, h, w)
            small.append(nb)
            big.append(nbig)
        prev = f
    return {
        "diff": np.array(diff),
        "changed": np.array(changed),
        "blobs": np.array(small),
        "big_blobs": np.array(big),
        "fps": ANALYSIS_FPS,
        "duration": m["duration"],
    }


def _smooth(x, k, mean=True):
    k = max(1, int(k))
    if k == 1:
        return x.copy()
    ker = np.ones(k) / (k if mean else 1.0)
    return np.convolve(x, ker, mode="same")


def _peaks(x, distance, min_height, min_prominence):
    """Local maxima, tallest first, at least `distance` apart."""
    idx = np.where((x[1:-1] >= x[:-2]) & (x[1:-1] > x[2:]) & (x[1:-1] >= min_height))[0] + 1
    keep = []
    for i in idx[np.argsort(x[idx])[::-1]]:
        lo, hi = max(0, i - distance), min(len(x), i + distance + 1)
        if x[i] - x[lo:hi].min() < min_prominence:
            continue
        if any(abs(i - j) < distance for j in keep):
            continue
        keep.append(int(i))
    return np.array(sorted(keep))


def audio_series(path):
    """10 ms envelope + bands, silence gaps, and EBU R128 loudness."""
    sr = 48000
    raw = _run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr),
                "-f", "f32le", "-"])
    a = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    hop, win = int(sr * 0.01), int(sr * 0.04)
    n = max(0, (len(a) - win) // hop)
    idx = np.arange(win)[None, :] + hop * np.arange(n)[:, None]
    fr = a[idx] * np.hanning(win)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
    S = np.abs(np.fft.rfft(fr, axis=1))
    f = np.fft.rfftfreq(win, 1.0 / sr)
    def band(lo, hi):
        m = (f >= lo) & (f < hi)
        return 20 * np.log10(np.sqrt((S[:, m] ** 2).mean(axis=1)) + 1e-9)
    low, mid, high = band(30, 160), band(160, 1200), band(1200, 5000)
    top = band(5000, 16000)

    # silence gaps: below GAP_DB for >= MIN_GAP s, inside the speech span
    quiet = db < GAP_DB
    speech = np.where(~quiet)[0]
    first = speech[0] * 0.01 if len(speech) else 0.0
    last = speech[-1] * 0.01 if len(speech) else len(db) * 0.01
    gaps, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            t0, t1 = i * 0.01, j * 0.01
            if t1 - t0 >= MIN_GAP and t0 >= first - 0.01 and t1 <= last + 0.01:
                gaps.append((round(t0, 3), round(t1, 3)))
            i = j
        else:
            i += 1

    err = subprocess.run(["ffmpeg", "-nostats", "-i", path, "-af",
                          "ebur128=peak=true", "-f", "null", "-"],
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE).stderr.decode("utf-8", "replace")
    def _last(pat):
        found = re.findall(pat, err)
        return float(found[-1]) if found else None
    loud = {
        "integrated_lufs": _last(r"I:\s+(-?\d+\.\d+)\s+LUFS"),
        "true_peak_dbfs": _last(r"Peak:\s+(-?\d+\.\d+)\s+dBFS"),
        "lra_lu": _last(r"LRA:\s+(-?\d+\.\d+)\s+LU"),
    }
    return {
        "db": db, "low": low, "mid": mid, "high": high, "top": top,
        "gaps": gaps, "speech_span": (round(first, 3), round(last, 3)),
        "duration": len(a) / float(sr), "loudness": loud,
    }


GAP_DB = -45.0
MIN_GAP = 0.12


def text_series(path):
    """Per sampled frame: text bands (top 3 by height), word groups, accent."""
    m = meta(path)
    w = TEXT_W
    h = int(round(w * m["height"] / m["width"] / 2.0)) * 2
    raw = _run(["ffmpeg", "-v", "error", "-i", path, "-vf",
                "fps=%g,scale=%d:%d" % (TEXT_FPS, w, h), "-pix_fmt", "rgb24",
                "-f", "rawvideo", "-"])
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, h, w, 3)
    out = {"t": [], "n": [], "n_all": [], "top": [], "bot": [], "words": [],
           "accent": [], "accent_text": [], "w": w, "h": h}
    for i, f in enumerate(frames):
        g = f.mean(axis=2)
        dark = g < 110
        rows = np.where(dark.sum(axis=1) > max(2, w // 120))[0]
        bands = []
        if len(rows):
            brk = np.where(np.diff(rows) > 4)[0]
            for s in np.split(rows, brk + 1):
                if len(s) < 3:
                    continue
                band = dark[s.min(): s.max() + 1]
                cols = np.where(band.sum(axis=0) > 0)[0]
                if not len(cols):
                    continue
                sub = band[:, cols.min(): cols.max() + 1]
                colp = sub.sum(axis=0) > 0
                gaps = runs = 0
                for v in colp:
                    if not v:
                        runs += 1
                    else:
                        if runs >= max(3, w // 90):
                            gaps += 1
                        runs = 0
                bands.append({"top": int(s.min()), "bot": int(s.max()),
                              "h": int(s.max() - s.min() + 1),
                              "words": int(gaps + 1) if colp.any() else 0})
        bands.sort(key=lambda b: -b["h"])
        n_all = len(bands)
        bands = bands[:3]
        r, gg, b = f[:, :, 0].astype(int), f[:, :, 1].astype(int), f[:, :, 2].astype(int)
        sat = (np.maximum(np.maximum(r, gg), b) - np.minimum(np.minimum(r, gg), b)) > 40
        accent = float(sat.mean())
        # accent inside the text bands only: a warm or tinted background must not
        # count as an accent word (it does if you measure the whole frame).
        mask = np.zeros_like(dark)
        for bb in bands:
            mask[bb["top"]: bb["bot"] + 1] = True
        accent_text = float(sat[mask].mean()) if mask.any() else 0.0
        out["t"].append(i / float(TEXT_FPS))
        out["n"].append(len(bands))
        out["n_all"].append(n_all)
        out["top"].append([bb["top"] for bb in bands] + [-1] * (3 - len(bands)))
        out["bot"].append([bb["bot"] for bb in bands] + [-1] * (3 - len(bands)))
        out["words"].append([bb["words"] for bb in bands] + [0] * (3 - len(bands)))
        out["accent"].append(accent)
        out["accent_text"].append(accent_text)
    for k in ("t", "n", "n_all", "top", "bot", "words", "accent", "accent_text"):
        out[k] = np.array(out[k])
    return out


def scene_bounds(path, motion=None):
    """Scene changes as times in seconds (gray-level units, calibrated on the
    reference: window 4 frames, height 3.5/255, prominence 2/255)."""
    mo = motion or motion_series(path)
    d = mo["diff"] * 255.0
    fps = mo["fps"]
    c = _smooth(d, max(2, int(fps * 0.13)), mean=False)
    pk = _peaks(c, distance=int(fps * 0.6), min_height=3.5, min_prominence=2.0)
    return [round((int(p) + 1) / float(fps), 3) for p in pk]


def _cache_key(path):
    st = os.stat(path)
    h = hashlib.sha1(("%s|%d|%d|%s" % (os.path.abspath(path), st.st_mtime_ns,
                                       st.st_size, __file__)).encode()).hexdigest()[:16]
    return os.path.join(tempfile.gettempdir(), "mg_film_probe_%s.npz" % h)


def measure(path, use_cache=True):
    """All measurements for one film. Cached in the temp dir; the cache is an
    optimisation only, every gate is correct with it empty."""
    key = _cache_key(path)
    if use_cache and os.path.exists(key):
        z = np.load(key, allow_pickle=False)
        return {k: z[k] for k in z.files}
    m = meta(path)
    mo = motion_series(path)
    au = audio_series(path)
    tx = text_series(path)
    b = scene_bounds(path, mo)
    gaps = np.array(au["gaps"]) if au["gaps"] else np.zeros((0, 2))
    out = {
        "meta": np.array([json.dumps(m)]),
        "diff": mo["diff"], "changed": mo["changed"], "blobs": mo["blobs"],
        "big_blobs": mo["big_blobs"], "fps": np.array([mo["fps"]]),
        "db": au["db"], "low": au["low"], "mid": au["mid"],
        "high": au["high"], "top": au["top"], "gaps": gaps,
        "speech_span": np.array(au["speech_span"]),
        "loudness": np.array([json.dumps(au["loudness"])]),
        "text_t": tx["t"], "text_n": tx["n"], "text_n_all": tx["n_all"],
        "text_top": tx["top"], "text_bot": tx["bot"], "text_words": tx["words"],
        "accent": tx["accent"], "accent_text": tx["accent_text"],
        "text_wh": np.array([tx["w"], tx["h"]]),
        "bounds": np.array(b),
    }
    if use_cache:
        try:
            np.savez_compressed(key, **out)
        except Exception:
            pass
    return out


def M(m):
    return json.loads(str(m["meta"][0]))


def loud(m):
    return json.loads(str(m["loudness"][0]))


class Gate:
    """Collects PASS/FAIL lines and owns the exit code."""

    def __init__(self, name, path):
        self.name, self.path, self.fails = name, path, 0
        print("== %s ==" % name)
        print("film: %s" % path)

    def check(self, label, value, ok, threshold):
        if not ok:
            self.fails += 1
        print("%s %s | %s = %s | needs %s" % ("PASS" if ok else "FAIL", self.name,
                                              label, _fmt(value), threshold))
        return ok

    def note(self, text):
        print("NOTE %s | %s" % (self.name, text))

    def finish(self):
        print("%s %s | %d check(s) failed" % ("FAIL" if self.fails else "PASS",
                                              self.name, self.fails))
        sys.exit(1 if self.fails else 0)


def _fmt(v):
    if isinstance(v, float):
        return ("%.3f" % v).rstrip("0").rstrip(".") if abs(v) < 100 else "%.1f" % v
    return str(v)


def beats(m):
    """(start, end) per beat, from the scene bounds."""
    dur = M(m)["duration"]
    b = [0.0] + list(m["bounds"]) + [dur]
    return [(b[i], b[i + 1]) for i in range(len(b) - 1) if b[i + 1] - b[i] > 0.25]


def events(m):
    """Visual events: local peaks of visible-change, with their mass."""
    fps = float(m["fps"][0])
    c = _smooth(m["changed"], max(2, int(fps * 0.1)))
    pk = _peaks(c, distance=int(fps * 0.4), min_height=float(np.percentile(c, 60)),
                min_prominence=float(np.percentile(c, 70) * 0.5))
    return [(float(p) / fps, float(m["changed"][p]), int(m["big_blobs"][p])) for p in pk]


def event_profile(m, t, frac=0.2):
    """How long one visual event stays active, and how quickly it settles.

    active_s: seconds around the peak where visible-change stays above
      frac*peak. This is the measurable stand-in for "how long the animation
      runs": a 16 ms pop reads as one or two frames, a 300 ms move reads as
      eight to ten.
    settle_s: seconds from the peak until change drops below SETTLE_LEVEL and
      stays there for SETTLE_HOLD - the frame is at rest again.
    """
    fps = float(m["fps"][0])
    ch = m["changed"]
    i = int(round(t * fps))
    lo, hi = max(0, i - int(fps * 0.3)), min(len(ch), i + int(fps * 1.5))
    seg = ch[lo:hi]
    if not len(seg) or seg.max() <= 0:
        return 0.0, 0.0
    peak = seg.max()
    k = int(np.argmax(seg))
    a = k
    while a > 0 and seg[a - 1] >= frac * peak:
        a -= 1
    b = k
    while b < len(seg) - 1 and seg[b + 1] >= frac * peak:
        b += 1
    active = (b - a + 1) / fps
    hold = int(fps * 0.15)
    settle = 0.0
    for j in range(k, len(seg)):
        if seg[j] < SETTLE_LEVEL and (j + hold >= len(seg) or seg[j:j + hold].max() < SETTLE_LEVEL):
            settle = (j - k) / fps
            break
    else:
        settle = (len(seg) - k) / fps
    return float(active), float(settle)


SETTLE_LEVEL = 0.0015
SETTLE_HOLD = 0.15
