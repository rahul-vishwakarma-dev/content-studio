"""ElevenLabs TTS with word-level timings, voice fallback and key-pool fallback."""
import base64, requests
from studio import keys

API = "https://api.elevenlabs.io/v1"


def _words(al):
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    out, cur, a, last = [], "", 0.0, 0.0
    for c, s, e in zip(chars, st, en):
        if c.isspace():
            if cur: out.append([cur, a, last]); cur = ""
            continue
        if not cur: a = s
        cur += c; last = e
    if cur: out.append([cur, a, last])
    return out


def _tts(key, voice_id, text, model, settings):
    r = requests.post(f"{API}/text-to-speech/{voice_id}/with-timestamps?output_format=mp3_44100_128",
                      headers={"xi-api-key": key}, json={"text": text, "model_id": model, "voice_settings": settings}, timeout=180)
    if r.status_code in (401, 402, 429) or "quota_exceeded" in r.text:
        raise keys.KeyExhausted(f"HTTP {r.status_code} {r.text[:160]}")
    if r.status_code in (400, 404) and "voice" in r.text.lower():
        raise LookupError(r.text[:200])
    if not r.ok: raise RuntimeError(f"elevenlabs {r.status_code}: {r.text[:300]}")
    j = r.json()
    return base64.b64decode(j["audio_base64"]), _words(j["alignment"])


def synth(text, voice_ids, task, model="eleven_turbo_v2_5", settings=None):
    """Returns (mp3_bytes, words[[w, start, end]], meta). Tries voices in order, each through the task's key pool."""
    settings = settings or {"stability": 0.5, "similarity_boost": 0.8}
    last = None
    for vid in voice_ids:
        try:
            (mp3, words), key_name = keys.call("ELEVENLABS", task, lambda k: _tts(k, vid, text, model, settings))
            return mp3, words, {"voice_id": vid, "model": model, "key": key_name, "chars": len(text)}
        except LookupError as e:
            print(f"[eleven] voice {vid} unavailable: {e} -> next voice"); last = e
    raise RuntimeError(f"no usable voice: {last}")
