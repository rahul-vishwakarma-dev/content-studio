"""Kabhi Socha stats via the services we already publish through (Buffer primary, bundle.social fallback).
Writes state/ks_insights.json. Prints what each service exposes."""
import json, os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk import buffer, bundle

out = {"at": datetime.datetime.utcnow().isoformat() + "Z"}
# 1) bundle.social analytics (paid plans only; free returns 403)
try:
    team = bundle.team_for("YOUTUBE", "socha")
    out["bundle_account"] = bundle._req("GET", f"/analytics/social-account?teamId={team}&platformType=YOUTUBE")
    print("bundle account:", json.dumps(out["bundle_account"])[:600])
except Exception as ex:
    print("bundle:", str(ex)[:300]); out["bundle_error"] = str(ex)[:300]
# 2) Buffer: what does the Post type expose?
try:
    for t in ("Post", "PostMetrics", "Metric", "ChannelMetrics"):
        f = buffer.gql('query($n:String!){ __type(name:$n){ name fields{ name type{ name kind ofType{ name } } } } }', {"n": t})["__type"]
        print("buffer type", t, "->", [x["name"] for x in (f or {}).get("fields") or []])
    q = buffer.gql("{ __schema { queryType { fields { name } } } }")
    print("buffer queries:", [x["name"] for x in q["__schema"]["queryType"]["fields"]])
except Exception as ex:
    print("buffer:", str(ex)[:300]); out["buffer_error"] = str(ex)[:300]
os.makedirs("state", exist_ok=True)
json.dump(out, open("state/ks_insights.json", "w"), indent=1)
