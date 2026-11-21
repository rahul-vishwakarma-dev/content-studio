"""Cancel Zernio posts that are still scheduled for an episode's slot, and mark the episode as not posted there.
python tools/zernio_cancel.py <episode_id>"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
from kk.zernio import _req

ep = run.episodes()[sys.argv[1]]
key = os.environ["ZERNIO_API_KEY"]
slot = run.slot_dt(ep).astimezone(datetime.timezone.utc)
posts = _req("GET", "/posts?status=scheduled&limit=100", key=key).get("posts", [])
gone = []
for p in posts:
    sf = p.get("scheduledFor")
    if not sf: continue
    t = datetime.datetime.fromisoformat(sf.replace("Z", "+00:00"))
    if abs((t - slot).total_seconds()) < 120:
        _req("DELETE", f"/posts/{p['_id']}", key=key)
        plats = [x.get("platform") for x in p.get("platforms", [])]
        gone += plats; print("cancelled", p["_id"], plats, sf)
st = run.load_state(); rec = st.get(ep["id"], {})
rec["platforms"] = [x for x in rec.get("platforms", []) if x not in gone]
rec["log"] = [l for l in rec.get("log", []) if not (l.get("scheduled") and l.get("platform") in gone)]
run.save_state(st)
print("state now:", rec.get("platforms"))
