"""Write content/strings.json from the Arabic the project's scenes put on screen.

Uses the same extractor as the gate (gates/strings_gate.py, current()), so the approved list and the check can
never disagree about what counts as a string.
"""
import json, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "gates"))
from strings_gate import current

out = current()
json.dump(sorted(out), open(os.path.join(HERE, "content", "strings.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)
print("approved strings:", len(out))
