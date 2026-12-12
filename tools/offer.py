#!/usr/bin/env python3
"""Offer the owner the real images a film could carry, before anything is built.

The list is not invented: it comes from the film itself. For every beat we look at what the beat names and what it
draws, and a candidate is a thing that has a real referent the viewer would recognise or act on - a mark, a product,
a page. The owner picks by number; the pick becomes a declaration in config.json (tools/apply_choice.py), and the
sourcing gate refuses to ship a pick that was never sourced.

    python3 tools/offer.py projects/nvidia72_pre            # writes content/offer.json, prints the list
    python3 tools/offer.py projects/nvidia72_pre --max 3

Rules from the owner (12 Dec 2026): five items at most, fewer when the film does not need them; the list is numbered
text, not an image; he picks what goes in, and the gate guarantees the source and the licence.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sourcing

SCREENISH = re.compile(r'class="[^"]*\b(win|card|dcard|shot|lic|lic2|screen|ph|ask|sheet|list)\b', re.I)
PAGE_WORDS = re.compile(r'(صفحة|رخصة|اتفاقية|موقع|شاشة|بطاقة|كارت|page|licen[cs]e|agreement|site)', re.I)


def beat_surfaces(html):
    """What the beat draws: a screen-like surface is where a real page could stand instead of a mock-up."""
    return sorted(set(m.group(1).lower() for m in SCREENISH.finditer(html or "")))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--max", type=int, default=5)
    a = ap.parse_args(argv)
    pdir = Path(a.project)
    cfg = json.loads((pdir / "config.json").read_text(encoding="utf-8"))
    brands = sourcing.brand_list()
    allow = sourcing.allow_list()

    out, seen = [], set()
    for i, scene in enumerate(cfg.get("scenes") or [], start=1):
        comp = scene.get("comp") or ""
        html = (pdir / comp).read_text(encoding="utf-8") if comp and (pdir / comp).exists() else ""
        surfaces = beat_surfaces(html)
        text = sourcing.plain(html) + " " + (scene.get("text") or "")
        page_surfaces = [x for x in surfaces if x in ("dcard", "lic", "lic2", "screen", "shot", "ph")]
        page_beat = bool(page_surfaces) and bool(PAGE_WORDS.search(text))
        names = [str(x.get("name", "")).strip().lower() for x in scene.get("subjects") or []]
        offered_page = False
        for sub in scene.get("subjects") or []:
            name = str(sub.get("name", "")).strip()
            kind = str(sub.get("kind", "")).strip().upper()
            key = name.lower()
            if not name or kind != "DESIGNED" or key in seen:
                continue
            is_brand = key in brands
            if is_brand:
                seen.add(key)
                out.append({"beat": i, "what": "لوجو %s" % name, "thing": name, "kind": "LOGO",
                            "replaces": "الاسم في %s" % ("كارت " + surfaces[0] if surfaces else "البيت"),
                            "why": "العلامة نفسها هي اللي المشاهد بيعرفها"})
            elif (page_beat and not offered_page and len(name.split()) <= 3
                  and not any(o != key and o.startswith(key) for o in names)):
                seen.add(key)
                offered_page = True
                out.append({"beat": i, "what": "صفحة %s الحقيقية" % name, "thing": name, "kind": "SCREENSHOT",
                            "replaces": "كارت %s في بيت %d" % (page_surfaces[0], i),
                            "why": "الصفحة هي الدليل اللي البيت بيبني عليه"})
        # a page the beat draws as a surface, when the beat is talking about a site we can actually capture
        for b in sorted(brands):
            head = b.split()[0]
            if not surfaces or head not in text.lower() or ("page:" + b) in seen:
                continue
            if not any(str(s.get("name", "")).lower() == b and str(s.get("kind", "")).upper() == "LOGO"
                       for s in scene.get("subjects") or []):
                continue
            if not PAGE_WORDS.search(text) and "hugging" not in b:
                continue
            seen.add("page:" + b)
            out.append({"beat": i, "what": "شاشة صفحة %s" % b, "thing": b, "kind": "SCREENSHOT",
                        "replaces": "الصفحة المصمّمة في بيت %d" % i,
                        "why": "البيت بيوصف الصفحة، فالشاشة الحقيقية هي اللي بتصدّقه"})
    # a brand first, then the pages, and never more than the owner asked to see
    out.sort(key=lambda c: (0 if c["kind"] == "LOGO" else 1, c["beat"]))
    out = out[:a.max]
    for n, c in enumerate(out, start=1):
        c["n"] = n
    (pdir / "content").mkdir(exist_ok=True)
    (pdir / "content" / "offer.json").write_text(
        json.dumps({"film": cfg.get("film"), "max": a.max, "offers": out}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    if not out:
        print("لا يوجد مرشح: كل حاجة في الفيلم تصميم، ومفيش اسم بيستاهل صورة حقيقية.")
        return 0
    print("إيه اللي ينفع يبقى صورة حقيقية في الفيلم ده (%d بنود):" % len(out))
    for c in out:
        print("  %d. %s — %s. %s." % (c["n"], c["what"], c["replaces"], c["why"]))
    print("\nرد بالأرقام (مثال: ١ و٣) أو \"مفيش\".")
    return 0


if __name__ == "__main__":
    sys.exit(main())
