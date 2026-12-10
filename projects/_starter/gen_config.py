"""STARTER: the shape of a project in this repo. Copy it with `python3 tools/new_project.py <name>`, edit SCENES, then:
    python3 make_video.py projects/<name>

One HTML composition per beat in scenes/ is the film; this config only says what each beat is made of:
  audio/a<N>.wav    the narration for beat N. The beat is exactly as long as this audio plus lead and tail.
  script/s<N>.txt   the same words as text (the transcript the audio checks read).
  caption           [[sec, html], ...] narration-local caption lines. <b>word</b> takes the accent colour.
"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent

NAME = HERE.name
# Music is open: the locked style carries no default bed, no library and no music policy
# (projects/starter/style.json, audio_design). Set MUSIC to a dict here when a film's music is decided.
MUSIC = None


def scene(i, caption, **extra):
    d = {"audio": f"audio/a{i}.wav", "script": f"script/s{i}.txt", "caption": caption,
         "comp": f"scenes/scene-{i:02d}.html"}
    d.update(extra)
    return d


SCENES = [
    scene(1, [[0, "العنوان الأول."]], empty_region_ok="the locked ground: the card band is 728 px wide on a 1080 px frame, so 176 px of measured gradient sits at each side by design, and the headline box is inset 209 px from the right edge - the ground is the frame here, not dead space"),
    scene(2, [[0, "النقطة التانية."]], empty_region_ok="the locked ground: the card band is 728 px wide on a 1080 px frame, so 176 px of measured gradient sits at each side by design, and the headline box is inset 209 px from the right edge - the ground is the frame here, not dead space"),
]

cfg = {"name": NAME, "fps": 60, "lead": 0.2, "tail": 0.3,
       "music": MUSIC, "sfx": True,
       "scenes": SCENES}
(HERE / "config.json").write_text(json.dumps(cfg, ensure_ascii=False))
print("ok", HERE / "config.json")
