"""Voice a storybook2d film from its script.json with the engines named in KK_TTS.
python studio/storybook2d/voice.py productions/<film>  ->  productions/<film>/voice/{voice.mp3,timing.json}

KK_TTS=eleven is the channel's own voice, Viraj (Rahul, 22 Dec 2026), on a paid ElevenLabs plan. script.json "narrator" names the
version that fits the story's mood; one version tells the whole film. It never falls back to another voice: it stops instead, and
the voice already saved stays. The free engines never replace such a take. After a take Gemini listens to it, and voice/check.json holds what it heard and any word said wrongly."""
import base64, json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from kk import tts  # noqa: E402

VIRAJ = {"devotional": "uuyFQegRan8rpIQCGu9K",   # calm: serious, sacred stories
         "suspense": "K24eC7JpUgk8zMtQYrpV",     # mystery, curses, the unknown
         "expressive": "3AMU7jXQuQa3oRvRqUmb",   # wonder, family, tenderness
         "energetic": "FmBhnvP58BK0vz65OOj7"}    # brave deeds, battles


def listen(mp3, text):
    import requests
    ask = ("Listen to this Hindi narration. The script is: " + text + "\nReply as JSON: {\"heard\": the words you hear, in Devanagari, "
           "\"wrong_words\": [script words that are missing or clearly said wrongly], \"note\": one short English sentence}")
    parts = [{"text": ask}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(mp3, "rb").read()).decode()}}]
    for m in ("gemini-3-flash-preview", "gemini-flash-latest", "gemini-2.5-flash"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                              json={"contents": [{"parts": parts}], "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}, timeout=60)
            if r.ok: return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception: pass
    return {"error": "no listener answered"}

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
    tts.synth(script, work, os.environ.get("KK_MODELS", "models"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "voice.wav"), "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(out, "voice.mp3")], check=True)
    timing = json.load(open(os.path.join(work, "timing.json"), encoding="utf-8"))
    if timing.get("engine") == "eleven": timing.update(narrator="viraj", mood=script["narrator"])
    json.dump(timing, open(old, "w", encoding="utf-8"), ensure_ascii=False)
if timing.get("engine") == "eleven":
    heard = listen(os.path.join(out, "voice.mp3"), " ".join(s["text"] for s in script["segments"]))
    json.dump(heard, open(os.path.join(out, "check.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("listener:", heard.get("wrong_words"), heard.get("note") or heard.get("error"))
