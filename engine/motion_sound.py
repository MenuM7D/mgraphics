"""The motion-to-sound planner: the only way a film gets an effect.

`sound/motion_sound.json` is the table. A film declares its motions (`[{"t": 3.31, "type": "appears"}, ...]`), the
planner turns each declaration into the cue the table names - family, offset, layers, absolute level - and returns the
list the engine mixes. Nothing else may put a cue in a film: `gates/motion_cue_gate.py` fails any cue that is not on a
declared motion, and any declared motion that has no cue.

    from engine import motion_sound
    motions = [{"t": 3.31, "type": "appears", "label": "prow 1"}]
    plan = motion_sound.plan(motions, film="shopping3")
    cfg["scenes"][i]["sfx"] = plan["sfx"]        # what the engine plays
    json.dump(plan, open("build/motions.json", "w"))   # what the gates read
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TABLE = ROOT / "sound" / "motion_sound.json"


def table():
    return json.loads(TABLE.read_text(encoding="utf-8"))


def family_for(t, motion_type, family=None):
    """The family for a motion.

    Where the reference gave a motion type a dominant family the table names it and the film cannot change it. Where it
    did not - which is every type in this reel - the table says undetermined and the film must name the family for that
    motion; the gate only checks that the name is one of the measured families.
    """
    m = t["motions"].get(motion_type)
    if m is None:
        raise SystemExit("motion_sound: %r is not a motion type in the table (%s)"
                         % (motion_type, ", ".join(sorted(t["motions"]))))
    if m.get("silent"):
        return None
    named = m.get("family")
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
        raise SystemExit("motion_sound: %r is not a measured family (%s)"
                         % (family, ", ".join(sorted(t["families"]))))
    return family


def db_to_gain(db):
    return 10.0 ** (float(db) / 20.0)


def plan(motions, film="film", sfx_gain=1.0):
    """Turn declared motions into the engine's cue list, and into the record the gates measure.

    The per-cue gain converts the table's dBFS target to amplitude and divides by the engine's global trim.
    Master normalization and the narration can change levels in the finished mix.
    """
    t = table()
    cues, declared = [], []
    for i, m in enumerate(motions):
        mtype = m["type"]
        spec = t["motions"][mtype]
        fam = family_for(t, mtype, m.get("family"))
        silent = bool(spec.get("silent")) or fam is None
        rec = {"i": i, "t": round(float(m["t"]), 3), "type": mtype, "family": fam, "silent": silent,
               "label": m.get("label", ""), "layers": 0}
        if not silent:
            famspec = t["families"][fam]
            off = famspec["offset_ms"]
            start = off[0] / 1000.0
            kind = famspec["engine_kind"]
            layers = int(spec.get("layers", m.get("layers", 1)))
            for k in range(layers):
                # the first layer starts at the table's offset; a second layer lands on the motion itself
                at = round(float(m["t"]) + (start if k == 0 else 0.0), 3)
                base = float(spec.get("gain_db", famspec["gain_db"]))
                gain_db = base - (3.0 if k else 0.0)
                cues.append({"at": max(0.0, at), "k": kind, "family": fam, "motion": i,
                             "gain_db": gain_db, "g": round(db_to_gain(gain_db) / max(1e-6, sfx_gain), 5)})
                rec["layers"] += 1
        declared.append(rec)
    head = float(t.get("clean_head_ms", 0)) / 1000.0
    policy = t["caption_policy"]
    limit = policy["suppress_within_ms_of_non_caption_cue"]
    first = next((m["i"] for m in declared if m["type"] == "caption_advance"), None)
    non_caption = [c for c in cues if declared[c["motion"]]["type"] != "caption_advance"]
    kept, suppressed = [], []
    for c in cues:
        m = declared[c["motion"]]
        reason = None
        if m["type"] == "caption_advance":
            if policy["keep_first_silent"] and m["i"] == first:
                reason = "initial_caption"
            elif any(abs(round((c["at"] - hit["at"]) * 1000)) <= limit for hit in non_caption):
                reason = "near_motion_cue"
        if reason:
            c["reason"] = reason
            suppressed.append(c)
        else:
            kept.append(c)
    # nothing inside the clean head: the film opens in silence, and a cue that lands there is reported as suppressed
    # with its reason instead of being moved (moving it would put a sound on a motion that has none)
    in_head = [c for c in cues if c["at"] < head]
    for c in in_head:
        c["reason"] = "clean_head"
    kept = [c for c in cues if c["at"] >= head]
    suppressed.extend(in_head)
    cues = kept
    cues.sort(key=lambda c: c["at"])
    return {"film": film, "table": str(TABLE.relative_to(ROOT)), "motions": declared, "sfx": cues, "suppressed": suppressed,
            "silent": [d for d in declared if d["silent"]]}
