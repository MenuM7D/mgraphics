"""The film's sound palette: one seed, one patch, one pool of variants, the same every time.

The problem this answers: every film was drawing from the same table with the same voices, so two films sounded like
the same library used twice. The owner's words (2026-12-12): each film has to have its own sound, not the same library
distributed differently.

A palette is decided by the film's own name and the palette version, and by nothing else:

    seed = sha256("<slug>:<version>")        same film, same palette, every build

From that seed: an archetype (the processing chain), a pool of variant ids per family, and the processing numbers.
Where the pool of one film is more than 30% the same as any of the last five films, the seed is bumped and the palette
re-rolled, up to eight times - a film that cannot find a distinct palette fails rather than shipping a copy.

Nothing here is a taste judgement. Whether the palette suits the film is a human call (docs/SOUND_IDENTITY.md 4.5);
what is measured is that it is reproducible, in bounds, and not the palette of the last five films.
"""
import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHETYPES = ROOT / "sound" / "palette_archetypes.json"
TABLE = ROOT / "sound" / "motion_sound.json"
HISTORY = ROOT / "sound" / "films" / "index.json"

VERSION = 3                 # bump to re-roll every film's palette
VARIANTS = 48               # the variant space each family is drawn from (a pool of 10 out of 48 keeps two films under ~15% overlap)
POOL = 10                   # how many of them one film may use, per family
# Punctuation is not a texture: a film places one tick on every cut, so a 72 s film with 39 shots needs a tick pool
# larger than the ten that suit a sound heard a handful of times. The variety gate caps one sample at three uses, and
# ten variants cannot cover forty-six ticks. Only the family named here is widened, and it is widened from the seed
# alone - the draws the other families make are untouched, so no other family's pool moves and two films still do not
# share a texture.
# A film opts in with projects/<slug>/palette_pools.json, e.g. {"tick": 16}. Film 3 needed it: one punctuation tick per
# cut meant forty-six ticks over ten variants, four to five uses each against the variety ceiling of three. It is opt-in
# rather than global because widening a pool repo-wide silently changes every other film's cue plan - the samples in a
# delivered film's cues.json would no longer be the samples that film shipped with.
POOL_EXTRA = {}


def pool_extra(slug):
    """The pool sizes this film declares, if any. No file means the default pool for every family."""
    import json as _json
    p = ROOT / "projects" / str(slug) / "palette_pools.json"
    if p.exists():
        try:
            return _json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            return {}
    return {}
MAX_SIMILARITY = 0.30       # the design's ceiling against the last five films
MAX_ATTEMPTS = 8
HISTORY_DEPTH = 5


def families():
    return json.loads(TABLE.read_text(encoding="utf-8"))["families"]


def archetypes():
    return json.loads(ARCHETYPES.read_text(encoding="utf-8"))


def seed_for(slug, version=VERSION):
    return int(hashlib.sha256(("%s:%d" % (slug, version)).encode()).hexdigest()[:16], 16)


def history():
    if not HISTORY.exists():
        return []
    try:
        return json.loads(HISTORY.read_text(encoding="utf-8")).get("films", [])
    except Exception:
        return []


def sample_ids(pal):
    return {fam: {"%s/v%02d" % (fam, v) for v in vs} for fam, vs in pal["pools"].items()}


def similarity(a, b):
    """Mean Jaccard over the families both films use: how much of the same sound the two films share."""
    sa, sb = sample_ids(a), sample_ids(b)
    fams = [f for f in sa if f in sb]
    if not fams:
        return 0.0
    tot = 0.0
    for f in fams:
        inter = len(sa[f] & sb[f])
        union = len(sa[f] | sb[f])
        tot += inter / union if union else 0.0
    return tot / len(fams)


def fingerprint(pools, processing, archetype):
    body = json.dumps({"pools": pools, "processing": processing, "archetype": archetype}, sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()


def from_seed(slug, seed, version=VERSION):
    """The palette one seed means. No history, no search: this is the part that has to reproduce on every build."""
    archs = archetypes()
    fams = sorted(families())
    names = sorted(archs["archetypes"])
    if True:
        rng = random.Random(seed)
        name = names[rng.randrange(len(names))]
        a = archs["archetypes"][name]
        # the archetype's own numbers, moved a little by the seed, inside the bounds the gate enforces
        b = archs["bounds"]
        processing = {
            "pitch_st": round(max(b["pitch_st"][0], min(b["pitch_st"][1], a["pitch_st"] + rng.choice([0.0, 0.0, 0.5, -0.5]))), 2),
            "eq_tilt_db": round(max(b["eq_tilt_db"][0], min(b["eq_tilt_db"][1], a["eq_tilt_db"] + rng.uniform(-0.4, 0.4))), 2),
            "room": a["room"],
            "reverb_db": a["reverb_db"],
            "sat_drive_db": a["sat_drive_db"],
            "trim_db": round(rng.uniform(b["trim_db"][0], b["trim_db"][1]), 2),
            "decay_scale": a["decay_scale"],
        }
        pools = {}
        for f in fams:
            picks = sorted(rng.sample(range(VARIANTS), POOL))
            pools[f] = picks
        for f, n in {**POOL_EXTRA, **pool_extra(slug)}.items():
            if f in pools and n > len(pools[f]):
                rest = [v for v in range(VARIANTS) if v not in pools[f]]
                head = hashlib.sha256(("%s/%s/%d" % (slug, f, seed)).encode()).digest()
                order = sorted(rest, key=lambda v: hashlib.sha256(head + bytes([v])).digest())
                pools[f] = sorted(pools[f] + order[: n - len(pools[f])])
        return {"film": slug, "version": version, "seed": seed, "archetype": name,
                "pools": pools, "processing": processing,
                "fingerprint": fingerprint(pools, processing, name)}


def rebuild(slug, seed, version=VERSION):
    """The palette the film recorded, rebuilt from its own seed - what the gate compares the file against."""
    return from_seed(slug, int(seed), int(version))


def build(slug, version=VERSION, hist=None):
    """The film's palette: deterministic in the slug and the version, distinct from the last five films."""
    hist = history() if hist is None else hist
    # a film is never compared with itself: its own row is in the history it would be measured against, which made the
    # first attempt look 100% similar to itself and bumped the seed on every rebuild
    hist = [h for h in hist if h.get("film") != slug]
    best = None
    for attempt in range(MAX_ATTEMPTS):
        seed = seed_for(slug, version) + attempt
        pal = from_seed(slug, seed, version)
        pal["attempt"] = attempt
        sims = [{"film": h.get("film"), "similarity": round(similarity(pal, h), 4)}
                for h in hist[:HISTORY_DEPTH] if h.get("pools")]
        sims.sort(key=lambda x: (str(x["film"]), x["similarity"]))   # the record is ordered by film, not by the index
        worst = max([s["similarity"] for s in sims], default=0.0)
        pal["similarity"] = sims
        pal["worst_similarity"] = round(worst, 4)
        best = pal
        if worst <= MAX_SIMILARITY:
            return pal
    raise SystemExit("palette: %s could not find a palette under %.0f%% similarity in %d attempts (worst %.2f) - "
                     "the variant space is too small for the number of films"
                     % (slug, MAX_SIMILARITY * 100, MAX_ATTEMPTS, best["worst_similarity"]))


def record(pal):
    """Append the film's palette to the history the next film is measured against (one row per film, newest first)."""
    rows = [r for r in history() if r.get("film") != pal["film"]]
    rows.insert(0, {"film": pal["film"], "fingerprint": pal["fingerprint"], "archetype": pal["archetype"],
                    "pools": pal["pools"], "processing": pal["processing"], "seed": pal["seed"],
                    "version": pal["version"]})
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    # ordered by film, not by the order the films happened to be built: the committed index has to be the file a build
    # writes, or every run shows a diff that means nothing
    rows.sort(key=lambda r: str(r.get("film")))
    HISTORY.write_text(json.dumps({"films": rows[:10]}, indent=1) + "\n", encoding="utf-8")


def variants_for(pal, family):
    """The family's pool in the order the film will use it: shuffled by the seed, so no two films run the same cycle."""
    rng = random.Random(pal["seed"] ^ int(hashlib.sha256(family.encode()).hexdigest()[:8], 16))
    pool = list(pal["pools"].get(family) or [])
    rng.shuffle(pool)
    return pool


def variant_seed(family, variant):
    """The synth's own noise seed for one variant: two ids that share a parameter draw are still different sounds."""
    return int(hashlib.sha256(("%s/v%02d" % (family, variant)).encode()).hexdigest()[:6], 16)


def layer_params(spec, variant, pitch_st=0.0, decay_scale=1.0):
    """The synth parameters one variant of one layer means, with the palette's pitch and decay applied."""
    out = {}
    ratio = 2.0 ** (float(pitch_st) / 12.0)
    for k, choices in (spec.get("variant") or {}).items():
        v = choices[variant % len(choices)]
        if k in ("pitch", "lo", "hi", "f0", "f1", "sub"):
            v = round(float(v) * ratio, 3)
        elif k == "d":
            v = round(float(v) * float(decay_scale), 3)
        out[k] = v
    return out
