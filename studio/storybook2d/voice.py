"""Voice a storybook2d film from its script.json with the engines named in KK_TTS.
python studio/storybook2d/voice.py productions/<film>  ->  productions/<film>/voice/{voice.mp3,timing.json}"""
import json, os, shutil, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from kk import tts  # noqa: E402

prod = sys.argv[1]
out = os.path.join(prod, "voice")
os.makedirs(out, exist_ok=True)
with tempfile.TemporaryDirectory() as work:
    tts.synth(json.load(open(os.path.join(prod, "script.json"), encoding="utf-8")), work, os.environ.get("KK_MODELS", "models"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(work, "voice.wav"), "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(out, "voice.mp3")], check=True)
    shutil.copy(os.path.join(work, "timing.json"), out)
