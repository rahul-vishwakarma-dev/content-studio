"""YouTube numbers of every channel (all videos, not only the ones a posting service knows about) -> state/yt_insights.json

Read through Upload-Post's YouTube API: about 10 units a day of the free 200. Public counts work for any channel; watch time and
average view duration only for channels connected to an Upload-Post profile (free plan: 2 profiles), and only while Upload-Post's
own YouTube Analytics quota lasts: it opens about 08:35 UTC and is usually gone by the afternoon.
python tools/yt_stats.py --window-open   prints true when watch time is probably readable and today's is not saved yet
Read-only. A failure never stops the job: the error is written into the snapshot."""
import datetime, json, os, re, sys, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "state", "yt_insights.json")
API = "https://api.upload-post.com/api"
READER = "bigheadtales"   # profile used for public reads
# channel slug -> (YouTube channel id, Upload-Post profile that is signed in to it, or None)
# Order matters: on 22 Dec 2026 the watch-time quota ran out after about 30 videos, and Katha Kosh can also be read in vidIQ.
CHANNELS = {
    "big-head-tales": ("UCNGVk6ECF4cTVN47_NAYmCw", "bigheadtales"),
    "katha-kosh": ("UCJwexYUro-u_mJOxN5OLxcw", "default"),
    "kabhi-socha": ("UCwVPnnUMcs6--SWZMs6dfMA", None),
}
DEEP_POSTS = 40   # newest videos per channel asked for watch time (the live endpoint allows 100 per 5 minutes)


def get(path, **q):
    req = urllib.request.Request(f"{API}/{path}?{urllib.parse.urlencode(q)}", headers={
        "Authorization": f"Apikey {os.environ['UPLOAD_POST_API_KEY']}", "User-Agent": "content-studio-bot", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{path}: HTTP {e.code} {e.read().decode(errors='replace')[:200]}") from None


def seconds(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (86400, 3600, 60, 1))) if m else None


def num(x):
    return None if x is None else int(x)


def video_ids(channel_id):
    ids, page = [], None
    while True:
        # a channel's uploads playlist id is its channel id with UU instead of UC
        d = get(f"uploadposts/youtube/playlists/UU{channel_id[2:]}/items", user=READER, parts="contentDetails", max_results=50,
                **({"page_token": page} if page else {}))
        ids += [i["contentDetails"]["videoId"] for i in d.get("items") or []]
        page = d.get("next_page_token")
        if not page:
            return ids


def videos(ids):
    out = []
    for i in range(0, len(ids), 50):
        for v in get("uploadposts/youtube/videos", user=READER, ids=",".join(ids[i:i + 50]), parts="snippet,contentDetails,statistics").get("items") or []:
            s = v.get("statistics") or {}
            out.append({"id": v["id"], "title": v["snippet"]["title"], "publishedAt": v["snippet"]["publishedAt"],
                        "duration_s": seconds((v.get("contentDetails") or {}).get("duration")),
                        "views": num(s.get("viewCount")), "likes": num(s.get("likeCount")), "comments": num(s.get("commentCount"))})
    return sorted(out, key=lambda v: v["publishedAt"], reverse=True)


def add_watch_time(vids, profile):
    """Adds watch_min / avg_view_s / avg_view_pct in place. Returns how many videos got them."""
    done = 0
    for v in vids[:DEEP_POSTS]:
        try:
            p = get("uploadposts/post-analytics", platform_post_id=v["id"], platform="youtube", user=profile)
            m = ((p.get("platforms") or {}).get("youtube") or {}).get("post_metrics") or {}
        except Exception as ex:
            print("  watch time:", str(ex)[:160]); m = {}
        if m.get("average_view_duration_seconds"):
            v.update(watch_min=m.get("watch_time_minutes"), avg_view_s=m["average_view_duration_seconds"], avg_view_pct=m.get("average_view_percentage"))
            done += 1
        elif "quota" in " ".join(m.get("warnings") or []):   # used up until tomorrow. (Videos under ~3 days old also have no watch time yet.)
            print("  watch time: Upload-Post's YouTube Analytics quota is used up"); break
    return done


def window_open(now, last):
    """last = the previous snapshot. Its watch time counts as today's when it was taken since today's window opened."""
    start = now.replace(hour=8, minute=35, second=0, microsecond=0)
    if not start <= now < now.replace(hour=12, minute=0, second=0, microsecond=0):
        return False
    done = any(c.get("watch_time_for") for c in (last.get("channels") or {}).values())
    return not (done and datetime.datetime.fromisoformat(last["at"]) >= start)


def main():
    snap = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "channels": {}}
    if not os.environ.get("UPLOAD_POST_API_KEY"):
        print("no UPLOAD_POST_API_KEY"); return
    info = {}
    try:
        for c in get("uploadposts/youtube/channel/lookup", user=READER, ids=",".join(c for c, _ in CHANNELS.values())).get("items") or []:
            info[c["id"]] = c.get("statistics") or {}
    except Exception as ex:
        snap["error"] = str(ex)[:300]; print(snap["error"])
    for slug, (cid, profile) in CHANNELS.items():
        s = info.get(cid) or {}
        ch = snap["channels"][slug] = {"channel_id": cid, "subscribers": num(s.get("subscriberCount")), "total_views": num(s.get("viewCount")),
                                       "video_count": num(s.get("videoCount")), "videos": []}
        try:
            ch["videos"] = videos(video_ids(cid))
            ch["watch_time_for"] = add_watch_time(ch["videos"], profile) if profile else 0
        except Exception as ex:
            ch["error"] = str(ex)[:300]
        if profile and slug != "katha-kosh":   # Katha Kosh's account analytics are already in insights.json
            try:
                ch["analytics"] = get(f"analytics/{profile}", platforms="youtube").get("youtube")
            except Exception as ex:
                ch["analytics_error"] = str(ex)[:300]
        print(slug, {k: v for k, v in ch.items() if k not in ("videos", "analytics")}, "videos:", len(ch["videos"]))
    json.dump(snap, open(OUT, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    if "--window-open" in sys.argv:
        last = json.load(open(OUT)) if os.path.exists(OUT) else {}
        print(str(window_open(datetime.datetime.now(datetime.timezone.utc), last)).lower())
    else:
        main()
