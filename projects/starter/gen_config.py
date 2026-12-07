"""STARTER. One command makes a video from this file:

    python3 projects/starter/gen_config.py && python3 make_video.py projects/starter/config.json --workers 2

Read docs/BEAT_CHECKLIST.md before you add a beat. Everything here is a starting shape, not a house style: the
world, the palette and the music are chosen per video and must differ from the last three rows of docs/STYLE_LOG.md.
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from engine import kit

NAME = HERE.name
STYLE = json.loads((HERE.parent / "_starter" / "style.json").read_text(encoding="utf-8"))

# 1) The world: one light, one material story, generated in code. Never a preset and never last video's set.
THEME = kit.theme("clean_light")
THEME.update({"bg": STYLE["palette"]["channel_default"]["bg"], "fg": STYLE["palette"]["channel_default"]["fg"], "accent": STYLE["palette"]["channel_default"]["accent"],
              "panel": STYLE["palette"]["channel_default"]["panel"], "line": STYLE["palette"]["channel_default"]["line"],
              "capFont": f'{STYLE["fonts"]["caption"]["family"]},DejaVu Sans,sans-serif',
              "displayFont": f'{STYLE["fonts"]["display"]["family"]},{STYLE["fonts"]["caption"]["family"]},sans-serif',
              "capTop": f'{STYLE["caption"]["top_px"]}px', "capColor": STYLE["caption"]["colour"],
              "nogrid": True, "noglow": True, "nosyms": True, "fade": 0})

CONCEPT = kit.concept(
    topic="a starter clip: the pipeline runs from config to mp4",
    motif="a single brass line drawn across a dark table, one object resting on it",
    keywords=["line", "object", "light"],
    bg_story=["0 s: an empty dark table under one warm light",
              "1 s: the brass line draws left to right and the object settles on it"],
)

THEME["bglayers"] = [
    kit.layer('<svg width="1080" height="1920"><defs><linearGradient id="k" x1="0" y1="0" x2="0" y2="1">'
              '<stop offset="0" stop-color="#ffffff" stop-opacity=".09"/>'
              '<stop offset=".55" stop-color="#ffffff" stop-opacity="0"/></linearGradient></defs>'
              '<rect x="0" y="0" width="1080" height="1200" fill="url(#k)"/></svg>',
              "one cool key light from above, the frame lit top to middle", t0=0),
    kit.layer('<svg width="1080" height="1920">'
              '<ellipse cx="540" cy="1206" rx="250" ry="18" fill="#000" opacity=".55"/>'
              '<rect x="0" y="1188" width="1080" height="4" fill="#7fa7c9"/></svg>',
              "the drawn line crosses the frame, the object sits on its contact shadow", t0=0.7),
]

# 2) The music bed: generated in code (engine/synth.py). Mood, BPM and key are a per-video choice.
MUSIC = {"style": "calm", "bpm": 96, "root": 43, "under_db": 16}

SCENES = [
    {"audio": "audio/a1.wav", "script": "script/s1.txt", "staging": "one line across the table, one object on it",
     "set_detail": "dark table, one warm key, no room around it",
     "elements": [
         kit.big_title("استارتر", "starter", THEME["accent"], 0.2, sub_col=THEME["fg"]),
         kit.pop_text('<div style="font-family:Cairo,Noto Kufi Arabic;font-weight:900;font-size:56px;color:#eef1f3;text-align:center">خط واحد</div>',
                      0.9, [300, 918, 480, 84]),
     ]},
]

cfg = {
    "name": NAME, "fps": STYLE["frame"]["fps"], "lead": 0.3, "tail": 0.6,
    "vbitrate": STYLE["export"]["bitrate"], "vmaxrate": STYLE["export"]["maxrate"], "preset": STYLE["export"]["preset"],
    "theme": THEME, "concept": CONCEPT, "music": MUSIC, "sfx_gain": 0.0,
    "style": {"atmosphere": "starter_dark_table", "identity": "video",
              "environment": "a dark table under one warm key light, no room around it",
              "layout_archetype": "one object resting on a line that crosses the frame",
              "camera": "a slow push-in on the object, one settle",
              "environment_props": ["brass line", "single object"]},
    "scenes": SCENES,
}
(HERE / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1))
print("config:", HERE / "config.json", "scenes", len(SCENES))
