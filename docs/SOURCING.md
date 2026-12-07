# Sourcing: a film shows the real thing, and says where it came from

The owner's rule, ported from the m7d-character repo (its `AGENTS.md` "Real images first", owner Nov 30, and
`docs/SHOT_PLANNING.md`) and made live here: this is a gate, not a note. `tools/sourcing.py` is the checker and
`tools/lint_config.py` runs it for every project, so a film that names something without a real image and a provenance
line cannot pass the gates.

## The rule

1. **Anything the film talks about is shown for real.** A tool, a product, a company, a model, a benchmark, a place, a
   person: use a real image from a real source. Real beats drawn every time, because a real screenshot or a real mark
   is what makes a claim believable and a drawn stand-in costs recognition.
2. **A drawn stand-in needs a written reason** that no real source exists, twelve words or more, recorded in the config
   next to the subject. The one place a drawn stand-in is always wrong is a brand logo: the mark itself is the
   recognition, so the mark comes from the official source.
3. **Every sourced image carries a provenance line in the project's `SOURCES.md`**: name, kind, file, source URL,
   licence, capture date, and where it appears. A URL in a config field is not the record; `SOURCES.md` is.
4. **Free and permissive only**: public domain, CC0, CC-BY with credit, a brand's own press kit or the mark used as the
   mark itself, Wikimedia Commons terms. No paid stock, no watermark-stock domains, never a screenshot with someone
   else's private data in it.
5. **Search widely before settling**: the official site or press kit first, then Wikimedia Commons, Simple Icons, the
   app-store icon, a live screenshot of the page itself. If a source blocks the browser, use the next source; never
   work around a block.

## How a beat declares it

In `projects/<name>/config.json`, on the beat:

```json
"subjects": [
  {"name": "Claude", "kind": "LOGO", "file": "img/claude-mark.svg",
   "source": "https://www.anthropic.com/", "licence": "trademark, shown as the mark itself",
   "date": "2026-12-08", "shown_px": [220, 220]},
  {"name": "MMLU", "kind": "SCREENSHOT", "file": "img/mmlu-leaderboard.png",
   "source": "https://paperswithcode.com/sota/...", "licence": "CC-BY 4.0 (paper table, screenshot)",
   "date": "2026-12-08", "shown_px": [760, 494]}
]
```

Kinds: `LOGO`, `SCREENSHOT`, `PRODUCT`, `PHOTO`, `DRAWN`. A `DRAWN` subject needs `why_drawn` instead of a file.

And in `projects/<name>/SOURCES.md`, one line per subject:

```
- Claude | LOGO | img/claude-mark.svg | https://www.anthropic.com/ | trademark, shown as the mark itself | 2026-12-08 | beat 2, 220x220
```

Images live in `projects/<name>/img/` and are committed with the film, so the film can be rebuilt from the repo.

## What the gate refuses

- a named thing in a beat's script, caption or frame text that no subject declares (the detector reads capitalised Latin
  words and the brand list in `tools/brands.txt`; `tools/sourcing_allow.txt` holds the words that are the language of
  the medium, like HTML or API, and adding a product there to silence the gate is the abuse this list is written against);
- a declared subject whose file is missing, is under 1 KB, or is not an image;
- an image that is declared but never used by the beat it belongs to: planned is not shipped;
- a missing source URL, licence or capture date;
- a `DRAWN` subject with no twelve-word reason;
- a project with named things and no `SOURCES.md`, or a subject with no provenance line in it.

It prints real-asset coverage as a percentage so a report can quote it, and it is a floor, not a ceiling: the detector
sees letters, the author knows the subject.

## The gate in one command

    python3 tools/sourcing.py list  projects/<name>     # what the detector finds, per beat
    python3 tools/sourcing.py check projects/<name>     # the gate (the lint runs this for every project)

Look at the image before it ships: open it at the size it will be shown. A small image that looks clean is fine; a
blurry, pixelated or watermarked one is a defect even when every number passes.
