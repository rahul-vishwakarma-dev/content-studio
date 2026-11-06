"""Tanpura drone + temple bells + water ambience, ducked under the narration."""
import json, os
import numpy as np, soundfile as sf

SR = 24000


def _pluck(f, L, decay=1.2):
    tt = np.arange(L) / SR
    s = np.zeros(L)
    for h in range(1, 18):
        s += (1 / h ** 0.75) * np.sin(2 * np.pi * f * h * tt * (1 + 0.0004 * h)) * np.exp(-tt * decay * (1 + h * 0.05))
    s *= 1 + 0.25 * np.sin(2 * np.pi * 1.7 * tt)
    return s * np.minimum(1, tt / 0.01)


def _bell(L, f0=520):
    tt = np.arange(L) / SR
    s = np.zeros(L)
    for r, a, d in ((1, 1, 0.9), (2.76, 0.5, 1.6), (5.4, 0.3, 2.5), (8.93, 0.15, 3.5), (0.5, 0.4, 0.6)):
        s += a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt * d)
    return s * np.minimum(1, tt / 0.003)


def mix(workdir, seed=7):
    tim = json.load(open(os.path.join(workdir, "timing.json")))
    segs = tim["segments"]
    voice, _ = sf.read(os.path.join(workdir, "voice.wav"))
    dur = len(voice) / SR + 1.5
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)

    sa = 138.6 * (1.0 if seed % 2 else 1.06)  # vary key a little per episode
    notes = [sa * 0.75, sa, sa, sa / 2]
    tan = np.zeros(n)
    step = 0.95
    for i in range(int(dur / step)):
        s = int(i * step * SR)
        L = min(int(3.5 * SR), n - s)
        if L <= 0:
            break
        tan[s:s + L] += _pluck(notes[i % 4], L)
    tan /= np.abs(tan).max()

    bells = np.zeros(n)
    marks = [0.0] + [s["start"] - 0.4 for s in segs if s.get("bell") or s["bg"] == "cta"]
    for at in marks:
        s = int(max(at, 0) * SR)
        L = min(int(4 * SR), n - s)
        if L > 0:
            bells[s:s + L] += _bell(L)
    if np.abs(bells).max() > 0:
        bells /= np.abs(bells).max()

    water = np.convolve(rng.standard_normal(n), np.ones(60) / 60, "same")
    water = water / np.abs(water).max() * (0.6 + 0.4 * np.sin(2 * np.pi * t / 5.5))
    gate = np.zeros(n)
    for s in segs:
        if s["bg"] in ("sea", "river"):
            a0, a1 = s["start"] - 0.5, s["end"] + 0.5
            gate = np.maximum(gate, np.clip(np.minimum((t - a0) / 1.0, (a1 - t) / 1.0), 0, 1))
    water *= gate

    music = 0.13 * tan + 0.22 * bells + 0.10 * water
    music *= np.minimum(1, t / 1.5) * np.minimum(1, (dur - t) / 2)
    v = np.zeros(n)
    v[:len(voice)] = voice
    act = np.convolve(np.abs(v) > 0.02, np.ones(int(0.2 * SR)) / (0.2 * SR), "same")
    out = v + music * (1 - 0.35 * np.clip(act * 3, 0, 1))
    out /= max(1.0, np.abs(out).max() / 0.97)
    sf.write(os.path.join(workdir, "mix.wav"), out, SR)
