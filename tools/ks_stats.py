"""Kabhi Socha engagement via Buffer (the service that publishes it). bundle.social analytics need a paid plan (403).
Per post: views, likes, comments, average time watched... -> state/ks_insights.json"""
import json, os, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from kk import buffer

st = json.load(open(os.path.join(ROOT, "kabhi-socha", "state.json")))
rows = []
for k, v in sorted(st.items()):
    if k.startswith("_") or not isinstance(v, dict) or "url" not in v:
        continue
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
# Shorts already resolved to a YouTube link: find them among the channel's sent Buffer posts
try:
    ch = next(c for c in buffer.channels() if c["service"] == "youtube" and "socha" in f"{c.get('name')} {c.get('displayName')}".lower())
    T = 'query($n:String!){ __type(name:$n){ inputFields{name type{name kind ofType{name kind ofType{name}}}} fields{name} } }'
    print("filters:", buffer.gql(T, {"n": "PostsFiltersInput"})["__type"])
    print("results:", buffer.gql(T, {"n": "PostsResults"})["__type"])
    q = """query($o: OrganizationId!, $c: [ChannelId!]) { posts(first: 50, input: {organizationId: $o, filter: {channelIds: $c, status: [sent]}}) {
      edges { node { id status sentAt externalLink text metricsUpdatedAt metrics { type value } } } } }"""
    by = {}
    for e in buffer.gql(q, {"o": ch["org"], "c": [ch["id"]]})["posts"]["edges"]:
        n = e["node"]; vid = (n.get("externalLink") or "").split("v=")[-1].split("/")[-1]
        by[vid] = {"buffer_id": n["id"], "updated": n.get("metricsUpdatedAt"), **{x["type"]: x["value"] for x in n.get("metrics") or []}}
    for r in rows:
        vid = str(r.get("url", "")).rstrip("/").split("/")[-1]
        if vid in by: r.update(by[vid]); r.pop("note", None)
except Exception as ex:
    print("buffer posts:", str(ex)[:400])
for r in rows:
    print(json.dumps(r, ensure_ascii=False))
json.dump({"at": datetime.datetime.utcnow().isoformat() + "Z", "posts": rows}, open(os.path.join(ROOT, "state", "ks_insights.json"), "w"), ensure_ascii=False, indent=1)
