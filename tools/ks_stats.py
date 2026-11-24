"""Kabhi Socha engagement via Buffer (the service that publishes it). bundle.social analytics need a paid plan (403).
Per post: views, likes, comments, average time watched... -> state/ks_insights.json"""
import json, os, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from kk import buffer

st = json.load(open(os.path.join(ROOT, "kabhi-socha", "state.json")))
rows = []
for k, v in sorted(st.items()):
    u = str(v.get("url", ""))
    if not u.startswith("buffer-scheduled:"):
        rows.append({"id": k, "url": u, "note": "not via Buffer (no metrics here)"}); continue
    try:
        p = buffer.gql("query($id: PostId!) { post(input: {id: $id}) { status sentAt externalLink metricsUpdatedAt metrics { type value unit } } }",
                       {"id": u.split(":", 1)[1]})["post"]
        m = {x["type"]: x["value"] for x in p.get("metrics") or []}
        rows.append({"id": k, "status": p["status"], "link": p.get("externalLink"), "updated": p.get("metricsUpdatedAt"), **m})
    except Exception as ex:
        rows.append({"id": k, "error": str(ex)[:200]})
for r in rows:
    print(json.dumps(r, ensure_ascii=False))
json.dump({"at": datetime.datetime.utcnow().isoformat() + "Z", "posts": rows}, open(os.path.join(ROOT, "state", "ks_insights.json"), "w"), ensure_ascii=False, indent=1)
