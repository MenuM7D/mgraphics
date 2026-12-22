"""The style's own declaration, for gates that used to read a film's BEATS array.

A full-frame film does not carry its beats inside the document: it declares them next to it, in
<project>/gates/declaration.json, generated from the film itself by its build script (see
projects/wa_tg_senses/mk_senses.py and docs/STYLE.md 0). This reader is the one place that knows the shape, so the gates
that ask about a shot's subject, its words or its silhouette all ask the same question of the same file.

    shots = _decl.shots(project)   # None when the project has no declaration (an older film with BEATS)
"""
import json
import os


def shots(project):
    p = os.path.join(project, "gates", "declaration.json")
    if not os.path.exists(p):
        return None
    try:
        d = json.load(open(p, encoding="utf-8"))
    except ValueError:
        return None
    out = []
    for s in d.get("shots") or []:
        out.append({
            "shot": int(s.get("shot") or len(out) + 1),
            "t0": float(s.get("t0") or 0.0),
            "t1": float(s.get("t1") or 0.0),
            "sentence": s.get("sentence") or "",
            "kind": (s.get("kind") or "").strip().lower(),
            "subject": s.get("subject") or "",
            "answers_to": s.get("answers_to") or "",
            "object": s.get("object") or {},
            "generated_by": d.get("generated_by") or "",
        })
    return out or None


def is_full_frame(project):
    """A film that declares its shots in gates/declaration.json instead of carrying stage-object beats in the page.

    The gates that measure a stage-object film (one object per beat, a silhouette per beat, a drawn element per
    anchor) have nothing to read in such a film, and measuring nothing is not a verdict: they stand down and say so.
    """
    return bool(shots(project))
