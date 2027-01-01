"""Shorts of the last 120 days in our niches, most viewed first -> state/yt_niche.json (Insights workflow, by hand, with "niche" ticked).

Public data only, through YouTube's Data API. Each search costs 100 of the 10,000 free units a day."""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from yt_deep import data
from yt_stats import seconds
from yt_studio import CHANNELS, access_token

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "state", "yt_niche.json")
SEARCHES = [   # niche, language, region, words
    ("history-en", "en", "US", "weird history animated shorts"), ("history-en", "en", "US", "ancient rome facts animation shorts"),
    ("history-en", "en", "US", "true story history cartoon shorts"), ("history-en", "en", "US", "unsolved history mystery animated shorts"),
    ("curiosity-hi", "hi", "IN", "क्यों होता है 3d animation shorts"), ("curiosity-hi", "hi", "IN", "rochak tathya science shorts hindi animation"),
    ("mythology-hi", "hi", "IN", "पौराणिक कथा animation shorts"), ("mythology-hi", "hi", "IN", "mahabharat ramayan rahasya shorts animation"),
    ("mythology-hi", "hi", "IN", "विक्रम बेताल कहानी shorts"),
]


def main():
    token = access_token(os.environ[CHANNELS["big-head-tales"][1]])
    since = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=120)).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = {}
    for niche, lang, region, q in SEARCHES:
        try:
            d = data(token, "search", part="id", type="video", videoDuration="short", order="viewCount", maxResults=50, q=q, relevanceLanguage=lang, regionCode=region, publishedAfter=since)
        except (RuntimeError, OSError) as e:
            print(q, e); continue
        for i in d.get("items") or []:
            found.setdefault(i["id"]["videoId"], (niche, q))
    ids, rows, chans = list(found), [], {}
    for i in range(0, len(ids), 50):
        for v in data(token, "videos", part="snippet,contentDetails,statistics", id=",".join(ids[i:i + 50])).get("items") or []:
            s, n = v.get("statistics") or {}, v["snippet"]
            rows.append({"id": v["id"], "niche": found[v["id"]][0], "q": found[v["id"]][1], "title": n["title"], "channel": n["channelTitle"], "cid": n["channelId"],
                         "published": n["publishedAt"], "seconds": seconds(v["contentDetails"].get("duration")), "views": int(s.get("viewCount") or 0),
                         "likes": int(s.get("likeCount") or 0), "comments": int(s.get("commentCount") or 0), "text": (n.get("description") or "")[:200]})
    cids = sorted({r["cid"] for r in rows})
    for i in range(0, len(cids), 50):
        for c in data(token, "channels", part="snippet,statistics", id=",".join(cids[i:i + 50])).get("items") or []:
            s = c["statistics"]
            chans[c["id"]] = {"since": c["snippet"]["publishedAt"][:10], "subs": int(s.get("subscriberCount") or 0), "videos": int(s.get("videoCount") or 0), "views": int(s.get("viewCount") or 0)}
    for r in rows:
        r["ch"] = chans.get(r.pop("cid"))
    rows.sort(key=lambda r: -r["views"])
    json.dump(rows, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "Shorts from", len(cids), "channels")


if __name__ == "__main__":
    main()
