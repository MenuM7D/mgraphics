#!/usr/bin/env python3
"""Turn the owner's picks from the offer list into declarations, and hold the film until they are sourced.

    python3 tools/apply_choice.py projects/nvidia72_pre --pick 1,3     # he picked 1 and 3
    python3 tools/apply_choice.py projects/nvidia72_pre --pick none    # he picked nothing
    python3 tools/apply_choice.py projects/nvidia72_pre --sourced 1 --file lib:nvidia-mark

The picks are written to `content/choices.json`, which the project's build reads and merges into the subjects it
declares. A pick starts as `status: "requested"` and the sourcing gate refuses to ship a film that still carries one:
a request the owner made cannot quietly disappear. When the asset exists, `--sourced` fills the file and flips it.

The gate guarantees the source and the licence (owner, 12 Dec 2026); the pick only decides what goes in.
"""
import argparse
import json
import sys
from pathlib import Path


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--pick", help="comma separated numbers from content/offer.json, or 'none'")
    ap.add_argument("--sourced", help="comma separated numbers to mark as sourced")
    ap.add_argument("--file", help="asset for --sourced: a project path or lib:<id>")
    ap.add_argument("--source", default="")
    ap.add_argument("--licence", default="")
    ap.add_argument("--date", default="")
    a = ap.parse_args(argv)
    pdir = Path(a.project)
    offer_p = pdir / "content" / "offer.json"
    if not offer_p.exists():
        raise SystemExit("no content/offer.json: run tools/offer.py first")
    offers = {c["n"]: c for c in load(offer_p)["offers"]}
    choices_p = pdir / "content" / "choices.json"
    choices = load(choices_p) if choices_p.exists() else {"picked": [], "declined": []}

    if a.pick:
        nums = [] if a.pick.strip().lower() in ("none", "مفيش", "0") else \
            [int(x) for x in a.pick.replace("،", ",").split(",") if x.strip().isdigit()]
        unknown = [n for n in nums if n not in offers]
        if unknown:
            raise SystemExit("not in the offer list: %s" % unknown)
        choices["picked"] = [{"n": n, "beat": offers[n]["beat"], "thing": offers[n]["thing"],
                              "kind": offers[n]["kind"], "replaces": offers[n]["replaces"],
                              "status": "requested"} for n in nums]
        choices["declined"] = [{"n": n, "thing": c["thing"], "why_designed": c["why"]}
                               for n, c in offers.items() if n not in nums]

    if a.sourced:
        nums = [int(x) for x in a.sourced.replace("،", ",").split(",") if x.strip().isdigit()]
        for c in choices.get("picked", []):
            if c["n"] in nums:
                c["status"] = "sourced"
                c["file"] = a.file or ""
                c["source"] = a.source
                c["licence"] = a.licence
                c["date"] = a.date

    choices_p.parent.mkdir(exist_ok=True)
    choices_p.write_text(json.dumps(choices, ensure_ascii=False, indent=1), encoding="utf-8")
    req = [c for c in choices.get("picked", []) if c["status"] == "requested"]
    print("%s: %d picked, %d still unsourced, %d declined"
          % (pdir.name, len(choices.get("picked", [])), len(req), len(choices.get("declined", []))))
    for c in req:
        print("  ! %s is requested and not sourced: the sourcing gate will refuse the film" % c["thing"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
