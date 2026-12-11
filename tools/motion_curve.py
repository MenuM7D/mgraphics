"""Per-frame motion curve for a video: share of pixels that changed since the previous frame.

    python3 tools/motion_curve.py VIDEO [--w 144] [--thr 12]

Prints the static share, the longest still run, and every move (a run of frames with change above the floor):
start, duration in ms, peak change share, and when it comes back to zero. Also writes <video>.motion.json.
"""
import json, subprocess, sys
import numpy as np

def curve(path, w=144, thr=12):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,r_frame_rate", "-of", "csv=p=0", path],
                           capture_output=True, text=True).stdout.strip().split(",")
    W, H, fr = int(probe[0]), int(probe[1]), probe[2]
    num, den = (fr.split("/") + ["1"])[:2]
    fps = float(num) / float(den)
    h = int(round(w * H / W / 2) * 2)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"scale={w}:{h},format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8)
    n = a.size // (w * h)
    a = a[: n * w * h].reshape(n, h, w).astype(np.int16)
    d = np.abs(np.diff(a, axis=0)) > thr
    share = d.reshape(n - 1, -1).mean(axis=1)
    return fps, share

def report(path):
    fps, share = curve(path)
    n = len(share)
    thr_floor = 0.0005          # 0.05% of the frame = noise floor
    still = share < thr_floor
    # moves: runs of frames above the floor
    moves, i = [], 0
    while i < n:
        if share[i] >= thr_floor:
            j = i
            while j + 1 < n and share[j + 1] >= thr_floor:
                j += 1
            seg = share[i:j + 1]
            moves.append({"start_s": round(i / fps, 3), "dur_ms": round((j - i + 1) / fps * 1000),
                          "peak_pct": round(float(seg.max()) * 100, 2),
                          "mean_pct": round(float(seg.mean()) * 100, 2),
                          "end_s": round((j + 1) / fps, 3)})
            i = j + 1
        else:
            i += 1
    # still runs
    runs, i, best = [], 0, (0, 0)
    while i < n:
        if still[i]:
            j = i
            while j + 1 < n and still[j + 1]:
                j += 1
            runs.append(((j - i + 1) / fps, i / fps))
            if (j - i + 1) / fps > best[1]:
                best = (i / fps, (j - i + 1) / fps)
            i = j + 1
        else:
            i += 1
    out = {"video": path, "fps": fps, "frames": n, "duration_s": round(n / fps, 3),
           "static_share_pct": round(float(still.mean()) * 100, 1),
           "moves": len(moves), "moves_per_10s": round(len(moves) / (n / fps) * 10, 1),
           "longest_still_s": round(best[1], 2), "longest_still_at_s": round(best[0], 2),
           "move_list": moves,
           "dur_ms_median": float(np.median([m["dur_ms"] for m in moves])) if moves else 0,
           "peak_pct_median": float(np.median([m["peak_pct"] for m in moves])) if moves else 0}
    json.dump(out, open(path + ".motion.json", "w"), indent=1)
    print(f"{path}: {out['duration_s']}s {fps:.0f}fps  static {out['static_share_pct']}%  "
          f"moves {out['moves']} ({out['moves_per_10s']}/10s)  median move {out['dur_ms_median']:.0f}ms  "
          f"median peak {out['peak_pct_median']:.2f}%  longest still {out['longest_still_s']}s")
    return out

if __name__ == "__main__":
    o = report(sys.argv[1])
    for m in o["move_list"][:25]:
        print("   %7.2fs  %5dms  peak %5.2f%%  mean %5.2f%%" % (m["start_s"], m["dur_ms"], m["peak_pct"], m["mean_pct"]))

def beats(path, gap_s=0.6):
    """Group moves into beats: a beat ends when nothing moves for gap_s."""
    fps, share = curve(path)
    thr = 0.0005
    moving = share >= thr
    out, i, n = [], 0, len(moving)
    while i < n:
        if moving[i]:
            start = i; last = i; j = i
            while j < n:
                if moving[j]:
                    last = j
                elif (j - last) / fps > gap_s:
                    break
                j += 1
            seg = share[start:last + 1]
            out.append({"start_s": round(start / fps, 2), "dur_s": round((last - start + 1) / fps, 2),
                        "peak_pct": round(float(seg.max()) * 100, 2),
                        "moving_share_pct": round(float((seg >= thr).mean()) * 100, 1),
                        "moves": int(np.sum(np.diff(np.r_[0, (seg >= thr).astype(int)]) == 1))})
            i = last + 1
        else:
            i += 1
    return out

def beat_table(path, gap_s=0.6, limit=14):
    bs = beats(path, gap_s)
    print(f"\nbeats in {path} (a beat ends after {gap_s}s of nothing moving): {len(bs)}")
    print("  start   dur   moves  moving%  peak%")
    for b in bs[:limit]:
        print("  %6.2f %5.2f   %4d   %5.1f  %6.2f" % (b["start_s"], b["dur_s"], b["moves"],
                                                      b["moving_share_pct"], b["peak_pct"]))
    return bs
