"""Times the shots to the voice and mixes the sound. Everything except the Kokoro voice is synthesised here, so nothing needs a licence.
Run from the repo root:  python3 productions/rt_midnight_knock/sound.py   (needs numpy and ffmpeg)"""
import json, subprocess, numpy as np
P = "productions/rt_midnight_knock"; SR, FPS = 48000, 30
ep = json.load(open(f"{P}/episode.json")); V = ep["voice"]["narrator"]; words = json.load(open(f"{P}/voice/lines/words.json"))[V]
LEAD, GAP, TAIL, PACE = .05, [.10, .07], .72, 1.1   # PACE: the voice is played this much faster, same pitch
rng = np.random.default_rng(4); T = lambda d: np.arange(int(d * SR)) / SR
def load(i): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{P}/voice/lines/{V}/{i:02d}.flac", "-af", f"atempo={PACE}", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], check=True, capture_output=True).stdout, np.float32)
def low(x, hz): n = len(x); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 4), n)
def high(x, hz): return x - low(x, hz)
at, lines, takes = LEAD, [], []
for i in range(len(ep["lines"])):
    y, w = load(i), [{"t": k["t"], "a": k["a"] / PACE, "b": k["b"] / PACE} for k in words[str(i)]]; a = max(0, w[0]["a"] - .03); b = min(len(y) / SR, w[-1]["b"] + .05)
    y = y[int(a * SR):int(b * SR)].copy(); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); takes.append((at, y))
    lines.append([{"t": k["t"], "f0": round((at + k["a"] - a) * FPS), "f1": round((at + k["b"] - a) * FPS)} for k in w]); at += b - a + (GAP[i] if i < len(GAP) else 0)
F = int(np.ceil((at + TAIL) * FPS)); W = {k["t"].lower().strip(".,"): k["f0"] for l in lines for k in l}
cuts = {"run": 0, "door": W["never"] - 1, "clock": W["after"] - 1, "knock": lines[1][0]["f0"] - 2, "face": lines[2][0]["f0"] - 1, "monster": W["voice"] + 3}
k0 = cuts["knock"] + 3; knocks = [k0, k0 + 8, k0 + 16]
json.dump({"frames": F, "lines": lines, "cuts": cuts, "knocks": knocks}, open(f"{P}/timeline.json", "w"), indent=1)
N = int(F / FPS * SR); voice, fx, bed = np.zeros(N), np.zeros(N), np.zeros(N)
def put(b, y, s, g=1.0): i = int(max(0, s) * SR); y = y[:N - i]; b[i:i + len(y)] += y * g
for s, y in takes: put(voice, y, s)
voice *= .8 / np.abs(voice).max()
def knock(): t = T(.4); return np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 15) + .7 * np.sin(2 * np.pi * 178 * t) * np.exp(-t * 34) + .5 * low(rng.standard_normal(len(t)), 1400) * np.exp(-t * 60)
def slam(): return 1.2 * knock() + .6 * low(rng.standard_normal(int(.4 * SR)), 2400) * np.exp(-T(.4) * 24)
def bell(): t = T(2.2); return sum(g * np.sin(2 * np.pi * 196 * r * t) * np.exp(-t * d) for r, g, d in [(1, 1, 1.8), (2, .6, 2.6), (2.4, .5, 3), (3, .35, 4), (4.5, .2, 6), (.5, .7, 1.4)])
def whoosh(d): t = T(d); return high(low(rng.standard_normal(len(t)), 1800), 250) * np.sin(np.pi * t / d) ** 2
def step(): t = T(.09); return low(rng.standard_normal(len(t)), 900) * np.exp(-t * 55)
def sting():
    t = T(1.3); x = sum(np.sign(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 6.5 * t))) for f in (233, 247, 330, 349)) * np.exp(-t * 1.9); boom = np.sin(2 * np.pi * (36 * t + 2.2 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.4)
    return .16 * low(x, 2600) + 1.1 * boom
for i in range(8): put(fx, step(), i * .19 * .95, .9)
put(fx, whoosh(.35), cuts["door"] / FPS - .2, .7); put(fx, slam(), (cuts["door"] + 6) / FPS, .75); put(fx, bell(), (cuts["clock"] + 3) / FPS, .26)
for k in knocks: put(fx, knock(), k / FPS, .85)
for s in (0, .24): put(fx, knock() * .5, (cuts["face"] + 6) / FPS + s, .5)
t = T(.9); put(fx, np.sin(2 * np.pi * np.cumsum(330 + 130 * t + 45 * np.sin(2 * np.pi * 11 * t)) / SR) ** 5 * np.sin(np.pi * t / .9), (cuts["monster"]) / FPS - .1, .22)   # hinge
put(fx, sting(), cuts["monster"] / FPS, .6)
t = np.arange(N) / SR; bed = .10 * np.sin(2 * np.pi * 55 * t) + .07 * np.sin(2 * np.pi * 82.4 * t + np.sin(2 * np.pi * .7 * t)) + .05 * np.sin(2 * np.pi * 58.3 * t)
for i in range(int(N / SR / .42) + 1):   # music-box tick, a sad little four-note loop
    n = T(.9); put(bed, np.sin(2 * np.pi * [880, 1046.5, 1318.5, 1244.5][i % 4] * n) * np.exp(-n * 6), i * .42, .05)
out = voice + .55 * fx + .6 * bed; fade = int(.12 * SR); out[-fade:] *= np.linspace(1, 0, fade); out = np.tanh(out * 1.1)
raw = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k", f"{P}/voice/mix.m4a"], input=out.astype(np.float32).tobytes(), check=True)
print("frames", F, round(F / FPS, 2), "s", cuts, knocks)
