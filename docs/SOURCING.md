# Sourcing: a real image when the thing itself is the subject, design everywhere else

The owner's rule, revised by him on 11 Dec 2026: a real image earns its place only when the thing itself is what the
beat is about, and design carries everything else, «عشان ميبقاش بايخ». The earlier blanket rule ("real visuals
whenever it would improve the shot") is retired: applied across a whole film it flattened the compositions and cost
more than it bought. This is still a gate, not a note: `tools/sourcing.py` checks it, `tools/lint_config.py` runs it
for every project, and every image that ships carries a provenance line.

## The rule

1. **A real image only when the thing itself is the subject.** The test is one question: will the viewer recognise
   it, or act on it? A company's mark, a product the film names, the exact screen or interface the beat is describing:
   those are the subject, and they are shown for real. Everything else, the archive, the flow, the card, the count,
   the list, is designed, because the film is talking about an idea and a photograph of an idea is decoration.
2. **A designed thing carries a one-line reason** (six words or more) saying why design is the right carrier, recorded
   in the config next to the subject. A **brand mark is the exception that never moves**: the mark itself is the
   recognition, so it comes from the official source and is never drawn, redrawn or approximated.

## In or out: the same test, both ways

| shown for real | why it is in |
| --- | --- |
| NVIDIA wordmark, Hugging Face mark | the mark is the recognition; a drawn logo is a different company |
| a product shot for a thing the viewer can go and get | the viewer acts on it, so it has to be the real object |
| the exact screen or page the beat is describing, big enough to read | the screen is the subject, and reading it is the point |
| a licence or a gate the beat is making a claim about | the claim rests on that page, so the page is the evidence |

| designed | why it is out |
| --- | --- |
| a room, an archive, a shelf of files behind the action | nothing to recognise; the room is atmosphere and design does it better |
| a dataset page shrunk to a thumbnail beside text | unreadable, so it decorates instead of informing, and decoration reads as filler |
| a generic browser or app window carrying invented content | a mock-up is honest about being a mock-up; a fake screenshot is not |
| a card, a flow, a count, a list of names the beat is talking about | the idea is the subject, not any single object |

The one-line test before any image goes in: **name the thing the viewer must recognise or act on.** If you cannot name
it, design it.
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

Kinds: `LOGO`, `SCREENSHOT`, `PRODUCT`, `PHOTO` take a file; `DESIGNED` (or its older name `DRAWN`) takes
`why_designed` instead and no file. A `LOGO` is never `DESIGNED`. A brand *name* listed as text (a chip, a licence
title) is declared `DESIGNED` with `"mark": false`: the gate refuses a brand declared `DESIGNED` without it, so a
drawn mark cannot pass as a name.

## A film built by `mk.py` declares itself too

A project that generates its own `film.html` from `mk.py` writes `config.json` in the same run: one scene per beat,
each with its `script` line, its composition file and its `subjects`. `write_config()` in those projects does it, so
the gate reads the film that was actually built, not a hand-kept list. A project with no `config.json` is not checked
at all, which is how a rule stops being a rule.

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
- a `DESIGNED` subject with no reason, or a brand mark declared `DESIGNED`;
- a project with named things and no `SOURCES.md`, or a subject with no provenance line in it.

It prints real-asset coverage as a percentage so a report can quote it, and it is a floor, not a ceiling: the detector
sees letters, the author knows the subject.

## The gate in one command

    python3 tools/sourcing.py list  projects/<name>     # what the detector finds, per beat
    python3 tools/sourcing.py check projects/<name>     # the gate (the lint runs this for every project)

Look at the image before it ships: open it at the size it will be shown. A small image that looks clean is fine; a
blurry, pixelated or watermarked one is a defect even when every number passes.

## The offer list: the owner picks, the repo guarantees the source

The owner's decision, 12 Dec 2026: «هو بيختار إيه اللي يدخل، وأنا اللي أضمن إن الأصل من المصدر الرسمي والرخصة
سليمة. يعني الجيت يمنع أي أصل من مصدر مش موثّق، والاختيار ليه.» The pick is his; the provenance is the repo's.

The flow, in order:

1. `python3 tools/offer.py projects/<p>` reads the beats, prints a numbered list of the things that could be shown
   for real, and writes `content/offer.json`. At most **five** items, fewer when the film does not need five.
2. The list goes to him **as a numbered text list, not as an image**. Each line says what the thing is, and which
   beat it belongs to.
3. He answers with numbers. `python3 tools/apply_choice.py projects/<p> --pick 1,3 --decline 2` records them in
   `content/choices.json`. A pick lands as `status: "requested"`, a thing asked for but not yet in hand.
4. A `requested` subject **fails the sourcing gate**: `tools/sourcing.py` refuses the build until the file arrives
   with its source, licence and date (`apply_choice.py --sourced N --file … --source … --licence … --date …`). A
   request cannot quietly disappear between the conversation and the film.
5. Anything he did not pick stays designed and keeps its one-line reason (`declined` in `choices.json`). "He did not
   pick it" is not the same as "nobody decided".
6. `mk.py` merges `choices.json` into the config's subjects at build time (`with_choices`), so the film the gates
   check is the film he chose.

## The library and its cap

The library lives in the repo, so an asset that ships is an asset anyone can re-render. The owner set the ceiling
(12 Dec 2026): «المكتبة في الريبو، بشرط سقف: كل أصل لحد ٢ ميجا، ماركات وشاشات بس (مفيش فيديو)، وكل ملف معاه سجله
(مصدر، رخصة، تاريخ، sha256).»

- `library/assets/marks/` and `library/assets/screens/`, one file plus one `<id>.json` record per asset.
- 2 MB per asset, images only, no video. `tools/asset_add.py` enforces all three and refuses the rest.
- Every record carries source URL, licence, date, sha256, pixel size and what it is used for. `SOURCES.md` is the
  human-readable index, appended on every add.
- A subject may point at the library instead of a project path (`"lib": "<id>"`); `sourcing.py` resolves it through
  the record, so the licence that ships is the licence recorded.
