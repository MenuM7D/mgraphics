"""The film style's numbers, in one place.

Every gate and every shot reads its timing, safe box, easing, contrast floor and transition duration from
`style.tokens.json` at the repo root. Nothing in shot code hard-codes a number this file owns: the safe box and the
transition set are not final yet, and they have to be changeable in exactly one place.

    from engine.style_tokens import tokens
    t = tokens()
    t["safe"]["x1"]        # 65
    t["text"]["contrast"]  # 4.5
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "style.tokens.json")
_CACHE = {}


def tokens(refresh=False):
    if refresh or "t" not in _CACHE:
        with open(PATH, encoding="utf-8") as f:
            _CACHE["t"] = json.load(f)
    return _CACHE["t"]


def get(path, default=None):
    """tokens()["text"]["contrast"] as a dotted lookup: get("text.contrast")."""
    node = tokens()
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    return node


def safe_box():
    s = tokens()["safe"]
    return s["x1"], s["y1"], s["x2"], s["y2"]
