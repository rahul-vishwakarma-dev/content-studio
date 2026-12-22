"""Test which ElevenLabs voices the main key can use in Hindi, and let Gemini listen to each take and score it.
Writes productions/_voice_test/{report.json, samples/*.mp3}. No key is ever printed or saved."""
import base64, json, os, sys, time
from concurrent.futures import ThreadPoolExecutor
import requests

API, H = "https://api.elevenlabs.io", {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
OUT = "productions/_voice_test"; os.makedirs(f"{OUT}/samples", exist_ok=True)
LINE = "अगस्त्य ने समुद्र को हथेली में भरा, और पी गए।"
SET = {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True}


def plan():
    j = requests.get(f"{API}/v1/user/subscription", headers=H, timeout=30).json()
    return {k: j.get(k) for k in ("tier", "status", "character_count", "character_limit")}


def say(v, model):
    st = {"stability": 0.5} if model == "eleven_v3" else SET
    for a in range(4):
        r = requests.post(f"{API}/v1/text-to-speech/{v['voice_id']}?output_format=mp3_44100_128", headers=H, timeout=120,
                          json={"text": LINE, "model_id": model, "voice_settings": st})
        if r.status_code != 429: break
        time.sleep(4 * (a + 1))
    name = v["name"].split(" ")[0].strip("-–,").lower()
    row = {"voice": v["name"], "id": v["voice_id"], "category": v.get("category"), "labels": v.get("labels"), "model": model,
           "status": r.status_code}
    if r.ok:
        row["file"] = f"samples/{name}_{model}.mp3"; open(f"{OUT}/{row['file']}", "wb").write(r.content)
    else: row["error"] = r.text[:220]
    print(row["voice"], model, r.status_code, row.get("error", "")); return row


def listen(row):
    ask = ("Listen to this Hindi narration. The intended line is: " + LINE + "\nIt is for a calm, devotional Hindi mythology story. "
           "Judge strictly as a native Hindi listener. Reply as JSON: {\"heard\": what you actually hear in Devanagari, "
           "\"native_accent\": 0-10 (10 = native Hindi speaker, 0 = strong foreign accent), \"wrong_words\": [mispronounced words], "
           "\"calm_devotional\": 0-10, \"gender\": \"\", \"note\": one short English sentence}")
    body = {"contents": [{"parts": [{"text": ask}, {"inline_data": {"mime_type": "audio/mp3",
            "data": base64.b64encode(open(f"{OUT}/{row['file']}", "rb").read()).decode()}}]}],
            "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}
    for m in ("gemini-2.5-flash", "gemini-flash-latest", "gemini-2.5-flash-lite"):
        for a in range(2):
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
                              headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json=body, timeout=90)
            if r.ok:
                try: row["listen"] = json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"]); row["listener"] = m; return
                except Exception: pass
            time.sleep(6)
    row["listen_error"] = f"{r.status_code} {r.text[:150]}"


before = plan(); print("plan before", before)
r = requests.get(f"{API}/v1/voices", headers=H, timeout=30); r.raise_for_status()
vs = r.json()["voices"]; print(len(vs), "voices on the account")
jobs = [(v, "eleven_multilingual_v2") for v in vs] + [(v, "eleven_v3") for v in vs if (v.get("labels") or {}).get("gender") == "male"]
with ThreadPoolExecutor(3) as ex: rows = list(ex.map(lambda j: say(*j), jobs))
with ThreadPoolExecutor(3) as ex: list(ex.map(listen, [x for x in rows if x.get("file")]))
rep = {"line": LINE, "plan_before": before, "plan_after": plan(), "rows": rows}
json.dump(rep, open(f"{OUT}/report.json", "w"), ensure_ascii=False, indent=1); print("plan after", rep["plan_after"])
