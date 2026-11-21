"""Listen to a generated voice line (Gemini audio) and check it says the script correctly, clearly and naturally.
Never blocks a post: if the checker is unavailable the line is accepted."""
import base64, json, os, re
import requests

ASK = """You are a strict Hindi audio proof-listener for a devotional/explainer channel.
The narrator was supposed to say exactly this Hindi text:
"{text}"
Listen to the audio. Reject only for real problems a listener would notice:
- a word missing, added, repeated or clearly mispronounced (wrong word, English-accented Hindi, garbled syllables)
- glitch: robotic noise, stutter, cut-off ending, long silence, sudden volume or pitch jump
- wrong mood: sounds bored/flat/sleepy, or shouting
Reply JSON only: {{"ok": true}} or {{"ok": false, "issue": "<short reason in English>"}}"""


def check(mp3_path, text):
    key = os.environ.get("GEMINI_API_KEY")
    if not key or not os.path.exists(mp3_path):
        return True, ""
    from kk.gem import models
    data = base64.b64encode(open(mp3_path, "rb").read()).decode()
    body = {"contents": [{"parts": [{"text": ASK.format(text=text)}, {"inline_data": {"mime_type": "audio/mpeg", "data": data}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    for m in models():
        try:
            r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}", json=body, timeout=90)
            if not r.ok:
                continue
            txt = "".join(p.get("text", "") for p in r.json()["candidates"][0]["content"]["parts"])
            d = json.loads(re.search(r"\{.*\}", txt, re.S).group(0))
            return bool(d.get("ok", True)), d.get("issue", "")
        except Exception as ex:
            print("   voice qa error:", str(ex)[:120])
    return True, ""
