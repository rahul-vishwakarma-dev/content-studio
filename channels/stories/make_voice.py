"""Make voice.mp3 + words.json for an episode (skips if they already exist — never pays twice).
python channels/stories/make_voice.py storm_oil [--force]
"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from studio.voice import eleven

ep_id = sys.argv[1]; d = os.path.join(ROOT, "channels", "stories", "episodes", ep_id)
ep = json.load(open(os.path.join(d, "episode.json")))
mp3_p, words_p = os.path.join(d, "voice.mp3"), os.path.join(d, "words.json")
if os.path.exists(mp3_p) and os.path.exists(words_p) and "--force" not in sys.argv:
    print("voice exists, skipping"); sys.exit(0)
text = " ".join(ep["script"]); v = ep["voice"]
mp3, words, meta = eleven.synth(text, v["voice_ids"], task="STORIES", model=v["model"], settings=v.get("settings"))
assert len(words) == len(text.split()), (len(words), len(text.split()))
open(mp3_p, "wb").write(mp3); json.dump(words, open(words_p, "w"), indent=1)
json.dump(meta, open(os.path.join(d, "voice_meta.json"), "w"), indent=1)
print(f"voice ok: {meta['voice_id']} via {meta['key']}, {meta['chars']} chars, {words[-1][2]:.1f}s")
