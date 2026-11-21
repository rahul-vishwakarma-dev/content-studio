"""Light, warm storytelling bed for Katha Kosh (Rahul: no dark/heavy guitar or tanpura plucks, no 'satsang' drone).
Soft major-key pad + sparse bright music-box/flute-like notes + a gentle shimmer on scene changes. Nothing below ~140 Hz."""
import numpy as np

SR = 24000
# D major, I-V-vi-IV (D, A, Bm, G): uplifting, story-like
CHORDS = [[293.7, 370.0, 440.0], [277.2, 329.6, 440.0], [246.9, 293.7, 370.0], [246.9, 293.7, 392.0]]
PENTA = [587.3, 659.3, 740.0, 880.0, 987.8, 1174.7]  # D5 E5 F#5 A5 B5 D6


def _env(n, a, r):
    e = np.ones(n); a = min(a, n // 2); r = min(r, n // 2)
    e[:a] = np.linspace(0, 1, a); e[-r:] *= np.linspace(1, 0, r)
    return e


def _pad(freqs, n):
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * (1 + d) * t + d * 50) for f in freqs for d in (-0.003, 0, 0.003))
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.15 * t)          # slow breathing
    return x / (3 * len(freqs)) * _env(n, int(1.2 * SR), int(1.2 * SR))


def _note(f, n):
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t) + 0.08 * np.sin(2 * np.pi * 3 * f * t)
    return x * np.exp(-t * 2.2) * _env(n, int(0.01 * SR), int(0.2 * SR))


def _shimmer(n):
    t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (1.5 + i)) for i, f in enumerate([1760, 2217, 2637, 3520]))
    return x * _env(n, int(0.05 * SR), int(0.5 * SR)) / 4


def make(seconds, cuts, seed=0):
    rng = np.random.default_rng(seed)
    L = int((seconds + 1) * SR); bed = np.zeros(L)
    bar = 4.0
    for k in range(int(seconds / bar) + 2):
        st = int(k * bar * SR); ln = min(int((bar + 1.2) * SR), L - st)
        if ln > 0: bed[st:st + ln] += 0.55 * _pad(CHORDS[k % 4], ln)
    t = 1.0
    while t < seconds:                          # sparse melody: 1-2 soft notes per bar, never busy
        st = int(t * SR); ln = min(int(2.5 * SR), L - st)
        if ln > 0: bed[st:st + ln] += 0.28 * _note(PENTA[rng.integers(len(PENTA))], ln)
        t += rng.choice([1.0, 1.5, 2.0, 2.0, 3.0])
    for c in cuts:
        st = int(c * SR); ln = min(int(2 * SR), L - st)
        if ln > 0: bed[st:st + ln] += 0.25 * _shimmer(ln)
    return bed / max(1e-6, np.abs(bed).max())
