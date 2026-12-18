#!/usr/bin/env python3
"""The attention-standard motion grammar: one event, three waves, and a mass floor.

The eleven film gates measure a delivered file, and the two films in the repo failed them for the same reason: the
motion was a 16 ms pop of one element at a time. This module is the grammar a film is built from instead, and it is
enforced where the film is built rather than only measured afterwards.

An event is four steps, in this order:

  1. move    the group that carries the beat travels into place: 120-160 ms, cubic-bezier(.16,1,.3,1)
  2. hold    120-160 ms of stillness, so the arrival is seen
  3. wave    3-6 items enter, each 60-90 ms after the one before, each 220-320 ms long
  4. settle  200-400 ms in which nothing moves

The mass floor is part of the event, not a hope: an event names the elements it moves, and an event that moves fewer
than three of them is refused. A reorder is its own kind: items trade places over a long distance on
cubic-bezier(.4,0,.2,1), and it also has to carry three or more.

    from engine import motion3
    ev = motion3.event("wave", t=3.4, group="#card1", items=["#n1", "#n2", "#n3"], travel=(0, 90))
    motion3.validate(ev)          # raises MotionGrammarError naming what is off
    entries = ev["entries"]       # what the film's timeline plays

Every duration is a number in milliseconds, because the gates measure seconds and a film should not have to convert.
"""
ENTER = [0.16, 1.0, 0.3, 1.0]
REORDER = [0.4, 0.0, 0.2, 1.0]
# STATE is for a change that is not an arrival: a colour landing, a wash covering a group, an item drifting into
# place. It eases at both ends, so the change is spread across its whole window instead of landing in the first
# tenth of a second - the difference between a move and a pop that the entrance gate measures.
STATE = [0.33, 0.0, 0.67, 1.0]

MOVE_MS = (120, 160)
HOLD_MS = (120, 160)
GAP_MS = (60, 90)
ITEM_MS = (220, 320)
SETTLE_MS = (200, 400)
MASS_FLOOR = 3
MAX_WAVE = 6


class MotionGrammarError(Exception):
    pass


def event(kind, t, group=None, items=(), move_ms=140, hold_ms=140, gap_ms=75, item_ms=270, settle_ms=300,
          travel=(0.0, 84.0), item_travel=(0.0, 54.0), item_scale=(0.88, 1.0), fade=True, label=None):
    """One event, as the timeline entries that play it.

    kind     "wave" (an entrance), "reorder" (items trade places), "wash" (a colour lands on a group)
    t        when the move starts, in seconds
    group    the selector that carries the beat; it moves as one thing, so its contents move with it
    items    what enters (wave), what moves (reorder), or what is covered (wash); three or more
    """
    items = list(items)
    ev = {"kind": kind, "t": round(float(t), 3), "group": group, "items": items, "label": label,
          "move_ms": move_ms, "hold_ms": hold_ms, "gap_ms": gap_ms, "item_ms": item_ms, "settle_ms": settle_ms,
          "entries": []}
    t_move = float(t)
    t_hold = t_move + move_ms / 1000.0
    t_wave = t_hold + hold_ms / 1000.0
    ev["t_move"], ev["t_wave"] = round(t_move, 3), round(t_wave, 3)

    if kind == "wash":
        # the colour lands last: a filled shape over the group, growing from its own centre
        ev["entries"].append({"s": group + " .wash", "t": round(t_move, 3), "d": item_ms / 1000.0, "e": STATE,
                              "p": {"o": [0.0, 1.0], "s": [0.94, 1.0]}})
        ev["t_end"] = round(t_move + (item_ms + settle_ms) / 1000.0, 3)
        return ev

    ease = STATE if kind == "wave" else REORDER
    if kind == "reorder":
        # the trade: every item travels its own long distance, the last one leaves as the first arrives
        for i, sel in enumerate(items):
            d = (gap_ms / 1000.0) * i
            ev["entries"].append({"s": sel, "t": round(t_move + d, 3), "d": item_ms / 1000.0, "e": REORDER,
                                  "p": {"x": [travel[0], 0.0], "y": [travel[1], 0.0],
                                        "s": [item_scale[0], item_scale[1]]}})
        ev["t_end"] = round(t_move + (gap_ms * max(0, len(items) - 1)) / 1000.0 + item_ms / 1000.0, 3)
        return ev

    # a wave: the group arrives, holds, then its items enter one after another
    if group:
        ev["entries"].append({"s": group, "t": round(t_move, 3), "d": move_ms / 1000.0, "e": ENTER,
                              "p": {"x": [travel[0], 0.0], "y": [travel[1], 0.0], "o": [0.0, 1.0]}})
    for i, sel in enumerate(items):
        d = (hold_ms + gap_ms * i) / 1000.0
        props = {"y": [item_travel[1], 0.0], "s": [item_scale[0], item_scale[1]]}
        entry = {"s": sel, "t": round(t_move + d, 3), "d": item_ms / 1000.0, "e": ease, "p": props}
        if fade:
            props["o"] = [0.0, 1.0]
            entry["lin"] = ["o"]
        ev["entries"].append(entry)
    ev["t_end"] = round(t_move + (hold_ms + gap_ms * max(0, len(items) - 1) + item_ms) / 1000.0, 3)
    return ev


def validate(ev, strict=True):
    """Refuse an event that breaks the grammar, naming the rule it broke."""
    bad = []
    if ev["kind"] not in ("wave", "reorder", "wash"):
        bad.append("kind %r is not one of wave, reorder, wash" % ev["kind"])
    n = len(ev["items"])
    if ev["kind"] in ("wave", "reorder") and n < MASS_FLOOR:
        bad.append("%d element(s) move; the mass floor is %d" % (n, MASS_FLOOR))
    if n > MAX_WAVE:
        bad.append("%d elements in one wave; the wave is 3-6" % n)
    for key, rng in (("move_ms", MOVE_MS), ("hold_ms", HOLD_MS), ("gap_ms", GAP_MS), ("item_ms", ITEM_MS),
                     ("settle_ms", SETTLE_MS)):
        v = ev[key]
        if not (rng[0] <= v <= rng[1]):
            bad.append("%s %d ms is outside %d-%d" % (key, v, rng[0], rng[1]))
    for e in ev["entries"]:
        if list(e["e"]) not in (ENTER, REORDER, STATE):
            bad.append("easing %s is not one of the three named curves" % (e["e"],))
    if bad:
        msg = "%s event at %.3fs: %s" % (ev["kind"], ev["t"], "; ".join(bad))
        if strict:
            raise MotionGrammarError(msg)
        return bad
    return []


def plan(events, dur):
    """Validate a film's whole event list and return its timeline.

    Two rules live at this level, because they are about the film and not about one event: no two events overlap, and
    every event is followed by its own settle, so the frame is at rest before the next thing asks for attention.
    """
    out, problems = [], []
    prev_end = 0.0
    for ev in sorted(events, key=lambda e: e["t"]):
        problems += validate(ev, strict=False)
        if ev["t"] < prev_end - 1e-6:
            problems.append("event at %.3fs starts before the one before it ended (%.3fs)" % (ev["t"], prev_end))
        prev_end = ev["t_end"]
        out += ev["entries"]
    if prev_end > dur + 0.001:
        problems.append("the last event ends at %.3fs, past the film's %.3fs" % (prev_end, dur))
    if problems:
        raise MotionGrammarError("\n".join(problems))
    return sorted(out, key=lambda e: e["t"])


def wave_items(n, first=0.0, gap=0.075):
    """The delays a wave of n items runs on, so a caller does not have to compute them."""
    return [round(first + gap * i, 3) for i in range(n)]
