"""STARTER config generator. Copy with `python3 tools/new_project.py <name> [--demo]`, then edit the SCENES list and run:
    python3 projects/<name>/gen_config.py && python3 make_video.py projects/<name>/config.json --workers 4
Everything below is the minimal working pattern: atmosphere + kit blocks + code-generated music + code-generated SFX.
"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent.parent))
from engine import kit

NAME = HERE.name
ATMOSPHERE = "sunrise"          # kit.ATMOSPHERES: neon_night sunrise clean_light deep_ocean retro_arcade forest_calm electric_gold. NEVER the previous video's (kit.USED_BY).
MUSIC = {"style": "drive", "bpm": 112, "root": 50, "under_db": 13}   # mood per video: trap|hype|drive|calm; log it in MUSIC.md
# 1) CONCEPT BRIEF FIRST (owner rule): the background is generated in code from THIS video's own idea, like the music and SFX.
#    Presets (kit.ATMOSPHERES / kit.theme) are optional palettes or building blocks, never the answer. Fill every field; REPLACE makes the build fail.
CONCEPT = kit.concept(
    topic="REPLACE: one line, what this video is about",
    motif="REPLACE: the visual idea taken from the topic (e.g. a website wireframe that draws itself on drafting paper)",
    keywords=["REPLACE1", "REPLACE2", "REPLACE3"],          # words of the motif; each must appear in a layer label below
    bg_story=["0s: REPLACE what the background shows at the start", "later: REPLACE how it changes with the story"])
THEME = kit.theme(ATMOSPHERE)      # optional palette only. Change bg/accent to your own colours, then add bglayers:
# THEME["bglayers"] = [kit.layer('<svg ...art for this topic...>', "label with REPLACE1", t0=0, t1=20), kit.layer(..., "label REPLACE2", t0=kit.starts([...])[1])]
# See projects/web_trio/backdrop.py (website blueprint) and projects/gym_benefits/backdrop.py (gym wall) for full concept-driven background examples.
GOLD = THEME["accent"]   # text/labels use the atmosphere's own colors (keeps contrast on dark and light looks)
# Kit blocks (owner, Dec 2) for app-ui / message beats and the line-array trend:
#   kit.notification(app, title, body, at, rect)  kit.chat_bubble(msg, at, rect)  kit.glass_card(html, at, rect)
#   kit.line_array(label, THEME['accent'], angle=63)  + kit.soft_shadow(css) / kit.glow(color)
# Text moves (docs/TEXT_MOVES.md): an element {"type": "move", "move": "maskReveal", ...} is an entrance for a title or a key word.

def scene(i, caption, elements, **extra):
    """One scene. audio/a<i>.wav = narration (the scene length = audio length). caption = [[sec, html]...].
    elements: kit blocks and raw element dicts (docs/CONFIG_REFERENCE.md)."""
    d = {"audio": f"audio/a{i}.wav", "script": f"script/s{i}.txt", "caption": caption, "elements": elements}
    d.update(extra); return d

SCENES = [
    scene(1, [[0, "العنوان الأول<br>سطرين بالكتير"]],
          [kit.big_title("TITLE", "SUBTITLE", GOLD, 0.2, sub_col=THEME["fg"]), kit.card("نقطة", GOLD, 1.0, [300, 700, 480, 90])],
          sfx=[kit.sfx("ding", word="TITLE")]),            # word-synced extra sound (needs tools/words_all.py); delete if unsure
    scene(2, [[0, "النقطة التانية"]],
          [kit.card("أول حاجة", GOLD, 0.4, [300, 520, 480, 90]), kit.card("تاني حاجة", GOLD, 1.4, [300, 640, 480, 90]),
           kit.shock(0.4, 540, 560, GOLD), kit.sweep(2.0)]),
]

cfg = {"name": NAME, "fps": 20, "lead": 0.2, "tail": 0.3, "crf": 23,
       "enforce_style": True, "style": {"atmosphere": ATMOSPHERE, "music_style": MUSIC["style"], "bpm": MUSIC["bpm"]},
       "concept": CONCEPT, "theme": THEME, "music": MUSIC, "sfx": True, "scenes": SCENES}
(HERE / "config.json").write_text(json.dumps(cfg, ensure_ascii=False))
print("ok", HERE / "config.json")
