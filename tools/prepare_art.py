"""Nightly: draw scene art ahead for the next few days' episodes (keeps posting fast and never blocked)."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
from kk import scenes, illus

days = float(os.environ.get("KK_ART_DAYS", "4")); budget = int(os.environ.get("KK_ART_BUDGET", "45"))
if not scenes.available():
    sys.exit("No CF_ACCOUNT_ID/CF_API_TOKEN set: skipping (videos use the classic look).")
st = run.load_state(); now = run.now_ist(); drawn = 0
for ep in sorted(run.episodes().values(), key=run.slot_dt):
    if ep.get("prebuilt") or run.slot_dt(ep) > now + datetime.timedelta(days=days): continue
    if set(run.wanted_platforms()) <= set(st.get(ep["id"], {}).get("platforms", [])): continue
    if run.now_ist() - run.slot_dt(ep) > datetime.timedelta(days=3) or illus.scene_paths(ep): continue
    try:
        n = scenes.prepare(ep, budget - drawn); drawn += n
        print(ep["id"], "drew", n, "ready" if illus.scene_paths(ep) else "partial")
    except Exception as e:
        print(ep["id"], "failed:", e)
        if "4006" in str(e) or "daily" in str(e).lower(): break
    if drawn >= budget: break
print("images drawn:", drawn)
