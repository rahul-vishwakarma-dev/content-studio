"""Free English voice (Kokoro-82M, Apache 2.0). Runs on a GitHub runner:  python studio/cartoon_kit/kokoro_voice.py productions/<film>
Reads `lines` (who, text) and `voice` from episode.json. Makes every line in every voice listed under voice.audition (or only the chosen ones when there is no
audition) and writes voice/lines/<voice>/<NN>.flac, voice/lines/words.json (word times from the model itself) and voice/audition_<who>_<voice>.mp3 to listen to.
Each voice gets numbers in voice/audition.json: seconds, pitch, pitch range in semitones, and the share of words that Whisper hears wrong."""
import json, os, re, subprocess, sys
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
from kokoro import KPipeline
P = sys.argv[1]; SR = 24000
ep = json.load(open(f"{P}/episode.json")); V = ep["voice"]; V_OUT = f"{P}/voice"
cast = V.get("audition") or {w: [V[w]] for w in {l["who"] for l in ep["lines"]}}
pipes, words, report = {}, {}, {}
asr = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z' ]", " ", s.lower().replace("’", "'")).split()
def wer(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, d[0] = d[0], i
        for j, y in enumerate(b, 1): prev, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prev + (x != y))
    return d[-1] / len(a)
def say(voice, text, speed):
    lang = voice[0]
    if lang not in pipes: pipes[lang] = KPipeline(lang_code=lang, repo_id="hexgrad/Kokoro-82M"); pipes[lang].g2p.lexicon.golds.update(V.get("names", {}))   # names it would guess wrong
    audio, ws, t0 = [], [], 0.0
    for r in pipes[lang](text, voice=voice, speed=speed):
        new = True
        for k in r.tokens or []:
            if k.start_ts is None or not re.search(r"\w", k.text):          # punctuation joins the word before it
                if ws: ws[-1]["t"] += k.text
            elif new: ws.append({"t": k.text, "a": k.start_ts + t0, "b": k.end_ts + t0})
            else: ws[-1]["t"] += k.text; ws[-1]["b"] = k.end_ts + t0
            new = bool(k.whitespace)
        a = r.audio.numpy(); audio.append(a); t0 += len(a) / SR
    return np.concatenate(audio), ws
for who, voices in cast.items():
    for voice in voices:
        os.makedirs(f"{V_OUT}/lines/{voice}", exist_ok=True); take = []
        for i, l in enumerate(ep["lines"]):
            if l["who"] != who: continue
            y, ws = say(voice, l["text"], V["speed"][who])
            sf.write(f"{V_OUT}/lines/{voice}/{i:02d}.flac", y, SR); words.setdefault(voice, {})[str(i)] = ws; take += [y, np.zeros(int(.25 * SR), np.float32)]
        y = np.concatenate(take); f0 = librosa.pyin(y, fmin=60, fmax=420, sr=SR)[0]; f0 = f0[~np.isnan(f0)]
        sf.write("/tmp/a.wav", y, SR); heard = " ".join(s.text for s in asr.transcribe(librosa.resample(y, orig_sr=SR, target_sr=16000).astype(np.float32), language="en")[0]); want = " ".join(l["text"] for l in ep["lines"] if l["who"] == who)
        f0 = f0 if len(f0) else np.array([1.0])   # a one-word line can be too short to measure
        report[f"{who}/{voice}"] = {"seconds": round(len(y) / SR, 1), "pitch_hz": round(float(np.median(f0))), "pitch_range_st": round(float(12 * np.log2(np.percentile(f0, 95) / np.percentile(f0, 5))), 1), "word_error": round(wer(norm(want), norm(heard)), 3), "heard": heard.strip()}
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "/tmp/a.wav", "-b:a", "96k", f"{V_OUT}/audition_{who}_{voice}.mp3"], check=True)
        print(who, voice, report[f"{who}/{voice}"], flush=True)
json.dump(words, open(f"{V_OUT}/lines/words.json", "w"), indent=1); json.dump(report, open(f"{V_OUT}/audition.json", "w"), indent=1)
