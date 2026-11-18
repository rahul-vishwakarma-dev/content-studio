"""Nightly: re-check already-drawn art for upcoming episodes; delete scenes with broken faces/anatomy so they get redrawn."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
from kk import scenes
from PIL import Image

days = float(os.environ.get("KK_ART_DAYS", "4")); limit = int(os.environ.get("KK_QA_MAX", "60"))
now = run.now_ist(); checked = removed = 0
for ep in sorted(run.episodes().values(), key=run.slot_dt):
    if ep.get("prebuilt") or not (now < run.slot_dt(ep) <= now + datetime.timedelta(days=days)): continue
    d = scenes.asset_dir(ep)
    if not scenes._style_ok(d): continue
    for f in sorted(os.listdir(d)):
        if not (f.startswith("scene_") and f.endswith(".jpg")) or checked >= limit: continue
        ok, issue = scenes.qa(Image.open(os.path.join(d, f))); checked += 1
        if not ok:
            os.remove(os.path.join(d, f)); removed += 1
            print(ep["id"], f, "removed:", issue)
print(f"qa checked {checked}, removed {removed}")
