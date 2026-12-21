"""Kabhi Socha 4.5D sample: draw each shot (Cloudflare FLUX, Pollinations fallback) and estimate its depth map
(Depth Anything V2 Small). Writes samples/ks45d/img/<id>.jpg and samples/ks45d/depth/<id>.png. Posts nothing."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk import scenes

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "samples", "ks45d")
spec = json.load(open(os.path.join(D, "shots.json")))
os.makedirs(os.path.join(D, "img"), exist_ok=True); os.makedirs(os.path.join(D, "depth"), exist_ok=True)

for i, s in enumerate(spec["shots"]):
    p = os.path.join(D, "img", s["id"] + ".jpg")
    if os.path.exists(p) and not s.get("redo"):
        continue
    im = scenes.draw(s["prompt"] + ". " + spec["style"], 4500 + i * 37)
    im.save(p, quality=93); print("drew", s["id"])

from transformers import pipeline
from PIL import Image
import numpy as np
est = pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf")
for s in spec["shots"]:
    im = Image.open(os.path.join(D, "img", s["id"] + ".jpg")).convert("RGB")
    r = est(im); pd = r.get("predicted_depth")
    d = (pd.squeeze().float().numpy() if pd is not None else np.array(r["depth"])).astype(np.float32)
    d = (d - d.min()) / max(1e-6, d.max() - d.min())            # 1 = near
    Image.fromarray((d * 65535).astype(np.uint16)).resize(im.size, Image.BICUBIC).save(os.path.join(D, "depth", s["id"] + ".png"))
    print("depth", s["id"])
