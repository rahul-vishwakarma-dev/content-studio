"""Make the fixed set of story tunes listed in assets/story_music/tracks.json (ElevenLabs Music, once per tune).
python studio/storybook2d/music.py     ->  assets/story_music/<tune>.mp3 and check.json (what a listening model heard in each tune)

Runs in the workflow "Storybook · music". Uses ELEVENLABS_API_KEY_2 only, needs an active paid plan (commercial use), and leaves
MUSIC_RESERVE credits for the voices. A tune that exists is kept; to replace one, delete its mp3 and run again."""
import base64, json, os, sys

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIR = os.path.join(ROOT, "assets", "story_music")
API = "https://api.elevenlabs.io/v1"
HEAD = {"xi-api-key": os.environ["ELEVENLABS_API_KEY_2"]}
RESERVE = int(os.environ.get("MUSIC_RESERVE", "12000"))
NEVER = " Instrumental only. No guitar, sitar, tanpura or any plucked string, no vocals, nothing shrill or loud."


def left():
    r = requests.get(f"{API}/user/subscription", headers=HEAD, timeout=30); r.raise_for_status(); j = r.json()
    if j["tier"] == "free" or j["status"] != "active": sys.exit(f"STOP: plan is {j['tier']} ({j['status']}), music needs an active paid plan")
    return j["character_limit"] - j["character_count"]


def listen(path):
    ask = ("Listen to this background music. Reply as JSON: {\"instruments\": [..], \"mood\": \"..\", \"plucked_strings\": true/false, "
           "\"vocals\": true/false, \"shrill_or_harsh\": true/false, \"distracting_under_speech\": 1-5, \"note\": \"one short sentence\"}")
    parts = [{"text": ask}, {"inline_data": {"mime_type": "audio/mp3", "data": base64.b64encode(open(path, "rb").read()).decode()}}]
    for m in ("gemini-3-flash-preview", "gemini-flash-latest", "gemini-2.5-flash"):
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                              json={"contents": [{"parts": parts}], "generationConfig": {"response_mime_type": "application/json", "temperature": 0}}, timeout=90)
            if r.ok: return json.loads(r.json()["candidates"][0]["content"]["parts"][0]["text"])
        except Exception: pass
    return {"error": "no listener answered"}


book = json.load(open(os.path.join(DIR, "tracks.json"), encoding="utf-8"))
seen = os.path.join(DIR, "check.json")
heard = json.load(open(seen, encoding="utf-8")) if os.path.exists(seen) else {}
have, cost = left(), 0
print(f"{have} credits left")
for name, t in book["tracks"].items():
    path = os.path.join(DIR, name + ".mp3")
    if not os.path.exists(path):
        if have - cost < RESERVE: sys.exit(f"STOP before {name}: {have} credits left, {RESERVE} are kept for voices")
        r = requests.post(f"{API}/music?output_format=mp3_48000_192", headers=HEAD, timeout=300,
                          json={"prompt": t["prompt"] + NEVER, "music_length_ms": book["seconds"] * 1000, "model_id": "music_v2_5", "force_instrumental": True})
        if not r.ok: sys.exit(f"STOP: {name}: HTTP {r.status_code} {r.text[:300]}")
        open(path, "wb").write(r.content); heard.pop(name, None)
        now = left(); cost = max(cost, have - now); print(f"{name}: made, {have - now} credits, {now} left"); have = now
    if "instruments" not in heard.get(name, {}): heard[name] = listen(path)
    print(name, json.dumps(heard[name], ensure_ascii=False))
    json.dump(heard, open(seen, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
