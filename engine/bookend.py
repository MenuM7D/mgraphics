"""The fixed bookend frame and its measured parts (owner ruling Dec 5, relayed by main; docs/COORDINATE_SHEET.md).

Every number here is measured from the rebuilt claude_skills master the owner confirmed, not invented:
white type directly on the wall with no plate, one accent phrase, the white starburst mark, the channel pill,
the white mesh3arf panel with the real logo, the cards motif. The intro and outro are never plain chips on the
content background; gate BOOKEND-FRAME (tools/bookend_frame_check.py) refuses a build that does not use this frame.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / 'assets' / 'brand' / 'logo_profile.png'
ACCENT = "#8fe0d4"      # the channel teal accent (reference: the "Claude Code" line)
WHITE = "#FFFFFF"
PILL_BG = "rgba(10,36,51,.85)"
PILL_EDGE = "#e8735a"
PANEL_BG = "rgba(245,240,232,.96)"
PANEL_INK = "#241734"


def stage_logo(build_dir):
    """Copy the real channel logo into the build dir so html elements can reference it as brand_logo.png."""
    import shutil
    d = Path(build_dir) / 'brand_logo.png'
    shutil.copyfile(LOGO, d); return d.name


def bg_layer(kit, t0, t1, paper, keyline, label):
    """A plain field behind a bookend window (used only when a project has no built set to sit in front of)."""
    h = (f'<div style="position:absolute;inset:0;background:{paper}"></div>'
         f'<div style="position:absolute;left:38px;top:38px;right:38px;bottom:38px;'
         f'border:6px solid {keyline};border-radius:30px"></div>')
    return kit.layer(h, label, t0=t0, t1=t1, fi=0.35, fo=0.35)


def headline(lines, accent, font, y=250, fs=64, t0=0.0, t1=99):
    """Clean white type directly on the wall, centred lines, one phrase in the channel accent.
    No plate, no box, no border (measured from the rebuilt master: hook block y 269-466, x 170-878)."""
    out = []
    for t in lines:
        if accent and accent in t:
            t = t.replace(accent, f'<span style="color:{ACCENT}">{accent}</span>', 1)
        out.append(f'<div style="width:960px;text-align:center;direction:rtl;font:900 {fs}px {font};'
                   f'color:{WHITE};line-height:1.24;text-shadow:0 6px 0 rgba(0,0,0,.55)">{t}</div>')
    return {"type": "html", "role": "set", "set_label": f"bookend frame headline: {' / '.join(lines)}",
            "rect": [60, y, 960, int(fs * 1.24) * len(lines) + 16], "show": [t0, t1], "at": t0,
            "states": [{"from": 0, "html": ''.join(out)}], "style": ""}


def caption_line(lines, accent, font, y=320, fs=58, t0=0.0, t1=99, ink="#2B2A26", edge="#FFFFFF",
                 accent_col="#e8735a", plate="#FFFFFF", tilt=-1.2):
    """Mode B bookend line: the SAME words at the SAME y band as mode A, drawn in our own caption treatment -
    die-cut white plate, ink type, one accent phrase in coral, a slight sticker tilt. Only the drawing changes."""
    inner = []
    for t in lines:
        if accent and accent in t:
            t = t.replace(accent, f'<span style="color:{accent_col}">{accent}</span>', 1)
        inner.append(f'<div style="direction:rtl;font:900 {fs}px {font};color:{ink};line-height:1.28;'
                     f'white-space:nowrap">{t}</div>')
    html = (f'<div style="display:inline-block;transform:rotate({tilt}deg);background:{plate};'
            f'border:10px solid {edge};border-radius:26px;padding:14px 34px;'
            f'box-shadow:0 12px 26px rgba(0,0,0,.45)">' + ''.join(inner) + '</div>')
    return {"type": "html", "role": "set", "set_label": f'bookend frame headline (caption mode): {" / ".join(lines)}',
            "rect": [60, y, 960, int(fs * 1.28) * len(lines) + 60], "show": [t0, t1], "at": t0,
            "states": [{"from": 0, "html": f'<div style="width:960px;text-align:center">{html}</div>'}], "style": ""}


def starburst(x=150, y=600, size=240, t0=0.5, t1=99, label="the channel starburst"):
    """The subject mark: a white 16-point starburst, mid-left (measured 150,600,240,240).
    Drawn as a CSS clip-path on a plain div: an svg-only html element does not paint through the engine's
    element host, which is what made the mark vanish while its box was still reserved."""
    import math
    pts = []
    for i in range(16):
        r = 58 if i % 2 == 0 else 24
        a = math.pi * i / 8 - math.pi / 2
        pts.append(f"{50 + r * math.cos(a) / 1.2:.2f}% {50 + r * math.sin(a) / 1.2:.2f}%")
    poly = "polygon(" + ",".join(pts) + ")"
    html = (f'<div style="width:{size}px;height:{size}px;background:#ffffff;clip-path:{poly};'
            f'-webkit-clip-path:{poly};filter:drop-shadow(0 8px 12px rgba(0,0,0,.55))"></div>')
    return {"type": "html", "role": "set", "set_label": f"bookend frame mark: {label}",
            "rect": [x, y, size, size], "show": [t0, t1], "at": t0,
            "states": [{"from": 0, "html": html}], "style": ""}


def pill(text="mesh3arf.official", y=465, w=330, h=80, t0=0.0, t1=99):
    """The channel pill: dark teal, coral border, coral text (measured x 360-690, y 465-545). Constant."""
    x = (1080 - w) // 2
    html = (f'<div style="width:{w}px;height:{h}px;box-sizing:border-box;background:{PILL_BG};'
            f'border:3px solid {PILL_EDGE};border-radius:{h//2}px;display:flex;align-items:center;'
            f'justify-content:center;font:900 21px DejaVu Sans,sans-serif;color:{PILL_EDGE};'
            f'letter-spacing:.5px">{text}</div>')
    return {"type": "html", "role": "set", "set_label": "bookend frame channel pill: mesh3arf.official",
            "rect": [x, y, w, h], "show": [t0, t1], "at": t0,
            "states": [{"from": 0, "html": html}], "style": ""}


def channel_panel(img, y=520, x=210, w=660, h=300, t0=1.0):
    """The mesh3arf official card: cream rounded panel, the REAL logo, the word pair (measured 210,520,660,300)."""
    html = (f'<div style="display:flex;align-items:center;gap:28px;background:{PANEL_BG};border-radius:34px;'
            f'padding:22px 30px;box-shadow:0 16px 34px rgba(0,0,0,.5);box-sizing:content-box">'
            f'<img src="{img}" width="200" height="200" style="border-radius:44px">'
            f'<div style="font:900 56px DejaVu Sans;color:{PANEL_INK};line-height:1.1;text-align:left">mesh3arf'
            f'<br><span style="font-size:44px;color:{PILL_EDGE}">official</span></div></div>')
    return {"type": "html", "role": "set", "set_label": "bookend frame channel panel: the real mesh3arf logo",
            "rect": [x, y, w, h], "show": [t0, 99], "at": t0, "anim": "pop",
            "states": [{"from": 0, "html": html}], "style": ""}


def line_motif(cols, x=30, y=360, w=92, h=100, gap=22):
    """The video's own small motif on the outro's left edge: its line of cards, all pinned and checked."""
    cards = ""
    for i, col in enumerate(cols[:1]):   # one card, clean: the stack read as a pile and clipped the edge
        cy = y + i * (h + gap)
        cards += (f'<g transform="rotate({[-1.2,0.8,-0.8,1.2][i % 4]} {x+w/2} {cy+h/2})">'
                  f'<rect x="{x}" y="{cy}" width="{w}" height="{h}" rx="7" fill="{col}"/>'
                  f'<rect x="{x}" y="{cy}" width="{w}" height="22" rx="7" fill="#00000022"/>'
                  f'<circle cx="{x+w/2}" cy="{cy+11}" r="6" fill="#d8a24a"/>'
                  f'<text x="{x+w/2}" y="{cy+58}" text-anchor="middle" font-family="DejaVu Sans,sans-serif" font-size="22" font-weight="900" fill="#ffffff">{i+1}/{len(cols)}</text>'
                  f'<path d="M{x+28} {cy+86} l14 16 l28 -32" fill="none" stroke="#ffffff" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>')
    svg = (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;left:0;top:0" xmlns="http://www.w3.org/2000/svg">'
           f'<path d="M{x-6} {y-40} H{x+104}" stroke="#d8a24a" stroke-width="8" stroke-linecap="round"/><circle cx="{x+104}" cy="{y-40}" r="9" fill="#d8a24a"/>'
           f'<path d="M{x+w/2} {y-40} V{y + len(cols) * (h + gap)}" stroke="#e9dcc0" stroke-opacity=".55" stroke-width="3"/>' + cards + '</svg>')
    return {"type": "html", "role": "set", "set_label": "bookend frame side motif: the sentence cards, all pinned",
            "rect": [0, 0, 1080, 1920], "show": [0, 99], "at": 0,
            "states": [{"from": 0, "html": svg}], "style": ""}
