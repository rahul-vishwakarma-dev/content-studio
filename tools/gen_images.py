"""Generate photoreal scene images from a JSON list of {name, prompt} (used for Kabhi Socha tests)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk import scenes
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
STY = ", ultra realistic cinematic photograph, 9:16 vertical, shallow depth of field, rich color grade, high detail, no text, no watermark, no logo"
for i, s in enumerate(json.load(open(sys.argv[1]))):
    try:
        im = scenes.draw(s["prompt"] + STY, 1000 + i)
        im.convert("RGB").save(os.path.join(out, s["name"] + ".jpg"), quality=94); print("ok", s["name"])
    except Exception as e:
        print("FAIL", s["name"], str(e)[:200])
