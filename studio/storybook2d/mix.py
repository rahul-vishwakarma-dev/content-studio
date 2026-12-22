"""Mix a storybook2d film's sound: voice with a little air between lines, a light bed, and soft effects.
python studio/storybook2d/mix.py productions/<film>
Reads script.json ("sound": {gap, tail, fx: [{at: [line, seconds], kind}]}) and voice/; writes voice/track.json and voice/mix.m4a."""
import json, os, subprocess, sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "katha-puppet"))
import bed  # noqa: E402

SR = 48000
LEAD = 0.1  # the picture cuts this long before a line starts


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
    raise ValueError(kind)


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
    music = bed.make(n / SR, cuts[1:], seed=sum(map(ord, script["id"])), mood=sound.get("music", "story"))
    music = np.interp(np.arange(n) / SR, np.arange(len(music)) / bed.SR, music)
    speaking = np.convolve((np.abs(voice) > 0.02).astype(float), np.ones(SR // 5) / (SR // 5), "same")
    out = voice * 0.95 + music * (0.26 - 0.15 * np.clip(speaking, 0, 1))
    for k, fx in enumerate(sound["fx"]):
        x, at = effect(fx["kind"], k + 1), int((cuts[fx["at"][0]] + fx["at"][1]) * SR)
        at = max(0, at)
        x = x[:n - at]
        out[at:at + len(x)] += x
    fade = int(1.1 * SR)
    out[-fade:] *= np.linspace(1, 0, fade)
    out *= 0.9 / np.abs(out).max()
    json.dump({"frames": frames, "cuts": cuts, "lines": lines, "engine": timing["engine"]}, open(os.path.join(voice_dir, "track.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k",
                    os.path.join(voice_dir, "mix.m4a")], input=out.astype(np.float32).tobytes(), check=True)
    print(f"{frames} frames, {frames / 30:.2f} s, cuts {cuts}")


main(sys.argv[1])
