"""Daily snapshot of every channel's numbers into Postgres (Supabase project "content-studio").
Needs secret SUPABASE_DB_URL (Session pooler connection string). Creates its tables itself. No-op if the secret is missing.
Tables: account_daily (one row per channel/platform/day), post_daily (one row per post/day), view post_latest."""
import json, os, re, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL = os.environ.get("SUPABASE_DB_URL")

DDL = """
create table if not exists account_daily (
  day date not null, channel text not null, platform text not null,
  followers int, views numeric, reach numeric, likes numeric, comments numeric, shares numeric, saves numeric,
  profile_views numeric, watch_min numeric, avg_view_s numeric, updated_at timestamptz default now(),
  primary key (day, channel, platform));
create table if not exists post_daily (
  day date not null, channel text not null, platform text not null, post_key text not null,
  title text, url text, published_at timestamptz, views numeric, reach numeric, likes numeric, comments numeric,
  shares numeric, saves numeric, avg_watch_s numeric, skip_rate numeric, duration_s numeric, updated_at timestamptz default now(),
  primary key (day, platform, post_key));
create or replace view post_latest as
  select distinct on (platform, post_key) * from post_daily order by platform, post_key, day desc;
"""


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


def main():
    if not URL:
        print("SUPABASE_DB_URL not set, skipping DB sync"); return
    import psycopg
    acc, posts = rows()
    with psycopg.connect(URL, prepare_threshold=None) as c, c.cursor() as cur:
        cur.execute(DDL)
        cur.executemany("""insert into account_daily values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,now())
          on conflict (day, channel, platform) do update set followers=excluded.followers, views=excluded.views, reach=excluded.reach,
          likes=excluded.likes, comments=excluded.comments, shares=excluded.shares, saves=excluded.saves, profile_views=excluded.profile_views,
          watch_min=excluded.watch_min, avg_view_s=excluded.avg_view_s, updated_at=now()""", acc)
        cur.executemany("""insert into post_daily values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,now())
          on conflict (day, platform, post_key) do update set title=excluded.title, url=excluded.url, views=excluded.views, reach=excluded.reach,
          likes=excluded.likes, comments=excluded.comments, shares=excluded.shares, saves=excluded.saves, avg_watch_s=excluded.avg_watch_s,
          skip_rate=excluded.skip_rate, duration_s=excluded.duration_s, updated_at=now()""", posts)
    print(f"DB sync: {len(acc)} account rows, {len(posts)} post rows")


if __name__ == "__main__":
    main()
