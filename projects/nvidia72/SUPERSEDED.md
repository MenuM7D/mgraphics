# Variant, not the base

This is the real-image cut of the NVIDIA 72-datasets film: it carries two live Hugging Face screenshots inside the
licence beat. The owner's decision on 11 Dec 2026 makes `projects/nvidia72_pre/` the base system (designed mock-ups,
no screenshots) and keeps this one as the comparison variant.

Kept, not deleted: it is the reference for the smart-image rule in `docs/SOURCING.md` (a real screen earns its place
only when the screen is the subject and it can be read at the size it is shown).

Rebuild: `python3 mk.py && python3 render.py --html film.html --dur 0 --fps 60 --out frames --env env.json`,
then `tools/encode_film.py` with `sound/mix.wav`. `frames/` and `sound/enc/` are build output, not committed.
