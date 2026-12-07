"""The interaction primitive, build side: what a beat hits, what changes because of it, and how long that takes.

The chain primitive (engine/chain.py) let an element fall and neighbours react, and it read as random because a
reaction was declared without a relation: nothing said the card was hit, so nothing said why it moved. Film 09's
argument, measured in studio/reference-films/09_cream-flat-ui-story/study.md, is that each element's motion is the
effect of the one before it: the badge falls (0.30 s, gravity), lands on the row, the middle card gives under it, the
row collapses, and the caption narrates the consequence as it happens.

So an interaction declares a contact and a consequence, and a consequence has to *show*: the thing that was hit moves
and stays moved, its content reflows with it, and its state changes in a way the viewer can read afterwards.

    <script type="application/json" id="interaction">
    {"actor": "#chip", "mass": 1.0,
     "fall": {"from": -720, "duration": 0.30},
     "contact": "#card-m",
     "consequence": {"sink": 20,
                     "reflow": [{"el": "#card-m-label", "y": 20}],
                     "state": [{"el": "#card-m", "fill": "accent", "duration": 0.18}],
                     "then": [{"el": "#card-r", "topple": {"angle": 11, "delay": 0.10, "duration": 0.55}}]}}
    </script>

A consequence may be empty of nothing: sink, reflow, state or then has to be there. An interaction with no consequence
is choreography, and this file refuses it at build time rather than shipping it.
"""
import json
import re

INTERACTION_BLOCK = re.compile(r'<script[^>]*id="interaction"[^>]*>(.*?)</script>', re.S)
SETTLE = 0.12                 # the squash at contact, same constant as hyperframes/js/interact.js
SINK_DUR = 0.18               # how long the thing that was hit takes to give under the weight
CONSEQUENCE_KEYS = ("sink", "reflow", "state", "then")


def spec_of(html):
    """The interaction a scene declares, or None."""
    m = INTERACTION_BLOCK.search(html)
    if not m:
        return None
    try:
        spec = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        raise SystemExit(f"interact: a scene's interaction block is not valid JSON ({e})")
    if not isinstance(spec, dict):
        raise SystemExit("interact: an interaction block must be an object")
    return spec


def ids_in(html):
    """Every id the composition defines, so a declared contact can be checked against the frame it lands in."""
    return set(re.findall(r'id="([^"]+)"', html))


def _refs(spec):
    """Every element the interaction names, with the key it came from, for one existence check."""
    out = [("actor", spec.get("actor")), ("contact", spec.get("contact"))]
    cons = spec.get("consequence") or {}
    for r in cons.get("reflow") or []:
        out.append(("reflow", (r or {}).get("el")))
    for s in cons.get("state") or []:
        out.append(("state", (s or {}).get("el")))
    for t in cons.get("then") or []:
        out.append(("then", (t or {}).get("el")))
    if spec.get("shadow"):
        out.append(("shadow", spec.get("shadow")))
    return [(k, v) for k, v in out if v]


def validate(spec, html):
    """Refuse an interaction that cannot show a consequence, or that names an element the frame does not have."""
    if not spec.get("actor"):
        raise SystemExit("interact: an interaction needs an actor")
    if not spec.get("contact"):
        raise SystemExit(f"interact: {spec.get('actor')} declares no contact - say what it hits")
    cons = spec.get("consequence") or {}
    if not any(cons.get(k) for k in CONSEQUENCE_KEYS):
        raise SystemExit(f"interact: {spec.get('actor')} hits {spec.get('contact')} and nothing happens; an interaction "
                         f"needs a consequence (sink, reflow, state or then)")
    if spec.get("contact") == spec.get("actor"):
        raise SystemExit("interact: an element cannot be its own contact")
    have = ids_in(html)
    for key, ref in _refs(spec):
        rid = str(ref).lstrip('#')
        if rid not in have:
            raise SystemExit(f"interact: {key} names #{rid}, which the composition does not define")


def plan(html):
    """How long an interaction beat is, and what it is made of. None when the scene declares no interaction."""
    spec = spec_of(html)
    if not spec:
        return None
    validate(spec, html)
    fall = float((spec.get("fall") or {}).get("duration", 0.30))
    cons = spec.get("consequence") or {}
    tail = SINK_DUR if cons.get("sink") is not None else 0.0
    for s in cons.get("state") or []:
        tail = max(tail, float((s or {}).get("duration", 0.18)))
    for t in cons.get("then") or []:
        topple = (t or {}).get("topple") or {}
        tail = max(tail, float(topple.get("delay", 0.10)) + float(topple.get("duration", 0.55)))
    return {"fall": fall, "consequence": round(tail, 3), "duration": round(fall + SETTLE + tail, 3),
            "contact": spec.get("contact")}
