"""Report every ElevenLabs key in the env: plan, status, credits used/limit, reset date, and which channel voices it can use.

    python tools/eleven_keys_report.py [out_dir]

Prints and writes <out_dir>/eleven_keys_report.{json,md}. Never prints a key, only its env-var NAME.
The voice test is a 3-character TTS per voice (a few credits); keys with < 50 credits left skip it.
Ends with a pool test: one tiny line per channel through studio.voice.eleven (the shared module), showing which key served it.
"""
import datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import requests  # noqa: E402
from studio import keys  # noqa: E402

API = "https://api.elevenlabs.io/v1"
VOICES = {  # channel voice -> (voice_id, model)
    "Katha Kosh · Viraj Devotional": ("uuyFQegRan8rpIQCGu9K", "eleven_multilingual_v2"),
    "Kabhi Socha · Viraj Energetic": ("FmBhnvP58BK0vz65OOj7", "eleven_turbo_v2_5"),
    "Kabhi Socha · Viraj Suspense": ("K24eC7JpUgk8zMtQYrpV", "eleven_turbo_v2_5"),
    "Kabhi Socha · Viraj Viral Ad": ("pHG3exaXQt8bmTWbaVOs", "eleven_turbo_v2_5"),
    "Viraj Expressive (fallback)": ("3AMU7jXQuQa3oRvRqUmb", "eleven_turbo_v2_5"),
    "Big Head Tales · Adam (premade)": ("pNInz6obpgDQGcFmaJgB", "eleven_turbo_v2_5"),
}
TEXT = "हाँ।"


def sub(key):
    r = requests.get(f"{API}/user/subscription", headers={"xi-api-key": key}, timeout=30)
    if not r.ok: return {"error": f"HTTP {r.status_code} {r.text[:160]}"}
    j = r.json()
    reset = j.get("next_character_count_reset_unix")
    return {"tier": j.get("tier"), "status": j.get("status"), "used": j.get("character_count"), "limit": j.get("character_limit"),
            "left": (j.get("character_limit") or 0) - (j.get("character_count") or 0),
            "resets": datetime.datetime.fromtimestamp(reset, datetime.timezone.utc).strftime("%Y-%m-%d") if reset else None,
            "can_extend": j.get("can_extend_character_limit")}


def try_voice(key, vid, model):
    r = requests.post(f"{API}/text-to-speech/{vid}?output_format=mp3_22050_32", headers={"xi-api-key": key},
                      json={"text": TEXT, "model_id": model}, timeout=60)
    if r.ok and len(r.content) > 500: return "ok"
    try:
        d = r.json().get("detail", {}); d = d if isinstance(d, dict) else {"message": str(d)}
        return f"refused ({r.status_code} {d.get('status', '')}: {str(d.get('message', ''))[:90]})"
    except Exception:
        return f"refused ({r.status_code})"


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    names = sorted(n for n in os.environ if n.startswith("ELEVENLABS_API_KEY") and os.environ[n].strip())
    report = {"at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "keys": {}, "pool": {}}
    for n in names:
        k = os.environ[n].strip(); s = sub(k); s["voices"] = {}
        if "error" not in s and (s.get("left") or 0) >= 50:
            for label, (vid, model) in VOICES.items(): s["voices"][label] = try_voice(k, vid, model)
        report["keys"][n] = s
    # shared-module pool test (what the channels will actually do)
    from studio.voice import eleven
    for label, (vid, model) in VOICES.items():
        try:
            mp3, words, meta = eleven.synth(TEXT, [vid], task="REPORT", model=model)
            report["pool"][label] = f"ok via {meta['key']}"
        except Exception as e:
            report["pool"][label] = f"failed: {str(e)[:160]}"
    report["pool_order"] = [n for n, _ in keys.pool("ELEVENLABS", "REPORT")]
    json.dump(report, open(os.path.join(out, "eleven_keys_report.json"), "w"), ensure_ascii=False, indent=1)
    lines = [f"# ElevenLabs keys · {report['at']}", ""]
    for n, s in report["keys"].items():
        if "error" in s: lines.append(f"- **{n}**: {s['error']}"); continue
        lines.append(f"- **{n}**: {s['tier']} ({s['status']}), {s['used']}/{s['limit']} used, {s['left']} left, resets {s['resets']}")
        for label, res in s["voices"].items(): lines.append(f"    - {label}: {res}")
    lines += ["", "## Pool test (shared module)", f"order: {', '.join(report['pool_order'])}"]
    lines += [f"- {label}: {res}" for label, res in report["pool"].items()]
    open(os.path.join(out, "eleven_keys_report.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
