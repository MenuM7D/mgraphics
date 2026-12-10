"""The chain primitive, build side: read a scene's chain block and say how long the beat has to be.

A chain beat is not given a duration. It is the fall plus the slowest reaction plus the settle, and the numbers are
the ones measured on the ninth reference film's study, which is not in this repository. The runtime half of the same primitive
is hyperframes/js/chain.js; if the two disagree, the scene still renders and this file's log line is where it shows.

    {"actor": "#badge",
     "fall": {"from": -820, "duration": 0.30},
     "targets": [{"el": "#card-m", "reaction": "tilt", "delay": 0.06, "duration": 0.55}]}
"""
import json
import re

CHAIN_BLOCK = re.compile(r'<script[^>]*id="chain"[^>]*>(.*?)</script>', re.S)
CHAIN_SETTLE = 0.12          # the squash at contact, same constant as hyperframes/js/chain.js


def spec_of(html):
    """The chain a scene declares, or None."""
    m = CHAIN_BLOCK.search(html)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise SystemExit(f"chain: a scene's chain block is not valid JSON ({e})")


def plan(html):
    """How long a chain beat is, and what it is made of."""
    spec = spec_of(html)
    if not spec:
        return None
    fall = spec.get("fall") or {}
    fall_dur = float(fall.get("duration", 0.30))
    slowest = 0.0
    for t in spec.get("targets") or []:
        slowest = max(slowest, float(t.get("delay", 0.06)) + float(t.get("duration", 0.60)))
    return {"fall": fall_dur, "slowest_reaction": round(slowest, 3),
            "duration": round(fall_dur + slowest + CHAIN_SETTLE, 3)}
