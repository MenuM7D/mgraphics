"""Scene and beat timing for the delivered voiceover (no hardcoded times).

    python3 engine/timing_vo.py [ref/vo_achird.json] [ref/timing.json]

Anchors are segment indices into the Whisper transcript, checked against the
first word of the script line, so a different take re-times the whole film
without touching the engine.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# scene -> (segment index, first word of that script line, what the scene is)
SCENES = {
    1: (0, "ما", "hook"),
    2: (1, "المشكلة", "the problem is not Claude"),
    3: (2, "المشكلة", "no tools, no style"),
    4: (3, "تعالى", "come, I'll show you"),
    5: (4, "أول", "step one: install Claude"),
    6: (5, "وعمل", "the folder tree"),
    7: (8, "ويفتحوا", "open a local chat"),
    8: (9, "طيب", "the tools"),
    9: (14, "حط", "paste the links"),
    10: (15, "وكلادي", "Claude installs them"),
    11: (17, "اديروا", "3-5 reels"),
    12: (21, "اخر", "last thing: drop the raw video"),
    13: (23, "كلادي", "the storyboard"),
    14: (26, "ونتيجة", "the result"),
    15: (28, "وعشان", "the guide"),
}

# beat -> (segment index, what moves)
BEATS = {
    "folders_named": (7, "raw / references / export labels"),
    "tool_hyperframes": (10, "HyperFrames row"),
    "tool_ffmpeg_whisper": (11, "ffmpeg + Whisper rows"),
    "tool_ytdlp": (12, "yt-dlp row"),
    "tools_free": (13, "all of them free"),
    "style_line": (18, "it separates the style"),
    "fonts_to_sfx": (19, "fonts to sound effects"),
    "style_ready": (20, "a ready style file"),
    "storyboard": (23, "storyboard first"),
    "bigger_font": (24, "want the font bigger"),
    "result_same": (26, "same result as Claude"),
    "knows_style": (27, "it knows your style first"),
    "guide_steps": (29, "step-by-step guide"),
    "guide_files": (30, "building the folders"),
    "guide_identity": (31, "your project identity"),
    "guide_voice": (32, "the pro voice"),
    "guide_hacks": (33, "hooks for TikTok"),
    "cta_comment": (34, "comment guide"),
}


def bookend():
    """The fixed intro/outro, off unless content/bookend.json says otherwise."""
    p = os.path.join(HERE, "content", "bookend.json")
    if not os.path.exists(p):
        return {"enabled": False}
    return json.load(open(p, encoding="utf-8"))


def audio_len(path):
    import subprocess
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return round(float(out.stdout.strip()), 3)


def build(asr_path):
    segs = json.load(open(asr_path, encoding="utf-8"))
    words = []
    for s in segs:
        for w in s.get("words", []):
            words.append({"w": w["w"].strip(), "s": round(w["s"], 3), "e": round(w["e"], 3)})
    out = {"audio": os.path.basename(asr_path), "duration": round(segs[-1]["end"], 3),
           "words": words, "scenes": {}, "beats": {}}
    bk = bookend()
    shift, tail = 0.0, 0.0
    out["bookend"] = {"enabled": bool(bk.get("enabled"))}
    if bk.get("enabled"):
        for side in ("intro", "outro"):
            p = os.path.join(HERE, bk[side]["file"])
            if not os.path.exists(p):
                raise SystemExit("bookend is on but %s is missing (%s)" % (side, bk[side]["file"]))
        shift = audio_len(os.path.join(HERE, bk["intro"]["file"]))
        tail = audio_len(os.path.join(HERE, bk["outro"]["file"]))
        out["bookend"].update({"intro_len": shift, "outro_len": tail,
                               "intro_line": bk["intro"]["line"], "outro_line": bk["outro"]["line"]})
        out["duration"] = round(out["duration"] + shift + tail, 3)
    for idx, (seg, first, why) in SCENES.items():
        if seg >= len(segs):
            raise SystemExit("scene %d wants segment %d but the transcript has %d" % (idx, seg, len(segs)))
        s = segs[seg]
        if not s["text"].strip().startswith(first):
            raise SystemExit("scene %d: segment %d starts %r, expected %r - wrong voice file or script?"
                             % (idx, seg, s["text"][:20], first))
        out["scenes"][str(idx)] = {"seg": seg, "anchor": first, "why": why,
                                   "t": round(s["start"] + shift, 3),
                                   "end": round(s["end"] + shift, 3)}
    for name, (seg, why) in BEATS.items():
        out["beats"][name] = {"seg": seg, "why": why, "t": round(segs[seg]["start"] + shift, 3)}
    return out


if __name__ == "__main__":
    asr = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ref", "vo_achird.json")
    dst = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "ref", "timing.json")
    t = build(asr)
    json.dump(t, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote %s from %s (%.2fs, %d words)" % (dst, t["audio"], t["duration"], len(t["words"])))
    for k, v in sorted(t["scenes"].items(), key=lambda kv: int(kv[0])):
        print("scene %2s %6.2f  %-32s %s" % (k, v["t"], v["why"], v["anchor"]))
