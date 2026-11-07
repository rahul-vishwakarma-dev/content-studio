"""Pull engagement (views, likes, comments, shares, saves) into state/insights.json.

Sources: Zernio analytics API (posts it published + externally synced posts) and
Upload-Post analytics. Read-only: costs no posting quota. Never fails the job.
"""
import datetime, json, os, urllib.parse, urllib.request

OUT = "state/insights.json"


def get(url, headers):
    req = urllib.request.Request(url, headers=headers | {"User-Agent": "kathakosh-bot", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def zernio():
    key = os.environ.get("ZERNIO_API_KEY")
    if not key: return {"error": "no key"}
    h = {"Authorization": f"Bearer {key}"}
    frm = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    out = {}
    try:
        out["posts"] = get(f"https://zernio.com/api/v1/analytics?source=all&limit=100&fromDate={frm}", h)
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
