"""YouTube Studio numbers of every channel, straight from Google's free YouTube Analytics API -> Supabase (yt_studio_* and yt_retention).

Every run reads the full history again: daily totals, each video, traffic source, country, device, age/gender, and up to
CURVES second-by-second retention curves per channel (new videos first, then the ones read longest ago).
Google publishes watch time 2-3 days late.

Secrets: BHT_YT_CLIENT_ID + BHT_YT_CLIENT_SECRET (one Google "Web application" client for all channels) and one sign-in per channel,
see CHANNELS. A channel without a sign-in is skipped. How to make them: docs/insights-database.md
"""
import datetime, json, os, sys, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from db_sync import oidc

CHANNELS = {   # slug: (channel id, secret with the refresh token)
    "big-head-tales": ("UCNGVk6ECF4cTVN47_NAYmCw", "BHT_YT_REFRESH_TOKEN"),
    "kabhi-socha": ("UCwVPnnUMcs6--SWZMs6dfMA", "KS_YT_STATS_REFRESH_TOKEN"),
    "katha-kosh": ("UCJwexYUro-u_mJOxN5OLxcw", "KK_YT_STATS_REFRESH_TOKEN"),
    "oops-ahoy": ("UC8cVSxYY60hWQCiqZS_zXyw", "OA_YT_REFRESH_TOKEN"),
}
SINCE = "2026-11-01"   # before our first channel started
CURVES = 60
FN = "https://bthsvratilesxxuffffo.supabase.co/functions/v1/youtube"
WATCH = {"views": "views", "engagedViews": "engaged_views", "estimatedMinutesWatched": "watch_min", "averageViewDuration": "avg_view_s",
         "averageViewPercentage": "avg_view_pct"}
SOCIAL = {"likes": "likes", "comments": "comments", "shares": "shares"}


def call(url, data=None, headers=None):
    try:
        return json.loads(urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers or {}), timeout=90).read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code} {e.read().decode(errors='replace')[:300]}") from None


def save(body):
    return call(FN, json.dumps(body).encode(), {"Authorization": f"Bearer {oidc()}", "Content-Type": "application/json"})


def access_token(refresh):
    form = {"grant_type": "refresh_token", "refresh_token": refresh, "client_id": os.environ["BHT_YT_CLIENT_ID"],
            "client_secret": os.environ["BHT_YT_CLIENT_SECRET"]}
    d = call("https://oauth2.googleapis.com/token", urllib.parse.urlencode(form).encode())
    print("  sign-in works, permissions:", ", ".join(sorted(s.rsplit("/", 1)[-1] for s in d.get("scope", "").split())))
    return d["access_token"]


def report(token, dimensions, metrics, **more):
    """One Analytics report as a list of dicts, with our column names."""
    q = {"ids": "channel==MINE", "startDate": SINCE, "endDate": str(datetime.date.today()), "dimensions": dimensions, "metrics": ",".join(metrics), **more}
    d = call("https://youtubeanalytics.googleapis.com/v2/reports?" + urllib.parse.urlencode(q), headers={"Authorization": f"Bearer {token}"})
    names = [metrics.get(c["name"], c["name"]) for c in d["columnHeaders"]]
    return [dict(zip(names, r)) for r in d.get("rows") or []]


def read_channel(slug, channel_id, refresh):
    """Saves one channel. Returns (what was saved, error texts): one refused report does not stop the others."""
    token = access_token(refresh)
    mine = call("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true", headers={"Authorization": f"Bearer {token}"}).get("items") or [{}]
    if mine[0].get("id") != channel_id:
        raise RuntimeError(f"this sign-in belongs to another channel ({mine[0].get('id')}): sign in again and pick {slug}")
    today = str(datetime.date.today())
    saved, errors, videos = {}, [], []

    def part(name, table, read):
        try:
            rows = read()
            saved[name] = len(rows)
            if rows:
                save({table: rows})
        except (RuntimeError, OSError) as e:
            errors.append(f"{slug} {name}: {e}")

    def daily():
        return [{"channel": slug, **r} for r in report(token, "day", {**WATCH, **SOCIAL, "subscribersGained": "subs_gained", "subscribersLost": "subs_lost"}, sort="day")]

    def per_video():
        for r in report(token, "video", {**WATCH, **SOCIAL, "subscribersGained": "subs_gained"}, sort="-views", maxResults=200):
            videos.append(r.pop("video"))
            r.update(channel=slug, as_of=today, video_id=videos[-1])
            yield r

    def breakdown(kind, dimension):
        return [{"channel": slug, "as_of": today, "kind": kind, "key": r.pop(dimension), **r} for r in report(token, dimension, WATCH)]

    def age_gender():
        return [{"channel": slug, "as_of": today, "kind": "age_gender", "key": f"{r['ageGroup']}/{r['gender']}", "viewer_pct": r["viewer_pct"]}
                for r in report(token, "ageGroup,gender", {"viewerPercentage": "viewer_pct"})]

    def retention():
        have = {r["video_id"]: r["as_of"] for r in save({"read_retention": slug})}
        rows = []
        for v in sorted((v for v in videos if have.get(v) != today), key=lambda v: have.get(v, ""))[:CURVES]:
            curve = report(token, "elapsedVideoTimeRatio", {"audienceWatchRatio": "watch", "relativeRetentionPerformance": "similar"}, filters=f"video=={v}")
            if curve:
                rows.append({"channel": slug, "video_id": v, "as_of": today, "watch_ratio": [c["watch"] for c in curve], "vs_similar": [c["similar"] for c in curve]})
        return rows

    part("days", "yt_studio_daily", daily)
    part("videos", "yt_studio_video", lambda: list(per_video()))
    for kind, dimension in (("traffic", "insightTrafficSourceType"), ("country", "country"), ("device", "deviceType")):
        part(kind, "yt_studio_breakdown", lambda: breakdown(kind, dimension))
    part("age_gender", "yt_studio_breakdown", age_gender)
    part("retention", "yt_retention", retention)
    return saved, errors


def main():
    errors = []
    for slug, (channel_id, secret) in CHANNELS.items():
        if not (os.environ.get(secret) and os.environ.get("BHT_YT_CLIENT_ID") and os.environ.get("BHT_YT_CLIENT_SECRET")):
            print(f"{slug}: not connected yet (secret {secret} or BHT_YT_CLIENT_ID/SECRET is missing)"); continue
        try:
            saved, bad = read_channel(slug, channel_id, os.environ[secret])
            print(slug, saved); errors += bad
        except (RuntimeError, OSError) as e:
            errors.append(f"{slug}: {e}")
    if errors:
        print(*(f"::error::{e}" for e in errors), sep="\n"); raise SystemExit(1)


if __name__ == "__main__":
    main()
