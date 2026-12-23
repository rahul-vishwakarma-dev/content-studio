"""Mix a storybook2d film's sound: voice with a little air between lines, the story's tune far below it, and soft effects.
python studio/storybook2d/mix.py productions/<film>
Reads script.json ("sound": {gap, tail, music, fx: [{at: [line, seconds], kind}]}) and voice/; writes voice/track.json and voice/mix.m4a.

THE SOUND STANDARD (Rahul, 22 Dec 2026: every word must be easy to follow, music fits the story, nothing random):
- Music is one of the fixed tunes in assets/story_music/tracks.json, picked by the story's mood. Any other mood stops the build.
- The voice is brought to the same level in every film first; takes differ by more than 10 dB as they come.
- Music sits UNDER dB below the voice while someone speaks and PAUSE dB below it between lines, with its 900-4000 Hz part turned
  down, because that is where Hindi consonants are.
- The finished mix is measured. A film that misses the limits in check() is not built, so it can't be posted."""
import json, os, re, subprocess, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TUNES = os.path.join(ROOT, "assets", "story_music")
SR = 48000
LEAD = 0.1  # the picture cuts this long before a line starts
UNDER, PAUSE, FX = 24, 20, 15   # the reel Rahul sent as the target (22 Dec 2026) has its music about 20 dB down between lines. dB below the voice: music under speech, music between lines, effects
FINAL = -14.0                   # LUFS of the finished film


def spectrum_gain(x, gain):
    """Filter x with a gain curve gain(frequency)."""
    n = 1 << int(np.ceil(np.log2(len(x) + SR)))
    return np.fft.irfft(np.fft.rfft(x, n) * gain(np.fft.rfftfreq(n, 1 / SR)), n)[:len(x)]


def k_weight(f):
    """Size of the ITU-R BS.1770 loudness filter at 48 kHz."""
    z = np.exp(-2j * np.pi * f / SR)
    shelf = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z ** 2) / (1 - 1.69065929318241 * z + 0.73248077421585 * z ** 2)
    high = (1 - 2 * z + z ** 2) / (1 - 1.99004745483398 * z + 0.99007225036621 * z ** 2)
    return np.abs(shelf * high)


def level(x, where=None, band=None):
    """Loudness in dB (LUFS scale, one channel heard on both sides) of the samples in `where`; band = (low, high) Hz only."""
    y = spectrum_gain(x, (lambda f: ((f > band[0]) & (f < band[1])).astype(float)) if band else k_weight)
    y = y if where is None else y[where]
    return -0.691 + 10 * np.log10(2 * np.mean(y ** 2) + 1e-12)


db = lambda d: 10 ** (d / 20)


def ffmpeg(x, chain, out):
    """Run mono samples through an ffmpeg filter chain. out = extra output arguments, or None to get the samples back."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", chain] + (out or ["-f", "f32le", "-ar", str(SR), "-ac", "1", "-"]),
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32).astype(float) if not out else None


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(float)


def smooth(x, seconds):
    """Moving average over `seconds`."""
    k = max(1, int(seconds * SR)); c = np.cumsum(np.concatenate([np.full(k // 2 + 1, x[0]), x, np.full(k - k // 2, x[-1])]))
    return ((c[k:] - c[:-k]) / k)[:len(x)]


def tune(mood, n):
    """The tune for this mood, n samples long, evened out, with the band of the consonants turned down."""
    book = json.load(open(os.path.join(TUNES, "tracks.json"), encoding="utf-8"))["tracks"]
    names = [k for k, t in book.items() if mood in t["moods"]]
    if not names: sys.exit(f"STOP: no tune for the mood '{mood}'. Moods: {', '.join(m for t in book.values() for m in t['moods'])}")
    x = decode(os.path.join(TUNES, names[0] + ".mp3"))
    loud = np.flatnonzero(np.abs(x) > 0.02 * np.abs(x).max()); x = x[loud[0]:loud[-1]]
    fade = int(1.5 * SR); ramp = np.sin(np.linspace(0, np.pi / 2, fade)) ** 2
    while len(x) < n:                                            # a longer film: the tune starts again under its own ending
        x = np.concatenate([x[:-fade], x[-fade:] * ramp[::-1] + x[:fade] * ramp, x[fade:]])
    x = x[:n].copy(); x[:fade // 3] *= ramp[::3][:fade // 3]
    low = lambda f: 1 / np.sqrt(1 + (65 / np.maximum(f, 1)) ** 6)
    dip = lambda f: db(-8 * np.exp(-(np.log2(np.maximum(f, 1) / 1900) / 1.1) ** 2) - 12 / (1 + (5000 / np.maximum(f, 1)) ** 4))
    x = spectrum_gain(x, lambda f: low(f) * dip(f))
    body = np.sqrt(smooth(spectrum_gain(x, k_weight) ** 2, 3.0)); usual = np.median(body)
    return names[0], x * np.clip(usual / np.maximum(body, usual / 8), 0.3, 2.0)   # a swell in the tune never climbs over the voice


def swell(n, seed, peak):
    """Breath of filtered noise that rises to `peak` (0..1 of its length) and falls away."""
    x = np.random.default_rng(seed).normal(size=n)
    x = np.convolve(x, np.hanning(90) / 45, "same") - np.convolve(x, np.hanning(900) / 450, "same") * 0.6
    u = np.arange(n) / n
    return x / np.abs(x).max() * np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 2)


def effect(kind, seed):
    if kind == "whoosh":
        return 0.17 * swell(int(0.95 * SR), seed, 0.6)
    if kind == "land":
        t = np.arange(int(0.8 * SR)) / SR
        return 0.34 * np.sin(2 * np.pi * (95 * t - 28 * t ** 2)) * np.exp(-t * 9) + 0.09 * swell(len(t), seed, 0.04)
    if kind == "leaves":
        return 0.07 * swell(int(1.6 * SR), seed, 0.25)
    if kind == "waves":
        x = np.convolve(swell(int(2.6 * SR), seed, 0.42), np.hanning(240) / 120, "same")
        return 0.13 * x / np.abs(x).max()
    if kind == "bell":
        t = np.arange(int(2.6 * SR)) / SR
        return 0.075 * sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((1318, 1, 1.7), (2640, 0.45, 2.8), (3960, 0.2, 4.2)))
    if kind == "snap":      # a steel rope gives way: crack and a short metallic twang
        t = np.arange(int(0.7 * SR)) / SR; n = np.random.default_rng(seed).normal(size=len(t))
        return 0.5 * n * np.exp(-t * 70) + 0.16 * sum(np.sin(2 * np.pi * f * t * (1 - 0.12 * t)) * np.exp(-t * d) for f, d in ((410, 9), (905, 12), (1490, 16)))
    if kind == "clank":     # heavy metal catch
        t = np.arange(int(0.9 * SR)) / SR; n = np.random.default_rng(seed).normal(size=len(t))
        return 0.3 * np.sin(2 * np.pi * 88 * t) * np.exp(-t * 13) + 0.22 * n * np.exp(-t * 90) + 0.1 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((523, 8), (1187, 11), (2093, 15)))
    if kind == "brake":     # steel jaws dragging along a rail until it stops
        t = np.arange(int(0.75 * SR)) / SR; n = np.random.default_rng(seed).normal(size=len(t)); n = np.convolve(n, np.hanning(16) / 8, "same")
        return 0.16 * (n * 0.5 + 0.6 * np.sin(2 * np.pi * (1250 * t - 420 * t ** 2) + 2.2 * np.sin(2 * np.pi * 47 * t))) * np.minimum(1, t * 30) * np.clip((0.75 - t) / 0.3, 0, 1)
    if kind == "fall":      # wind rushing past
        x = np.convolve(swell(int(2.2 * SR), seed, 0.8), np.hanning(150) / 75, "same"); return 0.2 * x / np.abs(x).max()
    if kind == "pop":       # a small round burst: popcorn, a bubble, something appearing
        t = np.arange(int(0.22 * SR)) / SR; n = np.random.default_rng(seed).normal(size=len(t))
        return 0.3 * np.sin(2 * np.pi * (520 * t - 900 * t ** 2)) * np.exp(-t * 32) + 0.12 * n * np.exp(-t * 160)
    if kind == "zap":       # electric spark
        t = np.arange(int(0.4 * SR)) / SR; r = np.random.default_rng(seed); n = r.normal(size=len(t))
        return 0.3 * n * np.exp(-t * 11) * (np.sin(2 * np.pi * 61 * t + 3 * np.sin(2 * np.pi * 23 * t)) > 0.2) + 0.3 * n * np.exp(-t * 120)
    if kind == "sizzle":    # heat, steam, something fizzing
        x = np.random.default_rng(seed).normal(size=int(1.5 * SR)); x = np.diff(x, prepend=0); u = np.arange(len(x)) / len(x)
        return 0.05 * x * np.minimum(1, u * 6) * (1 - u) ** 1.5
    raise ValueError(kind)


def check(voice, back, music, talk, lines, final):
    """The limits every film has to meet. Returns (numbers, faults)."""
    speech = (500, 4000)
    gap = level(voice, talk) - level(back, talk)
    clear = level(voice, talk, speech) - level(back, talk, speech)
    each = [level(voice[a:b]) - level(back[a:b]) for a, b in ((int(l["start"] * SR), int(l["end"] * SR)) for l in lines)]
    seen = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", final, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    loud = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", seen)[-1]); peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", seen)[-1])
    got = {"voice_over_music": round(level(voice, talk) - level(music, talk), 1), "voice_over_all": round(gap, 1), "voice_over_all_500_4000hz": round(clear, 1),
           "weakest_line": round(min(each), 1), "loudness": loud, "peak": peak}
    faults = [f"{k} is {got[k]}, needs {want}" for k, ok, want in (
        ("voice_over_music", got["voice_over_music"] >= 22, "22 dB or more"), ("voice_over_all", gap >= 17, "17 dB or more"),
        ("voice_over_all_500_4000hz", clear >= 18, "18 dB or more"), ("weakest_line", min(each) >= 11, "11 dB or more"),
        ("loudness", abs(loud - FINAL) <= 1, "-15 to -13 LUFS"), ("peak", peak <= -1, "-1 dB or less")) if not ok]
    return got, faults


def main(prod):
    voice_dir = os.path.join(prod, "voice")
    script = json.load(open(os.path.join(prod, "script.json"), encoding="utf-8"))
    timing = json.load(open(os.path.join(voice_dir, "timing.json"), encoding="utf-8"))
    sound = script["sound"]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(voice_dir, "voice.mp3"), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    source = np.frombuffer(raw, dtype=np.float32).astype(float)
    spoken = [s for s in timing["segments"] if s["text"]]
    assert [s["text"] for s in spoken] == [s["text"] for s in script["segments"]], "voice was made from another script"
    lines = []
    for i, s in enumerate(spoken):
        shift = i * sound["gap"]
        lines.append({"start": round(s["start"] + shift, 3), "end": round(s["end"] + shift, 3), "key": script["segments"][i].get("key", []),
                      "words": [[w, round(a + shift, 3), round(b + shift, 3)] for w, a, b in s["words"]]})
    frames = int(np.ceil((lines[-1]["end"] + sound["tail"]) * 30))
    n = int(frames / 30 * SR)
    voice = np.zeros(n)
    for i, s in enumerate(spoken):
        a, b = int((s["start"] - 0.05) * SR), int((s["end"] + 0.1) * SR)
        part, at = source[a:b], int((lines[i]["start"] - 0.05) * SR)
        voice[at:at + len(part)] += part[:n - at]
    cuts = [0] + [round(line["start"] - LEAD, 3) for line in lines[1:]]
    talk = np.zeros(n, bool)
    for line in lines: talk[int(line["start"] * SR):int(line["end"] * SR)] = True
    voice = spectrum_gain(voice, lambda f: 1 / np.sqrt(1 + (75 / np.maximum(f, 1)) ** 8))
    voice = ffmpeg(voice * db(-20 - level(voice, talk)), "acompressor=threshold=-22dB:ratio=2.5:attack=8:release=140:knee=6", None)[:n]   # quiet words come up
    voice *= db(FINAL - level(voice, talk)); loudest = level(voice, talk)
    name, music = tune(sound.get("music", "story"), n)
    near = np.convolve(talk[::480].astype(float), np.ones(31), "same") > 0   # speech within 0.15 s: the music goes down before the line starts
    duck = smooth(np.interp(np.arange(n), np.arange(len(near)) * 480, near.astype(float)), 0.35)
    music *= db(loudest - level(music, talk)) * db(-PAUSE - (UNDER - PAUSE) * duck)
    effects = np.zeros(n)
    for k, fx in enumerate(sound["fx"]):
        when = lines[fx["word"][0]]["words"][fx["word"][1]][1] + fx.get("plus", 0) if "word" in fx else cuts[fx["at"][0]] + fx["at"][1]   # "word": [line, word] lands on that spoken word
        x, at = effect(fx["kind"], k + 1), max(0, int(when * SR))
        x = x[:n - at] * db(min(0, loudest - FX - level(x)))
        effects[at:at + len(x)] += x
    fade = int(1.1 * SR)
    end = np.ones(n); end[-fade:] = np.linspace(1, 0, fade)
    music, effects = music * end, effects * end
    json.dump({"frames": frames, "cuts": cuts, "lines": lines, "engine": timing["engine"]}, open(os.path.join(voice_dir, "track.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    final, trim = os.path.join(voice_dir, "mix.m4a"), 0.0
    for _ in range(3):   # the limiter takes a little loudness away, so set the level again until it fits
        ffmpeg((voice + music + effects) * db(trim), "alimiter=limit=0.79:attack=4:release=80:level=false,pan=stereo|c0=c0|c1=c0", ["-ar", str(SR), "-c:a", "aac", "-b:a", "192k", final])
        got, faults = check(voice, music + effects, music, talk, lines, final)
        if abs(got["loudness"] - FINAL) <= 0.5: break
        trim += FINAL - got["loudness"]
    print(f"SOUND {script['id']}: tune {name} ({sound.get('music', 'story')}) {json.dumps(got)} {'FAILED: ' + '; '.join(faults) if faults else 'OK'}")
    if faults: sys.exit(1)
    print(f"{frames} frames, {frames / 30:.2f} s, cuts {cuts}")


if __name__ == "__main__":
    main(sys.argv[1])
