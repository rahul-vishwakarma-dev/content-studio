"""Pull Katha Kosh's engagement (views, likes, comments, shares, saves) into state/insights.json.

Sources: Zernio analytics API (YouTube posts, also those it did not publish) and Upload-Post (account totals and every
Instagram reel; Instagram left Zernio on 22 Dec 2026). Read-only: costs no posting quota. Never fails the job.
"""
import base64, datetime, json, os, re, urllib.parse, urllib.request

OUT = "state/insights.json"
FROM_DAYS = 365   # every post of the channel, so old ones keep their daily row
ACCOUNTS = {"kathaakoshofficial", "kathakosh_official"}   # Zernio also holds other channels
IG_DEEP = 50      # newest reels read one by one for watch time (Upload-Post allows 100 such reads per 5 minutes, shared with yt_stats.py)


def get(url, headers):
    req = urllib.request.Request(url, headers=headers | {"User-Agent": "kathakosh-bot", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def zernio():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key: return {"error": "no key"}
    h = {"Authorization": f"Bearer {key}"}
    frm = (datetime.date.today() - datetime.timedelta(days=FROM_DAYS)).isoformat()
    out = {}
    try:
        url = f"https://zernio.com/api/v1/analytics?source=all&limit=100&fromDate={frm}"
        first = out["posts"] = get(url, h)
        for page in range(2, ((first.get("pagination") or {}).get("pages") or 1) + 1):   # 100 posts per page
            first["posts"] += get(f"{url}&page={page}", h).get("posts") or []
        first["posts"] = [p for p in first.get("posts") or []
                          if any(a.get("accountUsername") in ACCOUNTS for a in p.get("platforms") or [])]
        for p in first["posts"]:   # expiring image links: big, and useless a day later
            p.pop("thumbnailUrl", None); p.pop("mediaItems", None)
    except Exception as e:
        out["posts_error"] = str(e)
    try:
        out["followers"] = get("https://zernio.com/api/v1/accounts/follower-stats", h)
    except Exception as e:
        out["followers_error"] = str(e)
    return out


def upload_post():
    key = os.environ.get("UPLOAD_POST_API_KEY"); user = os.environ.get("UPLOAD_POST_USER", "kathakosh")
    if not key: return {"error": "no key"}
    try:
        return get(f"https://api.upload-post.com/api/analytics/{urllib.parse.quote(user)}?platforms=instagram,youtube",
                   {"Authorization": f"Apikey {key}"})
    except Exception as e:
        return {"error": str(e)}


def reel_seconds(media_url):
    """Instagram gives no duration field; its video link carries one."""
    efg = (urllib.parse.parse_qs(urllib.parse.urlparse(media_url or "").query).get("efg") or [""])[0]
    m = re.search(rb'"duration_s":(\d+)', base64.urlsafe_b64decode(efg + "=" * (-len(efg) % 4))) if efg else None
    return int(m[1]) if m else None


def instagram():
    """Every reel of the account, newest first; the newest IG_DEEP with their numbers."""
    key = os.environ.get("UPLOAD_POST_API_KEY"); user = os.environ.get("UPLOAD_POST_USER", "kathakosh")
    if not key: return {"error": "no key"}
    h = {"Authorization": f"Apikey {key}"}; api = "https://api.upload-post.com/api/uploadposts"
    out, cursor = {"posts": []}, None
    try:
        while True:
            d = get(f"{api}/media?" + urllib.parse.urlencode({"user": user, "platform": "instagram", "limit": 100, **({"cursor": cursor} if cursor else {})}), h)
            out["posts"] += [{"id": m["id"], "title": (m.get("caption") or "").split("\n")[0][:200], "url": m.get("permalink"),
                              "publishedAt": m.get("timestamp"), "duration_s": reel_seconds(m.get("media_url"))} for m in d.get("media") or []]
            cursor = (d.get("pagination") or {}).get("next_cursor")
            if not cursor: break
        for p in out["posts"][:IG_DEEP]:
            d = get(f"{api}/post-analytics?" + urllib.parse.urlencode({"platform_post_id": p["id"], "platform": "instagram", "user": user}), h)
            m = ((d.get("platforms") or {}).get("instagram") or {}).get("post_metrics") or {}
            p.update({k: m.get(k) for k in ("views", "reach", "likes", "comments", "shares", "saves")},
                     avg_watch_s=m.get("avg_watch_seconds"), skip_rate=m.get("reels_skip_rate"), watch_min=round(m["watch_time_seconds"] / 60, 1) if m.get("watch_time_seconds") else None)
    except Exception as e:
        out["error"] = str(e)[:300]
    print("instagram:", len(out["posts"]), "reels, with numbers:", sum(p.get("views") is not None for p in out["posts"]), out.get("error", ""))
    return out


snap = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "zernio": zernio(), "upload_post": upload_post(), "instagram": instagram()}
os.makedirs("state", exist_ok=True)
json.dump(snap, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(snap, ensure_ascii=False)[:1500])
