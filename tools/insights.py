"""Pull engagement (views, likes, comments, shares, saves) into state/insights.json.

Sources: Zernio analytics API (posts it published + externally synced posts) and
Upload-Post analytics. Read-only: costs no posting quota. Never fails the job.
"""
import datetime, json, os, urllib.parse, urllib.request

OUT = "state/insights.json"
FROM_DAYS = 365   # every post of the channel, so old ones keep their daily row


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
        for p in first.get("posts") or []:   # expiring image links: big, and useless a day later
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


snap = {"at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "zernio": zernio(), "upload_post": upload_post()}
os.makedirs("state", exist_ok=True)
json.dump(snap, open(OUT, "w"), ensure_ascii=False, indent=1)
print(json.dumps(snap, ensure_ascii=False)[:1500])
