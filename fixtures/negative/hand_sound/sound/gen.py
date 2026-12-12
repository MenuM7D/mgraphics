"""A sound design written by hand in the project, the way the shopping film did it before the gate existed."""
import numpy as np
sr = 24000
x = np.sin(2 * np.pi * 520 * np.arange(int(0.1 * sr)) / sr)
