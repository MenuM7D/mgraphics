#!/usr/bin/env python3
"""rhythm_report - measure a film and print it next to the reference baseline.

    python3 tools/rhythm_report.py <film.mp4> [--json]

Every number comes from gates/film_probe.py, the same code the gates use, so the
report and the gates can never disagree. The baseline lives in
tools/ref_metrics.json and was measured from the reference film itself.

The DELTA column is ours minus reference. It is there to be read, not scored:
some rows want to be higher (motion mass), some lower (text density), and a few
are neutral (beat count).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "gates"))
import film_probe as P


def ours(path):
    m = P.measure(path)
    meta = P.M(m)
    l = P.loud(m)
    dur = meta["duration"]
    fps = float(m["fps"][0])
    b = P.beats(m)
    d = [y - x for x, y in b]
    ev = P.events(m)
    act = [P.event_profile(m, t)[0] for t, _, _ in ev]
    st = [P.event_profile(m, t)[1] for t, _, _ in ev]
    peaks = sorted((e[1] for e in ev), reverse=True)
    ch = m["changed"]
    per_beat = [100 * float(ch[int(x * fps):int(y * fps)].mean()) for x, y in b]
    gaps = m["gaps"]
    lens = [float(y - x) for x, y in gaps]
    db, low = m["db"], m["low"]
    ingap = np.zeros(len(db), bool)
    for a, bb in gaps:
        ingap[int(a * 100):int(bb * 100)] = True
    ins = (~ingap) & (db > -35)
    nall = m["text_n_all"]
    wds = m["text_words"][:, 0]
    h = float(m["text_wh"][1])
    bot = m["text_bot"][:, 0]
    bot = bot[bot >= 0] / h
    cuts = list(m["bounds"])
    starts = np.array([x for x, y in gaps]) if len(gaps) else np.zeros(0)
    offs = [float(np.min(np.abs(starts - c))) for c in cuts] if len(starts) else []
    return {
        "duration_s": round(dur, 2),
        "beats": len(b),
        "beats_per_60s": round(len(b) / dur * 60, 1),
        "mean_beat_s": round(float(np.mean(d)), 2),
        "shortest_beat_s": round(min(d), 2),
        "longest_beat_s": round(max(d), 2),
        "integrated_lufs": l["integrated_lufs"],
        "true_peak_dbfs": l["true_peak_dbfs"],
        "lra_lu": l["lra_lu"],
        "pauses": len(lens),
        "silent_share_pct": round(100 * sum(lens) / dur, 1),
        "longest_pause_s": round(max(lens), 2) if lens else 0.0,
        "cuts_on_pause_pct": round(100 * sum(1 for o in offs if o <= 0.35) / len(offs), 1) if offs else 0.0,
        "low_band_drop_db": round(float(low[ins].mean() - low[ingap].mean()), 1) if ingap.any() else None,
        "mean_changed_pct": round(100 * float(ch.mean()), 3),
        "frames_under_0.1pct": round(100 * float(np.mean(ch < 0.001)), 1),
        "events_per_s": round(len(ev) / dur, 2),
        "median_event_peak_pct": round(100 * float(np.median(peaks)), 3) if peaks else 0.0,
        "events_over_2.5pct": sum(1 for x in peaks if x >= 0.025),
        "median_event_active_s": round(float(np.median(act)), 3) if act else 0.0,
        "median_settle_s": round(float(np.median(st)), 3) if st else 0.0,
        "beats_with_mass_pct": round(100 * float(np.mean(np.array(per_beat) >= 0.20)), 1),
        "mean_bands_per_frame": round(float(nall.mean()), 2),
        "max_words_in_one_band": int(wds.max()),
        "lowest_text_pct": round(100 * float(bot.max()), 1) if len(bot) else 0.0,
    }


def ref_rows(r):
    return {
        "duration_s": r["source"]["duration_s"],
        "beats": r["rhythm"]["beats"],
        "beats_per_60s": r["rhythm"]["beats_per_60s"],
        "mean_beat_s": r["rhythm"]["mean_s"],
        "shortest_beat_s": r["rhythm"]["shortest_s"],
        "longest_beat_s": r["rhythm"]["longest_s"],
        "integrated_lufs": r["audio"]["integrated_lufs"],
        "true_peak_dbfs": r["audio"]["true_peak_dbfs"],
        "lra_lu": r["audio"]["lra_lu"],
        "pauses": r["audio"]["pauses"],
        "silent_share_pct": r["audio"]["silent_share_pct"],
        "longest_pause_s": r["audio"]["longest_pause_s"],
        "cuts_on_pause_pct": r["cut_alignment"]["share_within_0.35s_pct"],
        "low_band_drop_db": r["audio"]["low_band_drop_in_pauses_db"],
        "mean_changed_pct": r["motion"]["mean_changed_pct"],
        "frames_under_0.1pct": r["motion"]["frames_under_0.1pct"],
        "events_per_s": r["motion"]["events_per_s"],
        "median_event_peak_pct": r["motion"]["median_event_peak_pct"],
        "events_over_2.5pct": r["motion"]["events_over_2.5pct"],
        "median_event_active_s": r["motion"]["median_event_active_s"],
        "median_settle_s": r["motion"]["median_settle_s"],
        "beats_with_mass_pct": r["motion"]["beats_with_mass_pct"],
        "mean_bands_per_frame": r["text"]["mean_bands_per_frame"],
        "max_words_in_one_band": r["text"]["widest_band_words_max"],
        "lowest_text_pct": r["text"]["lowest_text_bottom_pct"],
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__)
        return 2
    path = args[0]
    ref = json.load(open(os.path.join(HERE, "ref_metrics.json")))
    a, b = ours(path), ref_rows(ref)
    if "--json" in sys.argv:
        json.dump({"film": path, "ours": a, "reference": b}, sys.stdout, indent=1)
        return 0
    print("%-26s %10s %10s %9s" % ("metric", "ours", "reference", "delta"))
    print("-" * 58)
    for k in b:
        ov, rv = a.get(k), b[k]
        if isinstance(ov, (int, float)) and isinstance(rv, (int, float)):
            delta = "%+g" % round(ov - rv, 3)
        else:
            delta = "-"
        print("%-26s %10s %10s %9s" % (k, ov, rv, delta))
    print("-" * 58)
    print("reference: %s (%.2fs)" % (ref["source"]["file"], ref["source"]["duration_s"]))
    print("film:      %s" % path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
