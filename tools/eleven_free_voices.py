"""Voice one storybook film with ElevenLabs voices the free plan allows, and have Gemini compare them. Private test: posts nothing.
Writes productions/_voice_test/<voice>_<model>/voice/{voice.mp3,timing.json} and compare.json. No key is printed or saved."""
import base64, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import requests
sys.path.insert(0, os.getcwd()); os.environ.update(KK_TTS="eleven", KK_VOICE_QA="0")
from kk import tts
from studio.voice import eleven

OUT, FILM = "productions/_voice_test", "productions/t4_n09_agastya"
script = json.load(open(f"{FILM}/script.json", encoding="utf-8")); text = " ".join(s["text"] for s in script["segments"])
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
ids = {v["name"].split(" ")[0].lower(): v["voice_id"] for v in requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json()["voices"] if v["category"] == "premade"}
req = eleven.request


def v3_request(task, voice, body, *a):
    if body["model_id"] == "eleven_v3": body = {"text": body["text"], "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}
    return req(task, voice, body, *a)


eleven.request = v3_request
tts.VOICE_CACHE = tempfile.mkdtemp()
for model in ("eleven_multilingual_v2", "eleven_v3"):
    tts.EL_MODEL = model
    for name in ("george", "brian"):
        d = f"{OUT}/{name}_{model[7:]}/voice"
        if os.path.exists(f"{d}/timing.json"): continue
        try:
            with tempfile.TemporaryDirectory() as w:
                tts.synth({**script, "voice": ids[name]}, w, "models"); os.makedirs(d, exist_ok=True)
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{w}/voice.wav", "-c:a", "libmp3lame", "-b:a", "192k", f"{d}/voice.mp3"], check=True)
                shutil.copy(f"{w}/timing.json", d); print("made", name, model)
        except Exception as e: print("FAILED", name, model, str(e)[:200])
print({k: v for k, v in eleven.credits("KK")[0].items() if k in ("tier", "left")})


def ask(clips, line):
    parts = [{"text": "You are a native Hindi speaker choosing a narrator for calm devotional Hindi mythology stories. Each clip is the same line: " + line +
              "\nListen to every clip. Reply as a JSON list, best first: {\"clip\": label, \"native_accent\": 0-10 (10 = native Hindi speaker, 0 = strong foreign accent), \"calm_devotional\": 0-10, \"wrong_words\": [words said wrongly, in Devanagari], \"note\": one short English sentence}"}]
    for n, p in clips: parts += [{"text": f"Clip {n}:"}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(p, "rb").read()).decode()}}]
    err = ""
    for m in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite", "gemini-3-flash-preview"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                              json={"contents": [{"parts": parts}], "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}, timeout=80)
            if r.ok: return {"model": m, "result": json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])}
            err += f" {m}: {r.status_code} {r.text[:120]}"
        except Exception as e: err += f" {m}: {str(e)[:100]}"
    return {"error": err}


full = [(f"{n}_{m}", f"{OUT}/{n}_{m}/voice/voice.mp3") for n in ("george", "brian") for m in ("multilingual_v2", "v3") if os.path.exists(f"{OUT}/{n}_{m}/voice/voice.mp3")]
full.append(("edge_free_microsoft", f"{FILM}/voice/voice.mp3"))
men = ("george", "brian", "bill", "daniel", "eric", "chris", "adam", "roger")
S = [[(f"{n}_{m}", f"{OUT}/samples/{n}_eleven_{m}.mp3") for n in men] for m in ("multilingual_v2", "v3")]
LINE = "अगस्त्य ने समुद्र को हथेली में भरा, और पी गए।"
with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda a: ask(*a), [(full, text), (S[0], LINE), (S[1], LINE)]))
json.dump(dict(zip(("full_film", "short_v2", "short_v3"), res)), open(f"{OUT}/compare.json", "w"), ensure_ascii=False, indent=1); print(json.dumps(res, ensure_ascii=False)[:6000])
