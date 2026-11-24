"""Daily snapshot of every channel's numbers into Postgres (Supabase project "content-studio").
Posts to the Supabase edge function "ingest", authenticated with the GitHub Actions OIDC token: no stored secret.
Tables: account_daily (one row per channel/platform/day), post_daily (one row per post/day), view post_latest."""
import json, os, re, datetime, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))




def n(x):
    return None if x in (None, "") else float(x)


def rows():
    day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=5, minutes=30))).date()
    acc, posts = [], []
    ins = json.load(open(os.path.join(ROOT, "state", "insights.json")))
    up = ins.get("upload_post") or {}
    for plat, a in up.items():
        if isinstance(a, dict):
            acc.append((day, "katha-kosh", plat, a.get("followers"), n(a.get("views")), n(a.get("reach")), n(a.get("likes")), n(a.get("comments")),
                        n(a.get("shares")), n(a.get("saves")), n(a.get("profileViews")), n(a.get("watch_time_minutes")), n(a.get("average_view_duration_seconds"))))
    for p in ((ins.get("zernio") or {}).get("posts") or {}).get("posts") or []:
        a = p.get("analytics") or {}
        title = (p.get("content") or "").split("\n")[0][:200]
        posts.append((day, "katha-kosh", p.get("platform"), p.get("_id"), title, p.get("platformPostUrl"), p.get("publishedAt"),
                      n(a.get("views")), n(a.get("reach")), n(a.get("likes")), n(a.get("comments")), n(a.get("shares")), n(a.get("saves")),
                      n(a.get("igReelsAvgWatchTime")) / 1000 if a.get("igReelsAvgWatchTime") else None, n(a.get("reelsSkipRate")), n(a.get("videoDurationSeconds"))))
    ksf = os.path.join(ROOT, "state", "ks_insights.json")
    if os.path.exists(ksf):
        eps = {}
        for f in os.listdir(os.path.join(ROOT, "kabhi-socha", "episodes")):
            if f.endswith(".json"):
                e = json.load(open(os.path.join(ROOT, "kabhi-socha", "episodes", f))); eps[e.get("id", f[:-5])] = e.get("title")
        for r in json.load(open(ksf)).get("posts") or []:
            if r.get("status") == "scheduled":
                continue
            posts.append((day, "kabhi-socha", "youtube", r["id"], eps.get(r["id"]), r.get("url") or r.get("link"), None,
                          n(r.get("views")), None, n(r.get("reactions")), n(r.get("comments")), n(r.get("shares")), n(r.get("saves")),
                          n(r.get("averageTimeWatched")), None, None))
    return acc, posts


ACC = ["day", "channel", "platform", "followers", "views", "reach", "likes", "comments", "shares", "saves", "profile_views", "watch_min", "avg_view_s"]
POST = ["day", "channel", "platform", "post_key", "title", "url", "published_at", "views", "reach", "likes", "comments", "shares", "saves",
        "avg_watch_s", "skip_rate", "duration_s"]
FN = "https://bthsvratilesxxuffffo.supabase.co/functions/v1/ingest"


def oidc():
    """GitHub Actions OIDC token (needs `permissions: id-token: write`); the edge function only accepts this repo's main branch."""
    u, t = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"), os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not u:
        return None
    r = urllib.request.Request(u + "&audience=content-studio", headers={"Authorization": f"bearer {t}"})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())["value"]


def main():
    tok = oidc()
    if not tok:
        print("no OIDC token (run inside GitHub Actions with id-token: write)"); return
    acc, posts = rows()
    j = lambda cols, r: {k: (v.isoformat() if hasattr(v, "isoformat") else v) for k, v in zip(cols, r)}
    body = {"account_rows": [j(ACC, r) for r in acc], "post_rows": [j(POST, r) for r in posts]}
    req = urllib.request.Request(FN, data=json.dumps(body, ensure_ascii=False).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    try:
        print("DB sync:", urllib.request.urlopen(req, timeout=60).read().decode())
    except urllib.error.HTTPError as e:
        print("DB sync failed", e.code, e.read().decode()[:300]); raise SystemExit(1)


if __name__ == "__main__":
    main()
