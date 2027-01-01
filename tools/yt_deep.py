"""Deep scan of every video of every channel -> state/yt_deep.json (only when the Insights workflow runs by hand with "deep" ticked).

For each video: title, publish time, length, live counts (YouTube Data API) and, from YouTube Analytics, views per day, traffic source,
country and subscribed/not subscribed. Read-only. YouTube's API has no "viewed vs swiped away": engaged views / views is the nearest number."""
import concurrent.futures, datetime, json, os, sys, urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yt_studio import CHANNELS, access_token, call, report
from yt_stats import seconds

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "state", "yt_deep.json")
CUTS = {"day": "day", "traffic": "insightTrafficSourceType", "country": "country", "subscribed": "subscribedStatus"}


def data(token, path, **q):
    return call(f"https://www.googleapis.com/youtube/v3/{path}?{urllib.parse.urlencode(q)}", headers={"Authorization": f"Bearer {token}"})


def uploads(token, channel_id):
    ids, page = [], None
    while True:
        d = data(token, "playlistItems", part="contentDetails", playlistId="UU" + channel_id[2:], maxResults=50, **({"pageToken": page} if page else {}))
        ids += [i["contentDetails"]["videoId"] for i in d.get("items") or []]
        page = d.get("nextPageToken")
        if not page:
            break
    out = {}
    for i in range(0, len(ids), 50):
        for v in data(token, "videos", part="snippet,contentDetails,statistics,status", id=",".join(ids[i:i + 50])).get("items") or []:
            s, n = v.get("statistics") or {}, v["snippet"]
            out[v["id"]] = {"title": n["title"], "published": n["publishedAt"], "seconds": seconds(v["contentDetails"].get("duration")),
                            "privacy": v["status"]["privacyStatus"], "language": n.get("defaultAudioLanguage") or n.get("defaultLanguage"),
                            "category": n.get("categoryId"), "tags": len(n.get("tags") or []), "made_for_kids": v["status"].get("madeForKids"),
                            "synthetic": v["status"].get("containsSyntheticMedia"),
                            "views": int(s.get("viewCount") or 0), "likes": int(s.get("likeCount") or 0), "comments": int(s.get("commentCount") or 0)}
    return out


def cut(token, vid, name):
    more = {"sort": "day"} if name == "day" else {"sort": "-views", "maxResults": 15} if name == "country" else {}
    rows = report(token, CUTS[name], {"views": "v", "engagedViews": "e", "averageViewPercentage": "p"}, filters=f"video=={vid}", **more)
    return vid, name, [[r[CUTS[name]], r["v"], r["e"], round(r["p"] or 0)] for r in rows]


def main():
    out = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "channels": {}, "errors": []}
    for slug, (cid, secret) in CHANNELS.items():
        try:
            token = access_token(os.environ[secret])
            vids = out["channels"][slug] = uploads(token, cid)
        except (RuntimeError, OSError, KeyError) as e:
            out["errors"].append(f"{slug}: {type(e).__name__} {e}"[:300]); continue
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            for job in concurrent.futures.as_completed([pool.submit(cut, token, v, c) for v in vids if vids[v]["views"] for c in CUTS]):
                try:
                    vid, name, rows = job.result()
                    vids[vid][name] = rows
                except (RuntimeError, OSError) as e:
                    out["errors"].append(f"{slug}: {e}"[:300])
        print(slug, len(vids), "videos")
    print(len(out["errors"]), "errors", *out["errors"][:5], sep="\n")
    json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    main()
