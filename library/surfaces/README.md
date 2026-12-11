# Screen surfaces

Five surfaces a film can drop into a phone screen, taken out of the trial build the owner approved on 2026-12-11.
One module, no dependencies: `surfaces.py` returns markup, `CSS` is the stylesheet, `icon(name)` inlines a vendored
Lucide file.

    from surfaces import player, app_card, browser_window, account_sheet, library_rows, CSS, icon
    python3 library/surfaces/surfaces.py --demo /tmp/surfaces_demo.html    # all five on one page

| surface | call | what it always carries |
| --- | --- | --- |
| video screen | `player(title, length, progress, ad=, skip=)` | thumbnail, play mark, title, length, progress line; the ad strip and the skip chip sit over that same thumbnail |
| app card | `app_card(name, size, button=)` | icon, name, size, action |
| browser window | `browser_window(path, name, size, button=, fill=)` | address bar with a path, file name, size, download, install fill |
| account sheet | `account_sheet(title, initial, account, sub, button=)` | avatar, account name, which account, button, the "done" chip |
| library row | `library_rows([{name, meta, progress, on, glyph}])` | thumbnail, name, length and size on every row, the row's own progress |

## The arrival contract

A surface is inserted complete. Anything that moves inside it carries `data-t` (seconds after the surface's own
arrival) and the film's clock turns that into `.on`. **The element animates itself, never its parent**: a transform
on the wrapper moves a positioned child out of its place, which is how the skip chip and the "no ads" chip left the
thumbnail in the first build. `library_rows` refuses an empty list, because a list surface with no rows is the empty
surface the style forbids.

Every argument is copy the caller supplies. Nothing here knows what a film is about, and no string from the trial
build is baked in - the five surfaces are the approved *forms*, not that film's content.

## What is not here, and why

- **The beats.** Which surface a beat gets comes from its own line (`docs/STYLE_LOCK.md`, clause 3). The module has
  five forms, not a schedule.
- **The film's copy, script and timings.** They stay in the project that made them.
- **The composition around the surface** - headline, caption band, phone shell, ground. That is the stage, and it is
  already in `library/stage/`.

## Assets

`library/assets/fonts/` holds Cairo Black, Noto Kufi Arabic Bold and DejaVu Sans Mono Bold; the module's own
`FACES` block points at them. `library/assets/icons/` is the pinned Lucide set (ISC, licence alongside). `clock.svg`
was added with this module - the trial build needed it for the skip chip and the library set did not have it yet.

## Provenance

Geometry, colours and radii are the approved geometry of the trial build (2026-12-11, «تمام جدا»), moved into
arguments. `docs/STYLE_LOCK.md` carries the rule the surfaces exist to satisfy: no surface appears empty or
near-empty, on any frame.
