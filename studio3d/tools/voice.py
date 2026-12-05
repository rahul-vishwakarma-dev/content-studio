"""Narration for a 3D shot: ElevenLabs with word timestamps (same voice as Katha Kosh).
Cost: ~1 credit per character on eleven_multilingual_v2 (this line ~120 chars). Skips if the file already exists.
python studio3d/tools/voice.py amarnath  -> studio3d/voice/amarnath.mp3 + amarnath_words.json"""
import base64, json, os, sys, requests
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINES = {"amarnath": "हिमालय की इस गुफा में, हर साल बर्फ़ से अपने आप शिवलिंग बनता है। मान्यता है, यहीं महादेव ने माता पार्वती को अमर कथा सुनाई थी।"}
VOICE = os.environ.get("EL_VOICE", "uuyFQegRan8rpIQCGu9K")   # Viraj - Calm Devotional Narrator


def main(name):
    out = os.path.join(ROOT, "voice"); os.makedirs(out, exist_ok=True)
    mp3, js = os.path.join(out, name + ".mp3"), os.path.join(out, name + "_words.json")
    if os.path.exists(mp3): print("exists", mp3); return
    text = LINES[name]
    print(f"chars={len(text)} (~{len(text)} credits)")
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps",
                      headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"]},
                      json={"text": text, "model_id": "eleven_multilingual_v2",
                            "voice_settings": {"stability": 0.45, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True, "speed": 1.0}}, timeout=120)
    r.raise_for_status(); d = r.json()
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    a = d["alignment"]; words, cur, t0 = [], "", None
    for ch, s, e in zip(a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]):
        if ch.strip() and ch not in "।,": cur += ch; t0 = s if t0 is None else t0; t1 = e
        elif cur: words.append({"w": cur, "t": t0, "e": t1}); cur, t0 = "", None
    if cur: words.append({"w": cur, "t": t0, "e": t1})
    json.dump(words, open(js, "w"), ensure_ascii=False, indent=1); print("words", len(words), "dur", words[-1]["e"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "amarnath")
