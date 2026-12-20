P = 'gates/sync_gate.py'
s = open(P, encoding='utf-8').read()

# 1. the onset search: the whole stem, because a stem holds one cue and the question is when it becomes audible,
#    not when it was placed. Searching placement +- a window presumes the answer.
start = s.index('    i0 = max(0, int((at - EARLY) * SR))')
end = s.index('    return ((i0 + idx[0]) / float(SR)) if len(idx) else None', start)
old = s[start:end + len('    return ((i0 + idx[0]) / float(SR)) if len(idx) else None')]
new = '''    peak = float(np.abs(a).max()) if len(a) else 0.0
    # The threshold is a fixed fraction of the stem's own peak, with no absolute cap: an absolute cap makes the same
    # sound cross its threshold later when the cue is quieter, so a soft whoosh at -19 dBFS read as late while the
    # identical whoosh at -12 dBFS read on time. Detection has to be scale-invariant or it measures gain.
    if peak < 10 ** (-60 / 20.0):
        return None                       # a stem this quiet holds no cue at all
    thr = max(peak * 10 ** (-25 / 20.0), 1e-6)
    # A stem holds one cue and nothing else, so its first crossing above that threshold IS the moment the viewer
    # hears it. The old search window was the placement +- a window, which presumes the answer: a whoosh placed at
    # motion - 80 ms with a 90 ms fade becomes audible 10 ms after the motion, and a window that only looks around the
    # placement reports the stem as silent instead. The gate answers one question - did the viewer hear it where the
    # picture moved - so it reads the whole stem and then compares that onset to the motion.
    idx = np.nonzero(np.abs(a) >= thr)[0]
    return (idx[0] / float(SR)) if len(idx) else None'''
s = s.replace(old, new, 1)
open(P, 'w', encoding='utf-8').write(s)
print('onset search now reads the whole stem')
