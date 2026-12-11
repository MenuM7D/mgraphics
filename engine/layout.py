"""Geometry from one file.

A beat never types a position. `layout.json` holds the frame, the safe area, the column grid, the baseline and the
named slots; this module resolves a slot to physical pixels and writes the placement CSS into the beat's own <style>
between its LAYOUT markers.

    python3 engine/layout.py projects/mesh3arf_reel_achird --write    rewrite every marked block
    python3 engine/layout.py projects/mesh3arf_reel_achird --check    exit 1 if a block is out of date
    python3 engine/layout.py projects/mesh3arf_reel_achird --report   what resolves on the grid and what does not

Column 1 is the rightmost column, because the film is RTL. The CSS keeps `inset-inline-start`, the property the beats
already used: in an RTL container it anchors the right edge, so a shrinking element grows toward the left on its own.
Physical `left` is computed for measurement only.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

BEGIN = "/* LAYOUT:BEGIN beat %d"
END = "/* LAYOUT:END */"


def load(project):
    pdir = Path(project) if Path(project).is_absolute() else ROOT / project
    lay = json.loads((pdir / "layout.json").read_text(encoding="utf-8"))
    style = json.loads((pdir / "style.json").read_text(encoding="utf-8"))
    return pdir, lay, style


def col_width(lay):
    safe = lay["safe"]
    content = lay["frame"]["w"] - safe["left"] - safe["right"]
    n = lay["columns"]["count"]
    return (content - lay["columns"]["gutter"] * (n - 1)) / n


def cell(lay, col=1, span=1, row=None, rows=None, px=None, width_px=None):
    """One slot to physical pixels. col 1 is the right edge of the safe area."""
    safe = lay["safe"]
    cw = col_width(lay)
    g = lay["columns"]["gutter"]
    width = width_px if width_px is not None else span * cw + (span - 1) * g
    inset = safe["left"] + (col - 1) * (cw + g)
    height = px if px is not None else (rows * lay["baseline_px"] if rows else None)
    top = (row - 1) * lay["baseline_px"] if row else None
    return {"left": lay["frame"]["w"] - inset - width, "inset": inset, "top": top,
            "width": width, "height": height, "col": col, "span": span, "row": row, "rows": rows}


def resolve(lay, entry):
    slot = lay["slots"][entry] if isinstance(entry, str) else entry
    if any(k.startswith("px_") for k in slot):
        # a slot measured in percentages of the frame and resolved to px by whoever wrote the sheet
        W = lay["frame"]["w"]
        left = slot.get("px_left")
        right = slot.get("px_right", slot.get("px_right_edge"))
        width = (right - left) if (left is not None and right is not None) else slot.get("px_w")
        return {"left": left, "inset": W - right, "top": slot.get("px_top"), "width": width,
                "height": slot.get("px_h"), "col": None, "span": None, "row": None, "rows": None}
    return cell(lay, **{k: v for k, v in slot.items()
                        if k in ("col", "span", "row", "rows", "px", "width_px")})


def type_px(style, role):
    ts = style.get("type_scale") or {}
    fonts = style.get("fonts") or {}
    if role in ("hero", "small", "chip"):
        return ts.get(role + "_px") or (fonts.get(role) or {}).get("size_px")
    return (fonts.get(role) or {}).get("size_px") or ts.get(role + "_px")


def decl_rule(sel, decls):
    return "%s { %s; }" % (sel, "; ".join("%s: %s" % (k, v) for k, v in decls))


def css_for(lay, style, beat_no, beat):
    out = [BEGIN % beat_no + " - engine/layout.py wrote this from layout.json; edit the slots, not these lines. */"]
    shared = lay.get("shared") or {}
    if beat_no in (shared.get("applies_to") or []):
        for row in shared.get("rects", []):
            out.append(decl_rule(row["sel"], row["decls"]))
        for sel, px in (shared.get("type") or {}).items():
            out.append("%s { font-size: %s; }" % (sel if sel[0] in ".#" else "." + sel, px))
    for row in beat.get("rects", []):
        out.append(decl_rule(row["sel"], row["decls"]))
    for sel, px in (beat.get("type") or {}).items():
        out.append("%s { font-size: %s; }" % (sel if sel[0] in ".#" else "." + sel, px))
    for eid, entry in beat.get("place", {}).items():
        r = resolve(lay, entry)
        parts = ["position: absolute", "inset-inline-start: %gpx" % r["inset"]]
        if r["top"] is not None:
            parts.append("top: %gpx" % r["top"])
        if r["width"] is not None:
            parts.append("width: %gpx" % r["width"])
        if r["height"] is not None:
            parts.append("height: %gpx" % r["height"])
        out.append("#%s { %s; }" % (eid, "; ".join(parts)))
    for sel, role in beat.get("type_roles", {}).items():
        px = type_px(style, role)
        if px is None:
            raise SystemExit("layout: no size for type role %r in style.json" % role)
        out.append("%s { font-size: %gpx; }" % (sel if sel[0] in ".#" else "." + sel, px))
    out.append(END)
    return "\n  ".join(out)


def block_span(text, beat_no):
    a = text.find(BEGIN % beat_no)
    if a < 0:
        raise SystemExit("layout: beat %d has no LAYOUT markers" % beat_no)
    b = text.find(END, a)
    if b < 0:
        raise SystemExit("layout: beat %d has an unclosed LAYOUT block" % beat_no)
    return a, b + len(END)


def write(project, check=False):
    pdir, lay, style = load(project)
    stale = []
    for no in sorted(lay.get("beats", {}), key=int):
        beat = lay["beats"][no]
        p = pdir / beat["comp"]
        text = p.read_text(encoding="utf-8")
        a, b = block_span(text, int(no))
        new = text[:a] + css_for(lay, style, int(no), beat) + text[b:]
        if new != text:
            stale.append(no)
            if not check:
                p.write_text(new, encoding="utf-8")
    if check:
        if stale:
            print("layout: out of date in beat(s) %s - run --write" % ", ".join(stale))
            return 1
        print("layout: every marked block matches layout.json")
        return 0
    print("layout: wrote beat(s) %s" % (", ".join(stale) if stale else "nothing (already current)"))
    return 0


def report(project):
    pdir, lay, style = load(project)
    cw = col_width(lay)
    base = lay["baseline_px"]
    on, off = 0, []
    print("grid: %d columns of %gpx, baseline %dpx, safe area %d/%d"
          % (lay["columns"]["count"], cw, base, lay["safe"]["left"], lay["safe"]["right"]))
    print("%-5s %-14s %-7s %-7s %-10s %s" % ("beat", "element", "left", "top", "size", "grid"))
    for no in sorted(lay.get("beats", {}), key=int):
        for eid, entry in lay["beats"][no].get("place", {}).items():
            r = resolve(lay, entry)
            slot = lay["slots"][entry] if isinstance(entry, str) else entry
            notes = []
            if abs(r["inset"] - lay["safe"]["left"]) > 0.5:
                notes.append("inset off the safe edge")
            if slot.get("px_w") or slot.get("px_h") or any(k.startswith("px_") for k in slot):
                notes.append("sheet slot, measured in percent of frame")
            elif "width_px" in slot:
                notes.append("width override: %s" % (slot.get("width_note") or "declared"))
            elif abs(r["width"] / cw - round(r["width"] / cw)) > 0.02:
                notes.append("width is not a whole number of columns")
            if r["top"] is not None and abs(r["top"] / base - round(r["top"] / base)) > 0.02:
                notes.append("top is not on the baseline")
            size = "%gx%s" % (r["width"], ("%g" % r["height"]) if r["height"] is not None else "auto")
            print("%-5s %-14s %-7g %-7s %-10s %s" % (no, "#" + eid, r["left"],
                                                      "%g" % r["top"] if r["top"] is not None else "-",
                                                      size, "ok" if not notes else "; ".join(notes)))
            if notes:
                off.append((no, eid, notes))
            else:
                on += 1
    print("\n%d on the grid, %d declared exception(s)" % (on, len(off)))
    return 0


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    project = ([a for a in args if not a.startswith("--")] or ["projects/mesh3arf_reel_achird"])[0]
    if "--check" in args:
        raise SystemExit(write(project, check=True))
    if "--report" in args:
        raise SystemExit(report(project))
    raise SystemExit(write(project))
