"""Daily snapshot of every channel's numbers into Postgres (Supabase project "content-studio").
Posts to the Supabase edge function "ingest", authenticated with the GitHub Actions OIDC token: no stored secret.
Tables: account_daily (one row per channel/platform/day), post_daily (one row per post/day). Read them through the views
post_latest, post_scorecard, post_growth, account_growth. A null never overwrites a known value (database trigger), so several
runs a day add up. Guide: docs/insights-database.md
python tools/db_sync.py             save today's snapshot files
python tools/db_sync.py --backfill  save every past snapshot in the git history (needs a full clone)"""
import json, os, subprocess, sys, datetime, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
FILES = ("insights", "ks_insights", "yt_insights")


def n(x):
    return None if x in (None, "") else float(x)


def video_id(url):
    u = str(url or "")
    return u.split("?v=")[-1].split("&")[0].rstrip("/").split("/")[-1] if "youtu" in u else None


def ks_titles():
    eps, d = {}, os.path.join(ROOT, "kabhi-socha", "episodes")
    for f in os.listdir(d):
        if f.endswith(".json"):
            e = json.load(open(os.path.join(d, f))); eps[e.get("id", f[:-5])] = e.get("title")
    return eps


def rows(day, ins, ks, yt):
    """(account rows, post rows) of one day, from that day's snapshot files."""
    acc, posts = {}, {}   # keyed like the tables, so a run never sends the same row twice
    def account(ch, plat, a):
        views = a.get("views") if a.get("views") is not None else a.get("impressions")   # YouTube calls its views "impressions"
        acc[ch, plat] = {"followers": a.get("followers"), "views": n(views), "reach": n(a.get("reach")), "likes": n(a.get("likes")),
                         "comments": n(a.get("comments")), "shares": n(a.get("shares")), "saves": n(a.get("saves")), "profile_views": n(a.get("profileViews")),
                         "watch_min": n(a.get("watch_time_minutes")) or None, "avg_view_s": n(a.get("average_view_duration_seconds")) or None, "raw": a}

    for plat, a in (ins.get("upload_post") or {}).items():
        if isinstance(a, dict) and "followers" in a:
            account("katha-kosh", plat, a)
    for p in ((ins.get("zernio") or {}).get("posts") or {}).get("posts") or []:
        a = p.get("analytics") or {}
        pid = next((x.get("platformPostId") for x in p.get("platforms") or [] if x.get("platform") == p.get("platform")), None)
        posts["katha-kosh", p.get("platform"), pid or p.get("_id")] = {
            "post_key": p.get("_id"), "platform_post_id": pid, "title": (p.get("content") or "").split("\n")[0][:200], "url": p.get("platformPostUrl"),
            "published_at": p.get("publishedAt"), "views": n(a.get("views")), "reach": n(a.get("reach")), "likes": n(a.get("likes")),
            "comments": n(a.get("comments")), "shares": n(a.get("shares")), "saves": n(a.get("saves")),
            "avg_watch_s": n(a.get("igReelsAvgWatchTime")) / 1000 if a.get("igReelsAvgWatchTime") else None,
            "skip_rate": n(a.get("reelsSkipRate")), "duration_s": n(a.get("videoDurationSeconds"))}
    for p in (ins.get("instagram") or {}).get("posts") or []:   # since 22 Dec 2026; before that Instagram came with Zernio's posts
        if p.get("views") is None:
            continue   # an older reel, not read today: its last row stays the latest one
        posts["katha-kosh", "instagram", p["id"]] = {
            "post_key": p["id"], "platform_post_id": p["id"], "published_at": p.get("publishedAt"),
            **{k: p.get(k) for k in ("title", "url", "views", "reach", "likes", "comments", "shares", "saves", "avg_watch_s", "skip_rate", "duration_s", "watch_min")}}
    eps = ks_titles() if ks.get("posts") else {}
    for r in ks.get("posts") or []:
        if r.get("status") == "scheduled":
            continue
        url = r.get("link") or r.get("url"); vid = video_id(url)
        posts["kabhi-socha", "youtube", vid or r["id"]] = {
            "post_key": r["id"], "platform_post_id": vid, "title": eps.get(r["id"]), "url": url, "views": n(r.get("views")), "likes": n(r.get("reactions")),
            "comments": n(r.get("comments")), "shares": n(r.get("shares")), "saves": n(r.get("saves")), "avg_watch_s": n(r.get("averageTimeWatched"))}
    # YouTube's own counts: fresher than the posting services', and they include videos posted by hand
    for ch, c in (yt.get("channels") or {}).items():
        if c.get("analytics"):
            account(ch, "youtube", c["analytics"])
        if c.get("total_views") is not None:
            acc.setdefault((ch, "youtube"), {}).update(followers=c.get("subscribers"), total_views=c["total_views"], video_count=c.get("video_count"))
        for v in c.get("videos") or []:
            row = posts.setdefault((ch, "youtube", v["id"]), {"post_key": v["id"], "platform_post_id": v["id"], "url": f"https://www.youtube.com/shorts/{v['id']}"})
            fresh = {"title": row.get("title") or v["title"], "published_at": v["publishedAt"], "duration_s": v.get("duration_s"), "views": v.get("views"),
                     "likes": v.get("likes"), "comments": v.get("comments"), "watch_min": v.get("watch_min"), "avg_watch_s": v.get("avg_view_s"),
                     "avg_view_pct": v.get("avg_view_pct")}
            row.update({k: x for k, x in fresh.items() if x is not None})
    d = day.isoformat()
    return ([{**dict.fromkeys(ACC), **r, "day": d, "channel": c, "platform": p} for (c, p), r in acc.items()],
            [{**dict.fromkeys(POST), **r, "day": d, "channel": c, "platform": p} for (c, p, _), r in posts.items()])


# every row of a request must have the same keys
ACC = ["day", "channel", "platform", "followers", "views", "reach", "likes", "comments", "shares", "saves", "profile_views", "watch_min", "avg_view_s",
       "total_views", "video_count", "raw"]
POST = ["day", "channel", "platform", "post_key", "platform_post_id", "title", "url", "published_at", "views", "reach", "likes", "comments", "shares",
        "saves", "avg_watch_s", "skip_rate", "duration_s", "watch_min", "avg_view_pct"]
FN = "https://bthsvratilesxxuffffo.supabase.co/functions/v1/ingest"


def oidc():
    """GitHub Actions OIDC token (needs `permissions: id-token: write`); the edge function only accepts this repo's main branch."""
    u, t = os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"), os.environ.get("ACTIONS_ID_TOKEN_REQUEST_TOKEN")
    if not u:
        return None
    r = urllib.request.Request(u + "&audience=content-studio", headers={"Authorization": f"bearer {t}"})
    return json.loads(urllib.request.urlopen(r, timeout=30).read())["value"]


def send(day, ins, ks, yt):
    """Saves one day. Returns an error text, or None."""
    acc, posts = rows(day, ins, ks, yt)
    tok = oidc()   # short-lived, so a new one for each request
    req = urllib.request.Request(FN, data=json.dumps({"account_rows": acc, "post_rows": posts}, ensure_ascii=False).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    try:
        out = json.loads(urllib.request.urlopen(req, timeout=60).read())
    except urllib.error.HTTPError as e:
        return f"{day}: HTTP {e.code} {e.read().decode(errors='replace')[:300]}"
    print("DB sync", day, out)
    # the function answers 200 with the database's message in place of a count when a write is refused
    return f"{day}: {out}" if any(isinstance(v, str) for v in out.values()) else None


def snapshot(name, commit=None):
    try:
        if commit:
            return json.loads(subprocess.run(["git", "show", f"{commit}:state/{name}.json"], cwd=ROOT, capture_output=True, check=True).stdout)
        return json.load(open(os.path.join(ROOT, "state", f"{name}.json")))
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return {}


def history():
    """(day, snapshots) for every day in the git history; the last snapshot of a day wins."""
    log = subprocess.run(["git", "log", "--reverse", "--format=%h", "--", "state/insights.json"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    days = {}
    for commit in log.split():
        snaps = [snapshot(f, commit) for f in FILES]
        if snaps[0].get("at"):
            days[datetime.datetime.fromisoformat(snaps[0]["at"]).astimezone(IST).date()] = snaps
    return sorted(days.items())


def main():
    if not os.environ.get("ACTIONS_ID_TOKEN_REQUEST_URL"):
        print("no OIDC token (run inside GitHub Actions with id-token: write)"); return
    if "--backfill" in sys.argv:
        jobs = history()
    else:
        jobs = [(datetime.datetime.now(IST).date(), [snapshot(f) for f in FILES])]
    errors = [e for e in (send(day, *snaps) for day, snaps in jobs) if e]
    if errors:
        print("DB sync failed:", *errors, sep="\n"); raise SystemExit(1)


if __name__ == "__main__":
    main()
