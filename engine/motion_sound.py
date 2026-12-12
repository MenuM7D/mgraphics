"""The motion-to-sound planner: the only way a film gets an effect.

`sound/motion_sound.json` is the table. A film declares its motions (`[{"t": 3.31, "type": "appears"}, ...]`), the
planner turns each declaration into the cue the table names - family, offset, layer recipe, absolute level - and
returns the list the engine mixes. Nothing else may put a cue in a film: `gates/motion_cue_gate.py` fails any cue that
is not on a declared motion, and any declared motion that has no cue.

A cue is not one sound. Each family carries a layer recipe (transient + body + tail, and a sub under the big impacts),
and every layer becomes a cue of its own on the same motion, at its own level and offset. Which draw of the family a
layer plays is the film's palette (`engine/palette.py`): same film, same palette, same sound on every build.

    from engine import motion_sound
    motions = [{"t": 3.31, "type": "appears", "family": "tail", "label": "prow 1"}]
    plan = motion_sound.plan(motions, film="shopping3")
    cfg["scenes"][i]["sfx"] = plan["sfx"]        # what the engine plays
    json.dump(plan, open("build/motions.json", "w"))   # what the gates read
"""
import json
from pathlib import Path

from . import palette as palmod

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "sound" / "motion_sound.json"
MAX_LAYERS = 4


def table():
    return json.loads(TABLE.read_text(encoding="utf-8"))


def family_for(t, motion_type, family=None):
    """The family for a motion.

    Where the reference gave a motion type a dominant family, the table names it and the film cannot change it. Where
    it did not - which is every type in this reel - the table says undetermined and the film must name the family for
    that motion; the gate only checks that the name is one of the families the table holds.
    """
    m = t["motions"].get(motion_type)
    if m is None:
        raise SystemExit("motion_sound: %r is not a motion type in the table (%s)"
                         % (motion_type, ", ".join(sorted(t["motions"]))))
    if m.get("silent"):
        return None
    named = m["family"]
    fams = named if isinstance(named, list) else ([named] if named else [])
    if fams:
        if family is None:
            return fams[0]
        if family not in fams:
            raise SystemExit("motion_sound: %s is %s in the table, not %r" % (motion_type, "/".join(fams), family))
        return family
    if family is None:
        raise SystemExit("motion_sound: %s has no dominant family in the reference - the film must name one of %s"
                         % (motion_type, ", ".join(sorted(t["families"]))))
    if family not in t["families"]:
        raise SystemExit("motion_sound: %r is not a family in the table (%s)"
                         % (family, ", ".join(sorted(t["families"]))))
    return family


def db_to_gain(db):
    return 10.0 ** (float(db) / 20.0)


def layers_of(t, family):
    """The family's layer recipe, and never more layers than the design allows."""
    fam = t["families"][family]
    layers = fam.get("layers") or [{"role": "body", "kind": fam["engine_kind"], "rel_db": 0.0, "off_ms": 0}]
    if len(layers) > MAX_LAYERS:
        raise SystemExit("motion_sound: %s has %d layers, the design caps a cue at %d"
                         % (family, len(layers), MAX_LAYERS))
    return layers


def plan(motions, film="film", sfx_gain=1.0, pal=None):
    """Turn declared motions into the engine's cue list, and into the record the gates measure.

    The level is absolute: a cue is placed so that its own peak is the table's dBFS value for its family, moved by the
    layer's own offset and by the palette's trim, whatever the mix gain is. `sfx_gain` is the engine's global trim, so
    the per-cue number divides it out.
    """
    t = table()
    pal = pal if pal is not None else palmod.build(film)
    proc = pal["processing"]
    cycles, counts = {}, {}
    cues, declared = [], []
    for i, m in enumerate(motions):
        mtype = m["type"]
        spec = t["motions"][mtype]
        fam = family_for(t, mtype, m.get("family"))
        silent = bool(spec.get("silent")) or fam is None
        rec = {"i": i, "t": round(float(m["t"]), 3), "type": mtype, "family": fam, "silent": silent,
               "label": m.get("label", ""), "layers": 0, "samples": []}
        if not silent:
            famspec = t["families"][fam]
            base_off = float(famspec["offset_ms"][0]) / 1000.0
            if fam not in cycles:
                cycles[fam] = palmod.variants_for(pal, fam) or [0]
                counts[fam] = 0
            recipe = layers_of(t, fam)
            # the family's dBFS is the level of the EVENT, and the event is the sum of its layers: the layers are
            # placed so that sum lands on the table's number, instead of each one hitting it and the event overshooting
            sum_gain = sum(db_to_gain(float(x.get("rel_db", 0.0))) for x in recipe)
            norm_db = -20.0 * __import__("math").log10(max(sum_gain, 1e-9))
            for L in recipe:
                pool = cycles[fam]
                variant = pool[counts[fam] % len(pool)]
                counts[fam] += 1
                at = round(float(m["t"]) + base_off + float(L.get("off_ms", 0)) / 1000.0, 3)
                base = float(spec.get("gain_db", famspec["gain_db"]))
                trim = 0.0 if L.get("role") == "sub" else float(proc.get("trim_db", 0.0))
                gain_db = round(base + float(L.get("rel_db", 0.0)) + norm_db + trim, 2)
                params = palmod.layer_params(L, variant, proc.get("pitch_st", 0.0), proc.get("decay_scale", 1.0))
                cues.append({"at": max(0.0, at), "k": L["kind"], "family": fam, "role": L.get("role", "body"),
                             "motion": i, "gain_db": gain_db, "g": round(db_to_gain(gain_db) / max(1e-6, sfx_gain), 5),
                             "sample": "%s/v%02d" % (fam, variant), "variant": variant,
                             "seed": palmod.variant_seed(fam, variant), "p": params})
                rec["layers"] += 1
                rec["samples"].append("%s/v%02d" % (fam, variant))
        declared.append(rec)
    cues.sort(key=lambda c: (c["at"], c["role"]))
    return {"film": film, "table": str(TABLE.relative_to(ROOT)), "palette": pal, "motions": declared,
            "sfx": cues, "silent": [d for d in declared if d["silent"]]}
