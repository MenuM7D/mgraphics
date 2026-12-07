"""Shared paths and helpers. Everything is repo-relative: nothing here depends on /tmp."""
import json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent      # repo root
ENGINE = ROOT / "engine"
def load_project(cfg_path):
    """Load a project config. Returns (cfg dict, project dir Path, build dir Path)."""
    cfg_path = Path(cfg_path).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    pdir = cfg_path.parent
    build = pdir / "build"
    build.mkdir(exist_ok=True)
    return cfg, pdir, build

def rnd(n):
    """Deterministic pseudo random in [0,1). The whole video must be reproducible: never use random()."""
    import math
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)

def log(*a):
    print(*a, flush=True)

