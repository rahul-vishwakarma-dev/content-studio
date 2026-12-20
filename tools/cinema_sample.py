"""Render one episode in the proposed cinematic look (kk/cinema.py) for review. Posts nothing.
python tools/cinema_sample.py --episode 99_nandi_shrap  ->  samples/<id>/{video.mp4, cover.jpg, sheet.jpg, plan.json}"""
import argparse, json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import Image
from kk import tts, cinema

ap = argparse.ArgumentParser(); ap.add_argument("--episode", required=True); a = ap.parse_args()
ep = json.load(open(os.path.join(ROOT, "episodes", a.episode + ".json")))
work = os.path.join(ROOT, "build", "cinema_" + ep["id"]); os.makedirs(work, exist_ok=True)
ep_v = dict(ep); ep_v["segments"] = [s for s in ep["segments"] if s.get("text") and s.get("bg") != "cta"]
tts.synth(ep_v, work, os.environ.get("KK_MODELS", os.path.join(ROOT, "models")))
timing = json.load(open(os.path.join(work, "timing.json")))
meta, paths = cinema.art(ep_v, timing, work)
out_dir = os.path.join(ROOT, "samples", ep["id"]); os.makedirs(out_dir, exist_ok=True)
video = os.path.join(out_dir, "video.mp4")
cinema.render(ep_v, work, video, meta=meta, paths=paths)
shutil.copy(os.path.join(work, "cinema_cover.jpg"), os.path.join(out_dir, "cover.jpg"))
shutil.copy(os.path.join(work, "cinema", "plan.json"), os.path.join(out_dir, "plan.json"))
segs = [s for s in timing["segments"] if s.get("words")]
ts = [0.3, 1.2] + [s["start"] + 0.6 for s in segs[1:]] + [segs[-1]["end"] + 0.8]
stills = cinema.render(ep_v, work, None, stills=ts, meta=meta, paths=paths)
ims = [Image.open(p).resize((270, 480)) for p in stills]
sheet = Image.new("RGB", (270 * min(len(ims), 4), 480 * ((len(ims) + 3) // 4)))
for i, im in enumerate(ims): sheet.paste(im, ((i % 4) * 270, (i // 4) * 480))
sheet.save(os.path.join(out_dir, "sheet.jpg"), quality=88)
# every drawn shot, small, so the art can be judged one by one
shots = [p for row in paths for p in row]
ims = [Image.open(p).convert("RGB").resize((216, 384)) for p in shots]
grid = Image.new("RGB", (216 * 6, 384 * ((len(ims) + 5) // 6)))
for i, im in enumerate(ims): grid.paste(im, ((i % 6) * 216, (i // 6) * 384))
grid.save(os.path.join(out_dir, "shots.jpg"), quality=85)
json.dump({"tts": timing.get("engine"), "duration": timing.get("duration"), "shots": len(shots)}, open(os.path.join(out_dir, "info.json"), "w"))
print("sample ready:", out_dir, os.listdir(out_dir))
