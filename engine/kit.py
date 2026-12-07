"""Reusable motion-graphics building blocks + atmosphere presets. Import in a project's gen_config.py:
    import sys; sys.path.insert(0, '<repo>'); from engine import kit
Every block returns a scene element dict (see docs/CONFIG_REFERENCE.md). SFX are added automatically by engine/sfx.py from
anim ('pop' -> pop, 'slam' -> slam) and element type (shock -> boom, sweep -> swoosh, confetti -> sparkle burst).
"""
FONT = "Noto Kufi Arabic,DejaVu Sans,sans-serif"

# Rotate these per video (one preset per video, never the same twice in a row). Pass as cfg["theme"] (fade defaults to 0 = hard cut: a fade from opacity 0 makes a blank flicker frame at every scene start, see docs/AUDIO_AND_MOTION.md).
ATMOSPHERES = {
  "neon_night":  {"bg": "#0a0a10", "fg": "#ffffff", "accent": "#f2b705", "panel": "#15151f", "bar": "#1d1d2b", "line": "#33334a", "glow1": "rgba(242,183,5,.25)", "glow2": "rgba(25,167,230,.22)", "grid": "rgba(255,255,255,.04)", "sym": "rgba(242,183,5,.14)", "symbols": ["⚡", "★", "▲", "◆"]},
  "sunrise":     {"bg": "#1b0f1f", "fg": "#fff4e6", "accent": "#ff8a3d", "panel": "#2a1830", "bar": "#3a2140", "line": "#5a3a62", "glow1": "rgba(255,138,61,.30)", "glow2": "rgba(255,70,120,.22)", "grid": "rgba(255,255,255,.03)", "sym": "rgba(255,200,150,.12)", "symbols": ["●", "○", "✦"]},
  "clean_light": {"bg": "#f4f6fb", "fg": "#14213d", "accent": "#3a6df0", "panel": "#ffffff", "bar": "#e4e9f5", "line": "#c9d3ea", "glow1": "rgba(58,109,240,.16)", "glow2": "rgba(255,160,60,.14)", "grid": "rgba(20,33,61,.05)", "sym": "rgba(58,109,240,.10)", "symbols": ["+", "○", "□"]},
  "deep_ocean":  {"bg": "#04141f", "fg": "#e9fbff", "accent": "#2de2c4", "panel": "#0a2433", "bar": "#103145", "line": "#1d4a63", "glow1": "rgba(45,226,196,.22)", "glow2": "rgba(40,120,255,.22)", "grid": "rgba(255,255,255,.035)", "sym": "rgba(45,226,196,.12)", "symbols": ["≈", "○", "◇"]},
  "retro_arcade": {"bg": "#150a2e", "fg": "#ffffff", "accent": "#ff3df0", "panel": "#241247", "bar": "#321a63", "line": "#5a2fa8", "glow1": "rgba(255,61,240,.26)", "glow2": "rgba(0,229,255,.24)", "grid": "rgba(255,61,240,.08)", "sym": "rgba(0,229,255,.14)", "symbols": ["▲", "■", "●", "★"]},
  "forest_calm": {"bg": "#0d1a14", "fg": "#f1fff6", "accent": "#7dff9b", "panel": "#15281f", "bar": "#1d3a2c", "line": "#2f5a44", "glow1": "rgba(125,255,155,.18)", "glow2": "rgba(255,230,120,.14)", "grid": "rgba(255,255,255,.03)", "sym": "rgba(125,255,155,.10)", "symbols": ["❖", "○", "◆"]},
}
ATMOSPHERES["electric_gold"] = {"bg": "#041433", "fg": "#ffffff", "accent": "#ffc21a", "panel": "#0b2a63", "bar": "#103a85", "line": "#2a62c4", "glow1": "rgba(255,194,26,.35)", "glow2": "rgba(40,170,255,.35)", "grid": "rgba(0,0,0,0)", "sym": "rgba(255,214,90,.20)", "symbols": ["⚡", "★", "◆"],
  "bgcss": "radial-gradient(circle at 50% 36%, #1c96f0 0%, #0c5fc4 32%, #082f73 62%, #030c24 100%)", "nogrid": True,
  "rays": {"color": "rgba(255,200,40,.30)", "w": 6, "gap": 22, "speed": 4, "x": 50, "y": 34}}   # energy / product ads: vivid studio gradient + rotating light rays
USED_BY = {"fury-ad": "electric_gold", "explainer_v9": "neon_night", "web_trio": "bespoke_blueprint", "gym_benefits": "bespoke_gym_wall"}   # atmosphere used by each finished video: a new video MUST pick a different one from the previous video

def generate(hue=210, dark=True, accent_off=150, sat=.75, rays=False, grid=True, gradient=True, seed=0):
    """Parameterized atmosphere: any hue (0-360) gives a new palette, so combinations differ (hue x dark/light x accent offset x grid/rays/gradient).
    Limits: colors and backdrop only; fonts available are Noto Kufi Arabic + DejaVu, layouts and motion come from the config, not from this."""
    import colorsys
    def c(h, s, v, a=None):
        r, g, b = colorsys.hsv_to_rgb((h % 360) / 360, s, v); r, g, b = int(r * 255), int(g * 255), int(b * 255)
        return f"rgba({r},{g},{b},{a})" if a is not None else f"#{r:02x}{g:02x}{b:02x}"
    h2 = hue + accent_off
    bg = c(hue, .6, .10) if dark else c(hue, .08, .97); fg = "#ffffff" if dark else c(hue, .6, .18)
    t = {"bg": bg, "fg": fg, "accent": c(h2, sat, 1.0 if dark else .62), "panel": c(hue, .5, .18) if dark else "#ffffff", "bar": c(hue, .5, .24) if dark else c(hue, .1, .90),
         "line": c(hue, .45, .38) if dark else c(hue, .15, .80), "glow1": c(h2, sat, 1, .28), "glow2": c(hue + 40, sat, 1, .26),
         "grid": ("rgba(255,255,255,.04)" if dark else "rgba(0,0,0,.05)") if grid else "rgba(0,0,0,0)", "sym": c(h2, .5, 1, .16), "symbols": [["★", "●", "◆"], ["▲", "■", "○"], ["+", "✦", "◇"]][seed % 3]}
    if gradient:
        cx = 30 + 40 * ((seed * 37) % 3) / 2
        t["bgcss"] = (f"radial-gradient(circle at {cx:.0f}% 36%, {c(hue, .85, .75)} 0%, {c(hue, .8, .42)} 38%, {bg} 100%)" if dark
                      else f"radial-gradient(circle at {cx:.0f}% 36%, {c(hue, .22, 1)} 0%, {c(hue, .14, .96)} 45%, {c(hue, .20, .88)} 100%)")
    if not grid: t["nogrid"] = True
    if rays: t["rays"] = {"color": c(h2, .6, 1, .28) if dark else c(hue, .5, .8, .12), "w": 5 + seed % 4, "gap": 20 + 4 * (seed % 3), "speed": 3 + seed % 5, "x": 50, "y": 34}
    return t
def theme(name, **over):
    t = generate(**name) if isinstance(name, dict) else dict(ATMOSPHERES[name]); t.update({"fade": 0, "capFont": FONT, "chrome": False}); t.update(over); return t

def card(txt, col, at, rect, fs=44, until=99):
    """Pill label that pops in at `at` seconds."""
    return {"type": "html", "rect": rect, "show": [at, until], "anim": "pop", "at": at, "states": [{"from": 0, "html": f'<div style="display:inline-block;font-size:{fs}px;font-weight:800;color:{col};border:3px solid {col};border-radius:18px;padding:10px 26px;background:rgba(3,12,36,.82);font-family:{FONT}">{txt}</div>'}]}
def pop_text(html, at, rect, until=99, anim="pop"):
    return {"type": "html", "rect": rect, "show": [at, until], "anim": anim, "at": at, "states": [{"from": 0, "html": html}], "style": "text-align:center"}
def big_title(txt, sub, col, at, rect=(0, 330, 1080, 240), sub_col="#fff"):
    h = f'<div style="font-family:DejaVu Sans,sans-serif;font-size:130px;font-weight:900;color:{col};text-align:center;letter-spacing:6px">{txt}</div><div style="font-size:56px;color:{sub_col};text-align:center;letter-spacing:20px">{sub}</div>'
    return {"type": "html", "rect": list(rect), "anim": "pop", "at": at, "states": [{"from": 0, "html": h}]}
def product(data_uri, rect, at, anim="pop", style=""):
    """Product reveal. anim 'pop' (soft) or 'slam' (hard hit + boom). Image given as data URI or path."""
    return {"type": "html", "rect": rect, "show": [at, 99], "anim": anim, "at": at, "states": [{"from": 0, "html": f'<img src="{data_uri}" style="height:100%;{style}">'}], "style": "text-align:center"}
def shock(at, x, y, color): return {"type": "shock", "at": at, "x": x, "y": y, "color": color}
def sweep(at): return {"type": "sweep", "at": at}
def confetti(at): return {"type": "confetti", "at": at}
def hit(at, x, y, color): return [shock(at, x, y, color)]      # pair with a 'slam' product at about at-0.2
def sfx(k, at=None, word=None, g=.5):
    """Extra scene-level sound: put in scene['sfx']. k: pop click swoosh? -> use ding|click|downer|riser|boom|slam|sparkle|whoosh. Use word= to sync to a spoken word."""
    d = {"k": k, "g": g}; d.update({"at": at} if at is not None else {"word": word}); return d


# ---------------- feed-native blocks (owner, Dec 2): notification / chat bubble / glass card, soft shadow + glow helpers ----------------
# From the Dec 2 trends study (docs/TRENDS.md): widget/UI motion reads native to the feed; glass cards are the current interface look.
# Use these instead of one-off hand-drawn mocks; keep every rect inside the safe area (y 260..1660, gate SAFE-AREA-CONFIG).
def soft_shadow(strength=1.0, color="0,0,0"):
    """Layered soft-shadow CSS (real soft shadows, Dec 2 study). strength ~0.5 subtle .. 2 dramatic. Use as box-shadow on kit html."""
    a = min(2.0, max(0.3, float(strength)))
    return f"0 {18*a:.0f}px {44*a:.0f}px rgba({color},.35), 0 {4*a:.0f}px {12*a:.0f}px rgba({color},.28)"
def glow(color, size=24):
    """Soft glow CSS (cinematic glow, Dec 2 study): text-shadow or box-shadow value, e.g. glow(THEME['accent'], 26)."""
    return f"0 0 {size}px {color}, 0 0 {int(size*2.2)}px {color}"
def notification(app, title, body, at, rect, col="var(--accent)", until=99, icon=None, anim="pop"):
    """Phone-style push notification popping in at `at`: app label, bold title, one body line, accent side bar, soft shadow.
    rect = [x,y,w,h] inside the safe area. icon = one short TEXT glyph shown in a rounded tile (optional; never an emoji: headless Chrome has no emoji font and renders a box)."""
    ic = (f'<div style="width:64px;height:64px;border-radius:16px;background:{col};display:flex;align-items:center;justify-content:center;'
          f'font-size:36px;color:var(--bg);flex:none">{icon}</div>') if icon else ''
    h = (f'<div style="position:relative;width:100%;height:100%;border-radius:22px;background:color-mix(in srgb, var(--panel) 94%, transparent);'
         f'border:1.5px solid rgba(255,255,255,.14);box-shadow:{soft_shadow(1.1)};padding:18px 26px 16px 26px;font-family:{FONT};direction:rtl;text-align:right">'
         f'<div style="position:absolute;right:0;top:14px;bottom:14px;width:6px;border-radius:4px;background:{col}"></div>'
         f'<div style="display:flex;align-items:center;gap:16px">{ic}<div style="flex:1;min-width:0">'
         f'<div style="font-size:24px;color:rgba(255,255,255,.55);letter-spacing:1px">{app}</div>'
         f'<div style="font-size:36px;font-weight:800;color:var(--fg);margin-top:2px">{title}</div>'
         f'<div style="font-size:28px;color:rgba(255,255,255,.82);margin-top:4px">{body}</div>'
         f'</div></div></div>')
    return {"type": "html", "rect": rect, "show": [at, until], "anim": anim, "at": at, "states": [{"from": 0, "html": h}]}
def chat_bubble(msg, at, rect, side="left", name=None, until=99, ticks=False, anim="pop"):
    """Chat bubble (chat apps are feed-native, Dec 2 study). side: 'left' incoming (panel) / 'right' outgoing (accent-tinted).
    rect = [x,y,w,h] of the bubble box inside the safe area; the tail points to the given side. name = small sender label above (groups).
    ticks=True adds read ticks on an outgoing bubble. Never mock a real private chat: invented text only (word-meaning rule applies)."""
    out = side == "right"
    bg = f"color-mix(in srgb, var(--accent) 34%, var(--panel))" if out else "var(--panel)"
    align = "right" if out else "left"
    tail_x = 'right:-9px' if out else 'left:-9px'
    r = '26px 26px 26px 8px' if not out else '26px 26px 8px 26px'
    nm = f'<div style="font-size:22px;color:var(--accent);margin:0 8px 6px 8px;text-align:{align}">{name}</div>' if name else ''
    tk = '<span style="font-size:20px;color:var(--accent);margin-right:8px">✓✓</span>' if (out and ticks) else ''
    h = (f'{nm}<div style="position:relative;width:100%;height:100%">'
         f'<div style="position:absolute;{tail_x};top:26px;width:22px;height:22px;background:{bg};transform:rotate(45deg);border-radius:4px"></div>'
         f'<div style="position:absolute;inset:0;border-radius:{r};background:{bg};box-shadow:{soft_shadow(0.7)};'
         f'padding:18px 24px;font-family:{FONT};font-size:30px;line-height:1.5;color:var(--fg);direction:rtl;text-align:right">'
         f'{msg}<div style="text-align:left;margin-top:2px">{tk}</div></div></div>')
    return {"type": "html", "rect": rect, "show": [at, until], "anim": anim, "at": at, "states": [{"from": 0, "html": h}]}
def glass_card(html, at, rect, until=99, anim="pop", blur=14, tint="255,255,255", op=.10):
    """Frosted-glass card (the translucent post-2025 interface look, Dec 2 study): blurred backdrop, thin light border, top highlight.
    html = content (keep text big and high-contrast; the blur softens whatever is behind)."""
    h = (f'<div style="width:100%;height:100%;border-radius:24px;background:rgba({tint},{op});'
         f'backdrop-filter:blur({blur}px);-webkit-backdrop-filter:blur({blur}px);'
         f'border:1.5px solid rgba({tint},.28);box-shadow:inset 0 1px 0 rgba({tint},.35), {soft_shadow(0.9)};'
         f'padding:26px;font-family:{FONT}">{html}</div>')
    return {"type": "html", "rect": rect, "show": [at, until], "anim": anim, "at": at, "states": [{"from": 0, "html": h}]}

# ---------------- concept backdrops (owner rule, Nov 29: the background must come from the video's own idea) ----------------
def concept(topic, motif, keywords, bg_story):
    """One-line brief that every video writes BEFORE designing its background. Goes into cfg['concept'].
    topic: what the video is about (one line). motif: the visual idea that comes from the topic (e.g. 'a website wireframe that builds itself on drafting paper').
    keywords: 3+ words of the motif (e.g. ['wireframe','paint','circuit']): each must appear in the label of at least one backdrop layer.
    bg_story: list of 'when: what the background shows', at least 2 beats for videos with 3+ scenes (the background changes with the story)."""
    return {"topic": topic, "motif": motif, "keywords": list(keywords), "bg_story": list(bg_story)}
def layer(html, label, t0=0, t1=None, dur=1.0, fi=0.6, fo=0.6, op=1, vx=0, vy=0, css="", fg=None):
    """Backdrop layer for theme['bglayers']. html = inline SVG/HTML 1080x1920 (art for THIS topic). label = what it depicts (checked against concept keywords).
    t0/t1 = global seconds (compute from the timeline: scene start = cumulative lead+audio+tail). CSS vars --u/--T are available inside html (see engine.js)."""
    return {"html": html, "label": label, "t0": t0, "t1": t1, "dur": dur, "fi": fi, "fo": fo, "op": op, "vx": vx, "vy": vy, "css": css, **({"fg": fg} if fg else {})}
def line_array(label, color, angle=90, gap=110, w=3, speed=40, t0=0, t1=None, op=1, dur=1.0, fade_ends=True, css=""):
    """Backdrop layer of drifting parallel lines (line-arrays trend, Dec 2 study) for bespoke backgrounds. label must carry the concept keywords.
    angle: degrees of the lines (0 = horizontal, 90 = vertical); they drift along their perpendicular at speed px/s (CSS var --T, see engine.js).
    fade_ends masks the field softly at the edges so lines never cut harshly at the frame."""
    pos = "calc(var(--T)*%dpx) 0" % speed if angle == 90 else "0 calc(var(--T)*%dpx)" % speed
    mask = "-webkit-mask-image:radial-gradient(ellipse at 50% 45%, #000 30%, transparent 78%);" if fade_ends else ""
    h = (f'<div style="position:absolute;inset:-260px;{mask}background:repeating-linear-gradient({angle}deg, {color} 0 {w}px, transparent {w}px {gap}px);'
         f'background-position:{pos}"></div>')
    return layer(h, label, t0=t0, t1=t1, op=op, dur=dur, css=css)
def draw_path(tag_attrs, stroke="#1d4e5f", w=3, dash=""):
    """SVG element attrs string that draws itself with --u (use on rect/path/circle/line): returns a style+pathLength string."""
    return f'pathLength="1000" fill="none" stroke="{stroke}" stroke-width="{w}" style="stroke-dasharray:1000;stroke-dashoffset:calc(1000*(1 - var(--u)))" {tag_attrs}'
def scatter(glyphs, n=18, seed=0, size=(30, 70), color="rgba(0,0,0,.12)", font="DejaVu Sans Mono"):
    """Generic topic-glyph field (static): n glyphs from the given topic words/symbols spread over the frame. Use only as a base; add story layers on top."""
    import random; r = random.Random(seed); h = ['<div style="position:absolute;inset:0">']
    for i in range(n):
        h.append(f'<div style="position:absolute;left:{r.randint(0,1000)}px;top:{r.randint(120,1850)}px;font-family:{font};font-size:{r.randint(*size)}px;color:{color};transform:rotate({r.randint(-18,18)}deg)">{glyphs[i % len(glyphs)]}</div>')
    return "".join(h) + "</div>"
def starts(durs_audio, lead=0.3, tail=0.5):
    """Global start second of each scene given audio lengths (matches engine timeline)."""
    out, t = [], 0.0
    for d in durs_audio: out.append(round(t, 3)); t += lead + d + tail
    return out
