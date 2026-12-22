"""Voice a storybook2d film from its script.json with the engines named in KK_TTS.
python studio/storybook2d/voice.py productions/<film>  ->  productions/<film>/voice/{voice.mp3,timing.json}

KK_TTS=eleven is the channel's own voice, Viraj (Rahul, 22 Dec 2026), on a paid ElevenLabs plan. script.json "narrator" names the
version that fits the story's mood; one version tells the whole film. It never falls back to another voice: it stops instead, and
the voice already saved stays. The free engines never replace such a take. After a take Gemini listens to it, and voice/check.json holds what it heard and any word said wrongly."""
import base64, json, os, shutil, subprocess, sys, tempfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from kk import tts  # noqa: E402

VIRAJ = {"devotional": "uuyFQegRan8rpIQCGu9K",   # calm: serious, sacred stories
         "suspense": "K24eC7JpUgk8zMtQYrpV",     # mystery, curses, the unknown
         "expressive": "3AMU7jXQuQa3oRvRqUmb",   # wonder, family, tenderness
         "energetic": "FmBhnvP58BK0vz65OOj7"}    # brave deeds, battles


GOAL, FASTEST, PAUSE = 29.5, 1.2, 0.42   # seconds of speech to aim for, the most a take is sped up, the longest pause inside a line


def tidy(wav, timing):
    """Shorten long pauses inside a line and speed a slow take up a little (same pitch), so a film stays near 30 seconds."""
    import numpy as np, soundfile as sf
    a, sr = sf.read(wav)
    cuts = []
    for s in timing["segments"]:
        for (_, _, e), (_, b, _) in zip(s["words"], s["words"][1:]):
            mid, extra = (e + b) / 2, b - e - PAUSE
            piece = a[int((mid - extra / 2) * sr):int((mid + extra / 2) * sr)]
            if extra > 0.05 and np.abs(piece).max() < 0.05: cuts.append((mid - extra / 2, extra))
    keep = np.ones(len(a), bool)
    for t, d in cuts: keep[int(t * sr):int((t + d) * sr)] = False
    sf.write(wav, a[keep], sr)
    left = timing["segments"][-1]["end"] - sum(d for _, d in cuts)
    speed = min(FASTEST, max(1.0, left / GOAL))
    if speed > 1.02:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", f"atempo={speed:.4f}", wav + ".fast.wav"], check=True)
        os.replace(wav + ".fast.wav", wav)
    else: speed = 1.0
    at = lambda t: round((t - sum(min(d, max(0, t - c)) for c, d in cuts)) / speed, 3)
    for s in timing["segments"]:
        s["start"], s["end"] = at(s["start"]), at(s["end"])
        s["words"] = [[w, at(x), at(y)] for w, x, y in s["words"]]
    if "duration" in timing: timing["duration"] = at(timing["duration"])
    print(f"pace: {len(cuts)} pauses shortened, speed {speed:.2f}, last word at {timing['segments'][-1]['end']:.1f} s")


def listen(mp3, text):
    import requests
    ask = ("Listen to this Hindi narration. The script is: " + text + "\nReply as JSON: {\"heard\": the words you hear, in Devanagari, "
           "\"wrong_words\": [script words that are missing or clearly said wrongly], \"note\": one short English sentence}")
    parts = [{"text": ask}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(mp3, "rb").read()).decode()}}]
    for wait, m in enumerate(("gemini-3-flash-preview", "gemini-flash-latest", "gemini-2.5-flash", "gemini-3-flash-preview", "gemini-flash-latest")):
        if wait > 2: time.sleep(15)
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                              json={"contents": [{"parts": parts}], "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}, timeout=60)
            if r.ok: return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception: pass
    return hear(mp3, text)

EAR = []
def hear(mp3, text):
    """Spare listener: Whisper on this machine, free. It spells Hindi its own way, so "wrong_words" is only a list to look at."""
    try:
        import re, difflib, numpy
        from faster_whisper import WhisperModel
        if not EAR: EAR.append(WhisperModel("medium", device="cpu", compute_type="int8"))
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], check=True, capture_output=True).stdout   # its own reader breaks with newer PyAV
        got = " ".join(s.text.strip() for s in EAR[0].transcribe(numpy.frombuffer(pcm, numpy.float32), language="hi", beam_size=5)[0])
        flat = lambda w: re.sub("[^\u0905-\u0939]", "", w)   # consonants and full vowels only
        said = [flat(w) for w in got.split()]; joined = "".join(said)
        return {"heard": got, "by": "whisper", "wrong_words": [w for w in text.split() if flat(w) and flat(w) not in joined and not difflib.get_close_matches(flat(w), said, 1, 0.6)], "note": "heard by Whisper"}
    except Exception as e: return {"error": f"no listener answered ({str(e)[:80]})"}

prod = sys.argv[1]
out = os.path.join(prod, "voice")
os.makedirs(out, exist_ok=True)
script = json.load(open(os.path.join(prod, "script.json"), encoding="utf-8"))
old = os.path.join(out, "timing.json")
if os.environ.get("KK_TTS", "").strip() == "eleven":
    from studio.voice import eleven
    script["voice"] = VIRAJ[script["narrator"]]
    need = sum(len(s["text"]) for s in script["segments"])
    plans = eleven.credits(tts.EL_TASK)
    for c in plans: print(f"  {c['key']}: {c['tier']}, {c['status']}, {c['left']} credits left; this film needs about {need}")
    if not plans or any(c["tier"] in (None, "free") or c["status"] != "active" for c in plans): sys.exit("STOP: no active paid ElevenLabs plan on this key")
    if plans[0]["left"] < need * 1.1: sys.exit("STOP: not enough ElevenLabs credits left for this film")
elif os.path.exists(old) and json.load(open(old, encoding="utf-8")).get("engine") == "eleven":
    sys.exit(print(f"{prod}: keeps its recorded voice; if the script changed, run the workflow by hand with voice = viraj"))
with tempfile.TemporaryDirectory() as work:
    said = {**script, "segments": [{**s, "text": s["text"].replace("ऋ", "रि")} for s in script["segments"]]}   # Viraj reads ऋषि as "arshi"
    tts.synth(said, work, os.environ.get("KK_MODELS", "models"))
    timing = json.load(open(os.path.join(work, "timing.json"), encoding="utf-8"))
    for seg, own in zip([x for x in timing["segments"] if x["text"]], script["segments"]):
        seg["text"], seg["words"] = own["text"], [[w, *x[1:]] for w, x in zip(own["text"].split(), seg["words"], strict=True)]
    if timing.get("engine") == "eleven": tidy(os.path.join(work, "voice.wav"), timing)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "voice.wav"), "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(out, "voice.mp3")], check=True)
    if timing.get("engine") == "eleven": timing.update(narrator="viraj", mood=script["narrator"])
    json.dump(timing, open(old, "w", encoding="utf-8"), ensure_ascii=False)
if timing.get("engine") == "eleven":
    heard = listen(os.path.join(out, "voice.mp3"), " ".join(s["text"] for s in script["segments"]))
    json.dump(heard, open(os.path.join(out, "check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listener:", heard.get("wrong_words"), heard.get("note") or heard.get("error"))
