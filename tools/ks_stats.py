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
    T = 'query($n:String!){ __type(name:$n){ name kind fields{ name args{name type{name kind ofType{name kind}}} type{ name kind ofType{ name kind ofType{ name kind ofType{name}}} } } inputFields{name type{name kind ofType{name kind}}} enumValues{name} } }'
    def ty(n):
        return buffer.gql(T, {"n": n})["__type"]
    def base(t):
        while t and t.get("ofType"): t = t["ofType"]
        return t and t.get("name")
    post = ty("Post"); mt = base(next(f for f in post["fields"] if f["name"] == "metrics")["type"])
    m = ty(mt); print("metrics type", mt, json.dumps(m)[:800])
    for f in (m.get("fields") or []):
        b = base(f["type"])
        if b and b not in ("String", "Int", "Float", "Boolean", "ID", "DateTime"):
            print("  sub", b, json.dumps(ty(b))[:600])
    qt = buffer.gql('{ __schema { queryType { fields { name args { name type { name kind ofType { name kind ofType{name} } } } type{name kind ofType{name kind ofType{name}}} } } } }')
    for f in qt["__schema"]["queryType"]["fields"]:
        if f["name"] in ("posts", "aggregatedPostMetrics"):
            print("query", json.dumps(f)[:700])
            for a in f["args"]:
                b = base(a["type"]); print("   arg", a["name"], b, json.dumps(ty(b))[:700] if b and b[0].isupper() and b not in ("String","Int","ID","Boolean") else "")
    out["introspect"] = True
except Exception as ex:
    print("buffer:", str(ex)[:300]); out["buffer_error"] = str(ex)[:300]
os.makedirs("state", exist_ok=True)
json.dump(out, open("state/ks_insights.json", "w"), indent=1)
