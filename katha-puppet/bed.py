"""Light story music for Katha Kosh. Every story gets its own mood: scale, pace, instruments and nature sound.
Rahul's rule (Nov and Dec 2026): never a guitar, tanpura or plucked sound, no drone, nothing heavy. So no note here starts with a
strike and dies away: everything is blown (bamboo flute) or bowed (soft strings, voices, glass) and swells in. Nothing below 170 Hz."""
import numpy as np

SR = 24000
# scale: semitones above the root. Raga-like five and six note scales, so any two notes sit well together.
MOODS = {
    "story":     dict(root=62, scale=[0, 2, 4, 7, 9], beat=0.62, flute=1.0, strings=0.5, glass=0.2),
    "sea":       dict(root=62, scale=[0, 2, 4, 7, 9], beat=0.66, flute=1.0, strings=0.4, glass=0.2, nature="sea", n=0.5),
    "forest":    dict(root=64, scale=[0, 2, 5, 7, 9], beat=0.60, flute=1.0, strings=0.4, nature="birds", n=0.35),
    "tender":    dict(root=65, scale=[0, 2, 4, 7, 9], beat=0.72, flute=0.8, strings=0.4, glass=0.5, nature="night", n=0.15),
    "lonely":    dict(root=62, scale=[0, 2, 3, 7, 9], beat=0.74, flute=1.0, strings=0.5, nature="wind", n=0.22),
    "sacrifice": dict(root=60, scale=[0, 2, 5, 7, 9], beat=0.80, flute=0.55, strings=0.7, voices=0.7),
    "sky":       dict(root=67, scale=[0, 2, 4, 7, 11], beat=0.50, flute=1.0, strings=0.6, nature="wind", n=0.35),
    "mystery":   dict(root=62, scale=[0, 3, 5, 7, 10], beat=0.78, flute=0.7, glass=0.7, voices=0.5, nature="night", n=0.12),
    "heaven":    dict(root=65, scale=[0, 2, 4, 6, 7, 11], beat=0.70, flute=0.6, glass=0.9, voices=0.5),
    "playful":   dict(root=65, scale=[0, 4, 7, 9, 10], beat=0.42, flute=1.0, strings=0.3, short=True),
    "brave":     dict(root=62, scale=[0, 2, 4, 7, 11], beat=0.46, flute=0.8, strings=0.9, shaker=0.5),
    "snow":      dict(root=64, scale=[0, 2, 4, 7, 9], beat=0.76, flute=0.8, glass=0.6, voices=0.35, nature="wind", n=0.25),
    "moon":      dict(root=65, scale=[0, 2, 5, 7, 9], beat=0.78, flute=0.8, glass=0.7, strings=0.3, nature="sea", n=0.25),
}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def _swell(n, a, r):
    a, r = min(int(a * SR), n // 2), min(int(r * SR), n // 2); e = np.ones(n)
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; e[n - r:] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e


def _smooth(x, k):
    return np.convolve(x, np.hanning(k + 2)[1:-1] / np.hanning(k + 2).sum(), "same")


def _flute(f0, f1, d, rng):
    """One breath: slides up from the note before, vibrato arrives late, a little air in the tone."""
    n = int(d * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    f = f * (1 + 0.006 * np.clip((t - 0.25) / 0.5, 0, 1) * np.sin(2 * np.pi * 5.1 * t)); p = 2 * np.pi * np.cumsum(f) / SR
    air = _smooth(rng.normal(size=n), 9) - _smooth(rng.normal(size=n), 40)
    return (np.sin(p) + 0.32 * np.sin(2 * p) + 0.10 * np.sin(3 * p) + 0.10 * air) * _swell(n, min(0.13, d * 0.3), min(0.35, d * 0.45))


def _bowed(freqs, d, kind, a=1.4):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros(n)
    parts = {"strings": [(k, 1 / k ** 1.7) for k in range(1, 7)], "voices": [(1, 1), (2, 0.55), (3, 0.3), (4, 0.06)], "glass": [(1, 1), (2.0, 0.12), (4.0, 0.05)]}[kind]
    for i, f in enumerate(freqs):
        for j, dt in enumerate((-0.004, 0.0, 0.0035)):
            v = 1 + 0.003 * np.sin(2 * np.pi * (4.6 + 0.3 * j) * t + i + j); ph = 2 * np.pi * np.cumsum(f * (1 + dt) * v) / SR
            x += sum(w * np.sin(k * ph + i * 1.7 + j) for k, w in parts)
    return x / (3 * len(freqs)) * _swell(n, a, a * 1.1)


def _nature(kind, n, rng):
    t = np.arange(n) / SR
    if kind in ("sea", "wind"):
        x = _smooth(rng.normal(size=n), 24 if kind == "sea" else 60); x -= _smooth(x, 400); x /= np.abs(x).max()
        return x * (0.35 + 0.65 * np.sin(np.pi * t / (5.2 if kind == "sea" else 7.0)) ** 2)
    x = np.zeros(n)
    if kind == "night":
        for f, r, o in ((4100, 2.1, 0), (4650, 1.6, 0.4)):
            x += np.sin(2 * np.pi * f * t) * np.clip(np.sin(2 * np.pi * 28 * t), 0, 1) * (np.sin(2 * np.pi * r * t / 4 + o) > 0.45)
        return 0.4 * _smooth(x, 5)
    at = 0.6
    while at < n / SR - 1:                                       # birds: short rising calls, two or three together
        f = rng.uniform(2300, 3600)
        for _ in range(rng.integers(2, 5)):
            m = int(rng.uniform(0.07, 0.14) * SR); i = int(at * SR); u = np.arange(m) / m
            if i + m < n: x[i:i + m] += rng.uniform(0.3, 0.9) * np.sin(2 * np.pi * np.cumsum(f * (1 + 0.18 * np.sin(np.pi * u))) / SR) * np.sin(np.pi * u) ** 2
            at += rng.uniform(0.12, 0.2)
        at += rng.uniform(1.6, 3.6)
    return x


def _put(b, at, x, g):
    i = int(at * SR); x = x[:max(0, len(b) - i)]; b[i:i + len(x)] += g * x


def make(seconds, cuts, seed=0, mood="story"):
    M = MOODS[mood]; rng = np.random.default_rng(seed); n = int((seconds + 1) * SR); bed = np.zeros(n); S, beat = M["scale"], M["beat"]
    note = lambda d: hz(M["root"] + 12 * (d // len(S)) + S[d % len(S)])
    bar = 8 * beat
    for k in range(int(seconds / bar) + 2):                     # slow harmony: root, then a neighbour, never a fixed drone
        base = [0, 2, 1, 3][k % 4]; chord = [note(base), note(base + 2), note(base + 4)]
        for kind in ("strings", "voices"):
            if M.get(kind): _put(bed, k * bar, _bowed(chord, bar + 1.6, kind), 0.55 * M[kind])
        if M.get("glass"):
            for j in range(4): _put(bed, (k + j / 4) * bar, _bowed([note(base + len(S) + [0, 2, 4, 1][j])], bar / 4 + 1.0, "glass", 0.5), 0.26 * M["glass"])
    steps = [0, 0, 1, -1, 2, -2, 1]; motif = [(int(rng.choice(steps)), float(rng.choice([1, 1, 2] if not M.get("short") else [0.5, 0.5, 1]))) for _ in range(5)]
    t, last, deg, turn = 1.2, note(len(S)), len(S), 0
    while t < seconds - 1:                                      # one small tune, repeated and varied, with a breath between
        for i, (s, b) in enumerate(motif):
            deg = int(np.clip(deg + s + (int(rng.integers(-1, 2)) if turn % 2 and i > 2 else 0), len(S) - 1, 2 * len(S) + 1)); d = b * beat * (1.0 if not M.get("short") else 0.75)
            if i == len(motif) - 1: d = 2.6 * beat * (1 if not M.get("short") else 1.4)
            _put(bed, t, _flute(last, note(deg), d + 0.18, rng), 0.42 * M["flute"]); last = note(deg); t += b * beat if i < len(motif) - 1 else d
        t += beat * float(rng.choice([2, 3, 4])); turn += 1; deg = len(S) + int(rng.choice([0, 1, 2]))
    if M.get("shaker"):
        for i in range(int(seconds / beat * 2)):
            m = int(0.09 * SR); x = rng.normal(size=m); _put(bed, i * beat / 2, (x - _smooth(x, 5)) * np.sin(np.pi * np.arange(m) / m) ** 2, 0.035 * M["shaker"] * (1 if i % 4 == 0 else 0.5))
    if M.get("nature"): bed += 0.3 * M["n"] * _nature(M["nature"], n, rng)
    x = bed - _smooth(bed, int(SR / 170))                        # nothing heavy underneath
    return x / max(1e-6, np.abs(x).max())
