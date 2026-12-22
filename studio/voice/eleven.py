"""The one place every channel gets ElevenLabs voice from (Katha Kosh, Kabhi Socha, Big Head Tales, Stories, Instagram reels).

Keys come from the shared pool in studio/keys.py: every ELEVENLABS_API_KEY* secret, tried in name order
(ELEVENLABS_API_KEY, _2, _3, ...). When a key is out of credits, unpaid, revoked or can't use the voice
(free plans can't use library voices through the API), the next key is tried. Only when every key fails does
the caller fall back to a free voice (Microsoft / Gemini / Kokoro).

    request(task, voice_id, body)  -> (json with audio_base64 + alignment, key_name)   # low level, used by kk/tts.py
    synth(text, voice_ids, task)   -> (mp3_bytes, words[[w, start, end]], meta)        # whole take with word timings
    credits(task)                  -> [{"key", "tier", "status", "left", "limit"}]       # free call, spends nothing
"""
import base64, os, re, time, requests
from studio import keys

API = "https://api.elevenlabs.io/v1"
SPENT = {}         # task -> credits used in this process (Turbo/Flash models cost half a credit a character)
_REFUSED = set()   # (key_name, voice_id) a key can't use, for this process


def available(task=None):
    return bool(keys.pool("ELEVENLABS", task))


def _classify(r, voice_id):
    t = r.text.lower()
    if r.status_code in (401, 402, 403) and ("library" in t or "free_users" in t or "voice_not_allowed" in t
                                             or "professional voice" in t or "not have access to the voice" in t):
        raise keys.KeyExhausted(f"can't use voice {voice_id}: HTTP {r.status_code} {r.text[:140]}", key_wide=False)
    if "quota_exceeded" in t or r.status_code == 429:   # not enough credits for THIS text / busy: a shorter line may still fit
        raise keys.KeyExhausted(f"HTTP {r.status_code} {r.text[:140]}", key_wide=False)
    if r.status_code in (401, 402, 403):                # unpaid, invalid, disabled: the whole key is out
        raise keys.KeyExhausted(f"HTTP {r.status_code} {r.text[:140]}")
    if r.status_code in (400, 404) and "voice" in t:
        raise LookupError(f"voice {voice_id}: {r.text[:200]}")
    raise RuntimeError(f"elevenlabs {r.status_code}: {r.text[:300]}")


def _post(key_name, key, voice_id, body, fmt):
    if (key_name, voice_id) in _REFUSED:
        raise keys.KeyExhausted(f"can't use voice {voice_id} (earlier)", key_wide=False)
    for attempt in range(3):
        try:
            r = requests.post(f"{API}/text-to-speech/{voice_id}/with-timestamps?output_format={fmt}",
                              headers={"xi-api-key": key}, json=body, timeout=180)
        except requests.RequestException as e:
            if attempt == 2: raise RuntimeError(f"elevenlabs unreachable: {e}")
            time.sleep(3 * (attempt + 1)); continue
        if r.ok: return r.json()
        if r.status_code >= 500 and attempt < 2:
            time.sleep(3 * (attempt + 1)); continue
        try:
            _classify(r, voice_id)
        except keys.KeyExhausted as e:
            if "can't use voice" in str(e): _REFUSED.add((key_name, voice_id))
            raise


_HISTORY = {}      # key -> takes made in the last ELEVEN_REUSE_HOURS hours, read once per process


def _made_before(key, voice_id, text):
    """A take of the same text in the same voice that a stopped run already paid for (ElevenLabs keeps it, with its timings). Free."""
    if key not in _HISTORY:
        found, after, since = [], None, time.time() - 3600 * float(os.environ["ELEVEN_REUSE_HOURS"])
        for _ in range(5):
            r = requests.get(f"{API}/history", headers={"xi-api-key": key}, params={"page_size": 200, "voice_id": voice_id, **({"start_after_history_item_id": after} if after else {})}, timeout=60)
            if not r.ok: print(f"[eleven] no history: HTTP {r.status_code} {r.text[:120]}"); break
            j = r.json(); found += [h for h in j["history"] if h["date_unix"] > since]; after = j.get("last_history_item_id")
            if not j.get("has_more") or not j["history"] or j["history"][-1]["date_unix"] <= since: break
        _HISTORY[key] = found; print(f"[eleven] {len(found)} earlier takes can be used again")
    for h in _HISTORY[key]:
        if h.get("voice_id") != voice_id or (h.get("text") or "").strip() != text.strip(): continue
        one = requests.get(f"{API}/history/{h['history_item_id']}", headers={"xi-api-key": key}, timeout=60).json().get("alignments") or {}
        audio = requests.get(f"{API}/history/{h['history_item_id']}/audio", headers={"xi-api-key": key}, timeout=120)
        if one.get("alignment") and audio.ok: return {"audio_base64": base64.b64encode(audio.content).decode(), **one}


def request(task, voice_id, body, fmt="mp3_44100_128"):
    """One TTS call through the task's key pool. Returns (response json, key_name)."""
    names = {k: n for n, k in keys.pool("ELEVENLABS", task)}
    if os.environ.get("ELEVEN_REUSE_HOURS"):
        for k, n in names.items():
            old = _made_before(k, voice_id, body.get("text", ""))
            if old: print(f"[eleven] used an earlier take again: {body['text'][:40]}"); return old, n
    out = keys.call("ELEVENLABS", task, lambda k: _post(names.get(k, "?"), k, voice_id, body, fmt))
    SPENT[task] = SPENT.get(task, 0) + len(body.get("text", "")) * (0.5 if re.search("turbo|flash", body.get("model_id", "")) else 1)
    return out


def words(al):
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


_words = words


def synth(text, voice_ids, task, model="eleven_turbo_v2_5", settings=None):
    """Returns (mp3_bytes, words[[w, start, end]], meta). Tries voices in order, each through the task's key pool."""
    settings = settings or {"stability": 0.5, "similarity_boost": 0.8}
    last = None
    for vid in voice_ids:
        try:
            j, key_name = request(task, vid, {"text": text, "model_id": model, "voice_settings": settings})
            al = j.get("alignment") or j.get("normalized_alignment")
            return base64.b64decode(j["audio_base64"]), words(al), {"voice_id": vid, "model": model, "key": key_name, "chars": len(text)}
        except LookupError as e:
            print(f"[eleven] voice {vid} unavailable: {e} -> next voice"); last = e
        except RuntimeError as e:
            if not str(e).startswith("all ELEVENLABS keys failed") or vid == voice_ids[-1]: raise
            print(f"[eleven] no key can use voice {vid} -> next voice"); last = e
    raise RuntimeError(f"no usable voice: {last}")


def credits(task=None):
    """Credits on every key of the pool (free call). Keys whose account can't be read report status 'error'."""
    out = []
    for n, k in keys.pool("ELEVENLABS", task):
        try:
            r = requests.get(f"{API}/user/subscription", headers={"xi-api-key": k}, timeout=30); j = r.json()
            if not r.ok: raise RuntimeError(f"HTTP {r.status_code}")
            out.append({"key": n, "tier": j.get("tier"), "status": j.get("status"), "limit": j["character_limit"],
                        "left": j["character_limit"] - j["character_count"], "resets": j.get("next_character_count_reset_unix")})
        except Exception as e:
            out.append({"key": n, "tier": None, "status": "error", "limit": 0, "left": 0, "error": str(e)[:120]})
    return out
