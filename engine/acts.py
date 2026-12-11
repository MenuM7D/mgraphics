"""Build content/acts.json: the film's acts, tiling the voiceover with no gap and no overlap.

Each act is one scene file. An act is a run of Whisper segments that belong to one move of the argument.
Word onsets are re-based to the act's start so scene HTML can use them directly.

    python3 engine/acts.py            # writes content/acts.json
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACTS = [
    ("s1",  [0],        "hook: don't ask for a motion-graphics video before this"),
    ("s2",  [1],        "the problem is not Claude"),
    ("s3",  [2],        "you ask with no tools and no style"),
    ("s4",  [3],        "come, I'll show you what the pros do"),
    ("s5",  [4],        "step one: Claude on the computer"),
    ("s6",  [5, 6, 7],  "the folder, three subfolders, their names"),
    ("s7",  [8],        "open a local chat"),
    ("s8",  [9],        "so what are the tools you need"),
    ("s9",  [10, 11, 12, 13], "HyperFrames, ffmpeg + Whisper, yt-dlp, all free"),
    ("s10", [14, 15],   "paste the links with the request, Claude installs them"),
    ("s11", [16, 17],   "the trick: 3-5 reels from a creator you like"),
    ("s12", [18, 19, 20], "fonts to sound effects, and a ready style file"),
    ("s13", [21, 22],   "last thing: the raw video plus the request"),
    ("s14", [23, 24, 25], "storyboard first, then make it bigger"),
    ("s15", [26, 27, 28], "same result as Claude, but it knows your style first"),
    ("s16", [29, 30, 31, 32, 33, 34], "the step-by-step guide, and the comment CTA"),
]


def main():
    tr = json.loads((ROOT / "ref/vo_achird.json").read_text(encoding="utf-8"))
    # Acts tile the audio with no gap: an act starts on its first word and runs until the next act's first
    # word, so a silence between two acts belongs to the act before it. The last act runs to the end.
    bounds = [tr[segs[0]]["start"] for _, segs, _ in ACTS] + [66.04]
    out, prev_end = [], 0.0
    for (name, segs, why), start, end in zip(ACTS, bounds, bounds[1:]):
        assert abs(start - prev_end) < 1e-6, f"{name} starts at {start}, previous act ends at {prev_end}"
        words = []
        for i in segs:
            for w in tr[i]["words"]:
                words.append({"t": round(w["s"] - start, 3), "w": w["w"]})
        out.append({"id": name, "segs": segs, "start": round(start, 3), "end": round(end, 3),
                    "dur": round(end - start, 3), "why": why,
                    "text": " ".join(tr[i]["text"].strip() for i in segs),
                    "words": words})
        prev_end = end
    total = round(prev_end, 3)
    assert abs(total - 66.04) < 0.05, f"acts end at {total}, audio is 66.04"
    (ROOT / "content/acts.json").write_text(
        json.dumps({"audio": "audio/vo_achird.m4a", "duration": total, "acts": out},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    for a in out:
        print("%-4s %6.2f-%6.2f %5.2f  %2d words  %s" % (a["id"], a["start"], a["end"], a["dur"], len(a["words"]), a["why"]))
    print("total %.2f s, %d acts, %d words" % (total, len(out), sum(len(a["words"]) for a in out)))


if __name__ == "__main__":
    main()
