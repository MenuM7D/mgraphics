"""Code-generated sound: SFX and music, parameterized, deterministic (seeded). Main tool for audio in this project.
SFX:   synth.sfx(kind, seed=0, **params) -> float array (mono, 44.1 kHz, peak ~1).
       kinds: pop click whoosh slam boom ding sparkle riser downer tick   (params: see each function; seed changes the variation)
Music: synth.music_track({"style": "trap|hype|drive|calm", "bpm":.., "root": midi, "mode": "minor|major", "seed":..}, seconds)
       Add a new mood by adding an entry to MOODS (bpm, mode, bass 808|saw|sine, hat roll|off|none, arp pluck|sq|None, pad level).
If a sound cannot be made well here, fetch a free-license one (see docs/AUDIO_AND_MOTION.md) and log it; assets/sfx/ holds optional examples.
"""
import numpy as np
from scipy.signal import butter, lfilter
SR = 44100
def _t(d): return np.arange(int(d * SR)) / SR
def _lp(x, f): b, a = butter(2, min(f, SR * .45) / (SR / 2), 'low'); return lfilter(b, a, x)
def _hp(x, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, x)
def _bp(x, lo, hi): b, a = butter(2, [max(lo, 20) / (SR / 2), min(hi, SR * .45) / (SR / 2)], 'band'); return lfilter(b, a, x)
def _sweep(t, f0, f1): d = t[-1] + 1 / SR; return np.sin(2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * d)))
RNG = np.random.default_rng(7)
def _noise(n): return RNG.standard_normal(n)
def _norm(y): return y / (np.abs(y).max() + 1e-9)

def pop(pitch=650, d=.14):
    t = _t(d); return _sweep(t, pitch * .6, pitch * 1.7) * np.exp(-t * 26) + _hp(_noise(len(t)), 3500) * np.exp(-t * 110) * .2
def click(d=.05):
    t = _t(d); return _bp(_noise(len(t)), 1800, 7000) * np.exp(-t * 120) + np.sin(2 * np.pi * 1200 * t) * np.exp(-t * 150) * .4
def tick(d=.03):
    t = _t(d); return _hp(_noise(len(t)), 5000) * np.exp(-t * 200)
def slam(depth=1.0, d=.6):
    t = _t(d); return _sweep(t, 170, 36 / depth) * np.exp(-t * 7) + _lp(_noise(len(t)), 2500) * np.exp(-t * 32) * .8 + _bp(_noise(len(t)), 300, 1200) * np.exp(-t * 18) * .3
def boom(d=1.2, sub=34):
    t = _t(d); return _sweep(t, 95, sub) * np.exp(-t * 3.2) + _lp(_noise(len(t)), 800) * np.exp(-t * 4.5) * .5 + _bp(_noise(len(t)), 100, 400) * np.exp(-t * 8) * .3
def whoosh(d=.6, up=True, lo=300, hi=5000, steps=28):
    t = _t(d); n = _noise(len(t)); y = np.zeros(len(t)); w = int(len(t) / steps * 2.2)
    for i in range(steps):
        c = int((i + .5) / steps * len(t)); f = lo * (hi / lo) ** ((i / steps) if up else (1 - i / steps))
        a, b = max(0, c - w // 2), min(len(t), c + w // 2)
        if b - a < 40: continue
        seg = _bp(n[a:b], f * .7, f * 1.5) * np.hanning(b - a); y[a:b] += seg
    return y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.5
def ding(f=1568, d=1.4):
    t = _t(d); y = np.zeros(len(t))
    for r, a, dec in ((1, 1, 4), (2.76, .5, 6), (5.4, .25, 9), (8.9, .12, 14)): y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec)
    return y * np.minimum(t / .002, 1)
def sparkle(d=1.0, notes=(1318, 1568, 1760, 2093, 2637, 3136), count=14):
    t = _t(d); y = _hp(_noise(len(t)), 5000) * np.exp(-t * 6) * .12
    for i in range(count):
        s = RNG.uniform(0, d * .7); f = RNG.choice(notes); n = int((d - s) * SR); tt = np.arange(n) / SR
        y[int(s * SR):int(s * SR) + n] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 22) * .22
    return y
def riser(d=1.2, f0=200, f1=1800):
    t = _t(d); return _hp(_noise(len(t)), 1500) * (t / d) ** 2 * .5 + _sweep(t, f0, f1) * (t / d) ** 2 * .35
def downer(d=1.0, f0=500, f1=80):
    t = _t(d); return np.tanh(2 * _sweep(t, f0, f1)) * np.exp(-t * 3) * .7
KINDS = {"pop": pop, "click": click, "tick": tick, "slam": slam, "boom": boom, "whoosh": whoosh, "ding": ding, "sparkle": sparkle, "riser": riser, "downer": downer}
# engine/sfx.py names sounds by role (impact, fall, card, chip, slide, confirm); synth.py names them by
# waveform. Before this alias table existed, a beat cue of kind 'slide' crashed the audio step with a
# KeyError. Roles map to the closest waveform here, in one place.
ROLE_ALIAS = {"impact": "slam", "fall": "downer", "card": "pop", "chip": "click",
              "slide": "whoosh", "confirm": "ding", "tick": "tick"}
def sfx(kind, seed=0, **p):
    """Generate one sound. seed varies noise-based sounds; extra params go to the generator (e.g. sfx('ding', f=1318), sfx('whoosh', up=False))."""
    global RNG; RNG = np.random.default_rng(1000 + seed)
    y = KINDS[ROLE_ALIAS.get(kind, kind)](**p)
    if kind in ('pop', 'ding') and seed:  # slight pitch variation per seed for repeated events
        pass
    return _norm(y)

def _place(buf, snd, at, g):
    i = int(at * SR)
    if i < 0: snd = snd[-i:]; i = 0
    n = min(len(snd), len(buf) - i)
    if n > 0: buf[i:i + n] += snd[:n] * g

def midi(n): return 440 * 2 ** ((n - 69) / 12)
def _tone(f, d, kind='saw'):
    t = _t(d)
    if kind == 'saw': y = 2 * ((f * t) % 1) - 1
    elif kind == 'sq': y = np.sign(np.sin(2 * np.pi * f * t))
    else: y = np.sin(2 * np.pi * f * t)
    return y

def _kick(d=.32, f0=150, f1=42):
    t = _t(d); return _sweep(t, f0, f1) * np.exp(-t * 10)
def _808(f, d):
    t = _t(d); y = np.sin(2 * np.pi * f * t + .6 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 8)) * np.exp(-t * 2.2)
    return np.tanh(y * 1.8) * np.minimum(t / .004, 1)
def _hat(d=.05, open_=False):
    t = _t(.22 if open_ else d); return _hp(RNG.standard_normal(len(t)), 7500) * np.exp(-t * (18 if open_ else 70))
def _snare():
    t = _t(.22); return (_bp(RNG.standard_normal(len(t)), 1500, 6000) * np.exp(-t * 20) + _sweep(t, 220, 160) * np.exp(-t * 30) * .5)
def _pluck(f, d):
    t = _t(d); return _lp(_tone(f, d, 'saw'), 2600) * np.exp(-t * 7)

# Mood presets: bpm, minor/major scale, drum feel, density. Pass cfg["music"] = {"style": ..., "bpm": ..., "root": midi, "mode": "minor"|"major"}
MOODS = {
  "trap":  {"bpm": 140, "mode": "minor", "bass": "808", "hat": "roll", "arp": "pluck", "pad": .5},     # modern energetic youth ad (Egyptian mahraganat/trap vibe)
  "hype":  {"bpm": 128, "mode": "minor", "bass": "saw", "hat": "off", "arp": "sq", "pad": .6},         # four-on-the-floor EDM energy
  "drive": {"bpm": 112, "mode": "minor", "bass": "saw", "hat": "off", "arp": "pluck", "pad": .8},      # confident mid-tempo
  "nile":  {"bpm": 92,  "mode": "phrygian", "bass": "saw", "hat": "off", "arp": "pluck", "pad": 1.0},    # Egyptian-flavoured (phrygian dominant) mid-tempo, ancient-monument mood
  "calm":  {"bpm": 84,  "mode": "major", "bass": "sine", "hat": "none", "arp": "pluck", "pad": 1.0},   # soft explainer bed (V9-like)
}
SCALE = {"minor": [0, 3, 5, 7, 10], "major": [0, 2, 4, 7, 9], "phrygian": [0, 1, 4, 7, 8]}
PROG = {"minor": [0, 0, 8, 10, 0, 0, 5, 7], "major": [0, 7, 9, 5, 0, 7, 9, 5], "phrygian": [0, 0, 1, 0, 0, 8, 1, 0]}   # root offsets per bar

def music_track(m, total):
    """Synth music generated per video: mood -> drums/bass/arp/pad. Deterministic (seeded)."""
    global RNG; RNG = np.random.default_rng(m.get('seed', 7))
    P = dict(MOODS[m.get('style', 'trap')]); P.update({k: v for k, v in m.items() if k in P})
    bpm = P['bpm']; root = m.get('root', 45); mode = P['mode']; beat = 60 / bpm; sc = SCALE[mode]; prog = PROG[mode]
    buf = np.zeros(int(total * SR) + SR * 3); nb = int(total / (beat * 4)) + 1
    for bar in range(nb):
        b0 = bar * beat * 4; r = root + prog[bar % len(prog)]; build = bar < 2; q16 = beat / 4
        for q in range(16):
            tt = b0 + q * q16
            if P['bass'] == '808':
                if q in (0, 7, 10) or (q == 14 and bar % 2): _place(buf, _kick(), tt, .9)
                if q in (0, 6, 10, 13) and not build: d = q16 * (3 if q != 13 else 2); _place(buf, _808(midi(r), d * 1.6), tt, .55)
                if q == 8: _place(buf, _snare(), tt, .55)             # half-time snare on beat 3
            else:
                if q % 4 == 0: _place(buf, _kick(), tt, .9)
                if q % 2 == 0: d = q16 * 2 * .9; _place(buf, _lp(_tone(midi(r), d, 'saw'), 420) * np.exp(-_t(d) * 4) * .9, tt, .45)
                if q in (4, 12): _place(buf, _snare(), tt, .5)
            if P['hat'] == 'roll':
                if q % 2 == 0 or q in (13, 15): _place(buf, _hat(), tt, .22 if q % 4 else .32)
                if bar % 4 == 3 and q >= 12: _place(buf, _hat(), tt + q16 / 2, .2)
                if q == 14: _place(buf, _hat(open_=True), tt, .22)
            elif P['hat'] == 'off' and q % 4 == 2: _place(buf, _hat(), tt, .3)
            if P['arp'] and not build and q % 2 == 0:
                deg = sc[(q // 2 + bar) % len(sc)] + (12 if q % 8 == 4 else 0)
                _place(buf, _pluck(midi(r + 24 + deg), q16 * 3), tt, .16 if P['arp'] == 'pluck' else .12)
        for k in (0, sc[1] if mode == 'minor' else sc[2], 7):
            f = midi(r + 12 + k); d = beat * 4; t = _t(d); env = np.minimum(t / .5, 1) * np.minimum((d - t) / .4, 1)
            _place(buf, _lp(_tone(f, d, 'saw'), 900) * env * .14 * P['pad'], b0, 1.0)
    n = int(total * SR); buf = buf[:n]; buf *= np.minimum(np.arange(n) / (.4 * SR), 1) * np.minimum((n - np.arange(n)) / (1.2 * SR), 1)
    return buf

