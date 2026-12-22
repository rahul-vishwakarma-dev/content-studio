"""Voice a storybook2d film from its script.json with the engines named in KK_TTS.
python studio/storybook2d/voice.py productions/<film>  ->  productions/<film>/voice/{voice.mp3,timing.json}

KK_TTS=eleven is the channel's own voice (Viraj). It runs only on a paid ElevenLabs plan with enough credits left, and never
falls back to another voice: it stops instead, and the voice already saved stays. The free engines never replace a Viraj take."""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from kk import tts  # noqa: E402

prod = sys.argv[1]
out = os.path.join(prod, "voice")
os.makedirs(out, exist_ok=True)
script = json.load(open(os.path.join(prod, "script.json"), encoding="utf-8"))
old = os.path.join(out, "timing.json")
if os.environ.get("KK_TTS", "").strip() == "eleven":
    from studio.voice import eleven
    need = sum(len(s["text"]) for s in script["segments"])
    plans = eleven.credits(tts.EL_TASK)
    for c in plans: print(f"  {c['key']}: {c['tier']}, {c['status']}, {c['left']} credits left; this film needs about {need}")
    if not plans or any(c["tier"] in (None, "free") or c["status"] != "active" for c in plans): sys.exit("STOP: no active paid ElevenLabs plan on this key")
    if plans[0]["left"] < need * 1.5: sys.exit("STOP: not enough ElevenLabs credits left for this film")
elif os.path.exists(old) and json.load(open(old, encoding="utf-8")).get("engine") == "eleven":
    sys.exit(print(f"{prod}: keeps its Viraj voice; if the script changed, run the workflow by hand with voice = viraj"))
with tempfile.TemporaryDirectory() as work:
    tts.synth(script, work, os.environ.get("KK_MODELS", "models"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "voice.wav"), "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(out, "voice.mp3")], check=True)
    shutil.copy(os.path.join(work, "timing.json"), out)
