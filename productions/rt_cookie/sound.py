"""Times every shot to the voice and mixes the sound. Everything except the Kokoro voice is synthesised here, so nothing needs a licence.
Run from the repo root:  python3 productions/rt_cookie/sound.py   (needs numpy and ffmpeg)"""
import json, subprocess, numpy as np
P = "productions/rt_cookie"; SR, FPS = 48000, 30
ep = json.load(open(f"{P}/episode.json")); V = ep["voice"]["boy"]; words = json.load(open(f"{P}/voice/lines/words.json"))[V]
PITCH = 1.19   # the voice is raised about 3 semitones, so it sounds like a boy; its speed stays the same
PACE, LEAD, TAIL = 1.03, .05, 2.3
GAP = [.16, .12, .14, .34, .16, .30, .42, .50, .18, .34, .55, .22, .62, .16, 0]   # silence after each line
rng = np.random.default_rng(4); T = lambda d: np.arange(int(d * SR)) / SR
def load(i): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"{P}/voice/lines/{V}/{i:02d}.flac", "-af", f"aresample={SR},asetrate={int(SR * PITCH)},aresample={SR},atempo={PACE / PITCH}", "-f", "f32le", "-ac", "1", "-"], check=True, capture_output=True).stdout, np.float32)
def low(x, hz): n = len(x); f = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 4), n)
def high(x, hz): return x - low(x, hz)
at, lines, takes = LEAD, [], []
for i in range(len(ep["lines"])):
    y, w = load(i), [{"t": k["t"], "a": k["a"] / PACE, "b": k["b"] / PACE} for k in words[str(i)]]; a = max(0, w[0]["a"] - .03); b = min(len(y) / SR, w[-1]["b"] + .05)
    y = y[int(a * SR):int(b * SR)].copy(); n = int(.008 * SR); y[:n] *= np.linspace(0, 1, n); y[-n:] *= np.linspace(1, 0, n); takes.append((at, y))
    lines.append([{"t": k["t"], "f0": round((at + k["a"] - a) * FPS), "f1": round((at + k["b"] - a) * FPS)} for k in w]); at += b - a + GAP[i]
F = int(np.ceil((at + TAIL) * FPS)); w = lambda l, i=0: max(0, lines[l][i]["f0"] - 1); end = lines[14][-1]["f1"]
cuts = {"hook": 0, "clock": w(0, 3), "plates": w(0, 5), "big": w(0, 8), "baker": w(1), "cakes": w(1, 3), "mayor": w(2), "roast": w(2, 4), "empty": w(3), "fist": w(3, 6), "table": w(4) - 3, "close": w(4, 3), "whisper": w(5), "hide": w(5, 2),
        "k1": w(6), "k2": w(6, 1), "k3": w(6, 2), "cookie": w(7), "walk": w(7, 6), "open": w(7, 8) + 6, "rise": w(8) - 4, "sorry": w(8, 3) + 3, "look": w(9), "brk": w(9, 5), "give": w(10), "joy": w(10, 4), "sit": w(11), "sad": w(11, 4), "alone": w(12), "wide": w(12, 5),
        "party": w(13) - 8, "cook": w(13, 7), "taste": w(14), "town": end + 6, "offer": end + 32}
knocks = [cuts["fist"] + 5, cuts["fist"] + 11, cuts["fist"] + 17, cuts["k1"] + 2, cuts["k2"] + 2, cuts["k3"] + 2]; snap = lines[9][7]["f0"] + 3; ill = lines[14][4]["f0"]
json.dump({"frames": F, "lines": lines, "cuts": cuts, "knocks": knocks, "snap": snap, "ill": ill}, open(f"{P}/timeline.json", "w"), indent=1)
N = int(F / FPS * SR); voice, fx, bed = np.zeros(N), np.zeros(N), np.zeros(N); C = {k: v / FPS for k, v in cuts.items()}
def put(b, y, s, g=1.0): i = int(max(0, s) * SR); y = y[:max(0, N - i)]; b[i:i + len(y)] += y * g
for s, y in takes: put(voice, y / (np.sqrt(np.mean(y ** 2)) + 1e-6), s)
voice = high(voice, 90); voice *= .8 / np.abs(voice).max(); voice = np.tanh(voice * 1.6) / 1.3
# ---- effects
def knock(): t = T(.4); return np.sin(2 * np.pi * (62 * t + 1.6 * (1 - np.exp(-t * 40)))) * np.exp(-t * 15) + .7 * np.sin(2 * np.pi * 178 * t) * np.exp(-t * 34) + .5 * low(rng.standard_normal(len(t)), 1400) * np.exp(-t * 60)
def stomp(): t = T(.8); return np.sin(2 * np.pi * (34 * t + 2 * (1 - np.exp(-t * 18)))) * np.exp(-t * 6) + .35 * low(rng.standard_normal(len(t)), 500) * np.exp(-t * 14)
def bell(): t = T(2.6); return sum(g * np.sin(2 * np.pi * 196 * r * t) * np.exp(-t * d) for r, g, d in [(1, 1, 1.8), (2, .6, 2.6), (2.4, .5, 3), (3, .35, 4), (4.5, .2, 6), (.5, .7, 1.4)])
def whoosh(d=.3): t = T(d); return high(low(rng.standard_normal(len(t)), 1800), 250) * np.sin(np.pi * t / d) ** 2
def pop(f=520): t = T(.14); return np.sin(2 * np.pi * (f * t + 1.1 * (1 - np.exp(-t * 60)))) * np.exp(-t * 30)
def step(): t = T(.09); return low(rng.standard_normal(len(t)), 900) * np.exp(-t * 55)
def ding(f=1320): t = T(1.1); return sum(g * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, g, d in [(1, 1, 4), (2, .4, 6), (3, .2, 9)])
def crack(): t = T(.22); return high(rng.standard_normal(len(t)), 1500) * (np.exp(-t * 70) + .6 * np.exp(-np.abs(t - .05) * 160) + .4 * np.exp(-np.abs(t - .1) * 200)) + .5 * np.sin(2 * np.pi * 240 * t) * np.exp(-t * 45)
def hinge(): t = T(.9); return np.sin(2 * np.pi * np.cumsum(330 + 130 * t + 45 * np.sin(2 * np.pi * 11 * t)) / SR) ** 5 * np.sin(np.pi * t / .9)
def growl(d=1.1, f=58): t = T(d); return low(np.sign(np.sin(2 * np.pi * f * t + 2.2 * np.sin(2 * np.pi * 23 * t))) * (1 + .5 * low(rng.standard_normal(len(t)), 30)), 420) * np.sin(np.pi * t / d) ** .7
def sting(): t = T(1.3); x = sum(np.sign(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 6.5 * t))) for f in (233, 247, 330, 349)) * np.exp(-t * 1.9); return .14 * low(x, 2600) + np.sin(2 * np.pi * (36 * t + 2.2 * (1 - np.exp(-t * 14)))) * np.exp(-t * 2.4)
def bubble(): f = 260 + 240 * rng.random(); t = T(.1); return np.sin(2 * np.pi * (f * t + 1800 * t * t)) * np.sin(np.pi * t / .1)
def chomp(): t = T(.12); return high(low(rng.standard_normal(len(t)), 3800), 500) * np.exp(-t * 40)
put(fx, sting(), 0, .34); put(fx, growl(), .1, .22); put(fx, bell(), C["clock"] + .05, .3); put(fx, stomp(), C["plates"] + .12, .7); put(fx, growl(.9, 66), C["big"], .3)
for c in ("baker", "mayor", "table", "whisper", "give", "taste"): put(fx, whoosh(.24), C[c] - .1, .3)
for i in range(7): put(fx, pop(420 + 60 * i), C["cakes"] + .05 * i, .3)
put(fx, ding(1568), C["roast"] + .1, .16); put(fx, stomp(), C["empty"] + .1, .9); put(fx, stomp(), C["empty"] + .55, .7); put(fx, whoosh(.3), C["hide"] - .05, .55)
for i, k in enumerate(knocks): put(fx, knock(), k / FPS, .62 if i < 3 else 1)
put(fx, ding(1046), C["cookie"] + .1, .12); [put(fx, step(), C["walk"] + .17 * i, .8) for i in range(4)]; put(fx, hinge(), C["open"], .2); put(fx, sting(), C["rise"], .42); put(fx, stomp(), C["rise"] + .12, .9); put(fx, growl(1.2, 50), C["rise"] + .1, .3)
put(fx, crack(), snap / FPS, .6); put(fx, pop(620), C["give"] + .35, .3); [put(fx, ding(f), C["joy"] + .1 + .09 * i, .1) for i, f in enumerate((1046, 1318, 1568))]; [put(fx, chomp(), C["sit"] + .2 + .27 * i, .35) for i in range(4)]
put(fx, whoosh(.45), C["party"] - .15, .5); [put(fx, bubble(), C["cook"] - .3 + .09 * i + .05 * rng.random(), .16) for i in range(34)]; put(fx, pop(180), ill / FPS, .5); [put(fx, pop(190 - 14 * i), C["town"] + .1 * i, .4) for i in range(5)]; put(fx, ding(1568), C["offer"] + .25, .18); put(fx, whoosh(.3), C["offer"] - .1, .4)
# ---- music: spooky, then warm once he shares, then a silly dance for the supper
def pluck(f, d=1.2, soft=.5):
    n = int(SR / f); buf = low(rng.uniform(-1, 1, max(n, 8)), 9000 * (1 - soft) + 900); out = np.empty(int(d * SR)); m = len(buf); k = 0
    while k < len(out): e = min(m, len(out) - k); out[k:k + e] = buf[:e]; k += e; buf = .497 * (buf + np.roll(buf, 1))
    return out * np.linspace(1, 0, len(out)) ** .5 / (np.abs(out).max() + 1e-6)
def pad(fs, d): t = T(d); return sum(np.sin(2 * np.pi * f * t + .4 * np.sin(2 * np.pi * 4.6 * t)) + .3 * np.sin(4 * np.pi * f * t) for f in fs) / len(fs) * np.minimum(1, np.minimum(t / .25, (d - t) / .3))
def box(f): t = T(.9); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 20)) * np.exp(-t * 6)
m = lambda n: 440 * 2 ** ((n - 69) / 12)
t1, t2 = C["brk"], C["party"]; t = T(t1 + .2); dr = (.10 * np.sin(2 * np.pi * 55 * t) + .07 * np.sin(2 * np.pi * 82.4 * t + np.sin(2 * np.pi * .7 * t))) * np.minimum(1, (t1 + .2 - t) / .4); put(bed, dr, 0)
beat = .3; seq = [69, 72, 76, 75, 69, 72, 77, 76, 68, 71, 76, 74, 69, 72, 76, 81]
for i in range(int(t1 / beat)): put(bed, box(m(seq[i % 16])), i * beat, .07); (i % 4 == 0) and put(bed, pluck(m([45, 41, 40, 45][i // 4 % 4]), .9, .8), i * beat, .2); (i % 2) and put(bed, pluck(m(57 + (i % 4)), .12, .4), i * beat, .07)
ch = [(48, 64, 67, 72), (45, 60, 64, 69), (41, 60, 65, 69), (43, 59, 62, 67)]; n = int(np.ceil((t2 - t1) / 1.6)); mel = [76, 79, 84, 79, 72, 76, 81, 76, 69, 72, 77, 81, 71, 74, 79, 83]
for i in range(n):
    c = ch[i % 4]; s = t1 + i * 1.6; d = min(1.75, t2 - s + .1)
    if d < .2: break
    put(bed, pad([m(x) for x in c], d), s, .13)
    for j in range(4):
        if s + j * .4 < t2 - .1: put(bed, pluck(m(mel[(i % 4) * 4 + j]), 1.1, .7), s + j * .4, .12)
b = .2; tune = [72, 76, 79, 76, 81, 79, 76, 72, 74, 77, 81, 77, 79, 76, 74, 71]; base = [(48, 55, (64, 67)), (41, 48, (65, 69)), (43, 50, (62, 67)), (48, 43, (64, 67))]
for i in range(int((F / FPS - t2) / b)):
    s = t2 + i * b; r, q, ho = base[i // 8 % 4]
    if i % 4 == 0: put(bed, pluck(m(r if i % 8 == 0 else q), .5, .7), s, .3)
    if i % 4 == 2: [put(bed, pluck(m(x), .22, .2), s, .1) for x in ho]; put(bed, high(rng.standard_normal(int(.05 * SR)), 6000) * np.exp(-T(.05) * 70), s, .05)
    if s < C["offer"] + .9 and i % 16 not in (7, 15): put(bed, pluck(m(tune[i % 16]), .45, .25), s, .16)
env = np.sqrt(np.maximum(0, low(voice ** 2, 4))); duck = 1 - .4 * np.clip(env / (env.max() * .5), 0, 1)
out = voice + .5 * fx + .95 * bed * duck; fade = int(.25 * SR); out[-fade:] *= np.linspace(1, 0, fade); out = np.tanh(out * 1.05)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k", f"{P}/voice/mix.m4a"], input=out.astype(np.float32).tobytes(), check=True)
print("frames", F, round(F / FPS, 2), "s", cuts, knocks)
