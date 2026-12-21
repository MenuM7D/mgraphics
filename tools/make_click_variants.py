#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Six more clicks for the click family, generated here, so a 46-tick film stops reusing fourteen files.

    python3 tools/make_click_variants.py

The owner's complaint was that the same library sounded spread thin, and the variety gate counts it: a sample may not
take more than three cues. A film with 46 punctuation ticks needs a pool of at least sixteen to satisfy that, and the
repo had fourteen. These six are additive: nothing existing changes, and every one is engine/synth.click - the same
band-passed noise burst and the same 1200 Hz body - with only the seed and the length moved, so the family still reads
as one voice rather than six different sounds. Written at 48 kHz mono to match the rest of the library, then measured by
tools/ingest_sfx.py like every other file: source "generated here", licence CC0.
"""
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine import synth  # noqa: E402

OUT = ROOT / "assets" / "sfx" / "library" / "click"
# seed, length in seconds: same character, six different noises and decays
VARIANTS = [(11, 0.058), (23, 0.066), (37, 0.074), (51, 0.086), (68, 0.096), (84, 0.108)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for n, (seed, d) in enumerate(VARIANTS, start=6):
        y = synth.sfx("click", seed=seed, d=d)
        y = y / (np.abs(y).max() + 1e-9) * 0.89          # peak -1 dBFS, the library's own ceiling
        pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
        tmp = OUT / ("_tmp_click_%02d.wav" % n)
        with wave.open(str(tmp), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(synth.SR)
            w.writeframes(pcm)
        dst = OUT / ("click_%02d_variant.wav" % n)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-ar", "48000", "-ac", "1",
                        "-c:a", "pcm_s16le", str(dst)], check=True)
        tmp.unlink()
        print("wrote", dst.relative_to(ROOT), "%.3f s" % (len(y) / synth.SR))


if __name__ == "__main__":
    main()
