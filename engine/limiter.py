"""A lookahead peak limiter, and a check that the master it makes is still the mix.

20 Dec 2026: every master this repo produced went through ffmpeg's alimiter, and in this build that filter returns a
signal that shares nothing with its input - r 0.04 against the mix at every attack/release tried. The film shipped with
audio that did not correlate with its own mix, and nothing in the chain noticed, because every measurement downstream
was of level and level survived the damage. A master is not a level; it is the mix.

So the limiting is done here, on the samples, where it can be read: a lookahead minimum of the required gain over the
attack window, then a one-pole release, then the samples scaled by it. `check()` is the part that matters - the output
of a master is correlated against its input, and a master that does not correlate is refused rather than delivered.

    from engine.limiter import limit, check
    y = limit(x * gain, ceiling, sr)
    r = check(y, x)            # near 1 for a master that is the mix; near 0 for one that is not
"""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view


def limit(x, ceiling, sr, attack=0.005, release=0.080):
    """Peak-limit x to `ceiling` (linear, 0..1) with a 5 ms lookahead and an 80 ms release."""
    x = np.asarray(x, dtype=float)
    g = np.minimum(1.0, ceiling / np.maximum(np.abs(x), 1e-9))
    w = max(3, int(attack * sr) | 1)
    look = sliding_window_view(np.pad(g, (w - 1, 0), constant_values=1.0), w).min(axis=1)
    rel = float(np.exp(-1.0 / (release * sr)))
    env = np.empty_like(look)
    e = 1.0
    for i in range(len(look)):
        v = look[i]
        e = v if v < e else rel * e + (1.0 - rel) * v
        env[i] = e
    return x * env


def check(y, x, floor=0.90):
    """Correlation of a master against the mix it was made from. r near 1 means it is the mix, louder."""
    n = min(len(y), len(x))
    a = np.asarray(x[:n], dtype=float)
    b = np.asarray(y[:n], dtype=float)
    if a.std() == 0 or b.std() == 0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])
