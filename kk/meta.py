"""Free Instagram Reels publishing with Meta's official Instagram API (Facebook Login flow).

Secrets: META_ACCESS_TOKEN (Page access token), META_IG_USER_ID (Instagram business/creator id).
Get both once with tools/meta_token.py. Limit: 100 API posts per 24 h.
Uploads the local MP4 directly (resumable upload), no public URL needed.
"""
import json, os, time, urllib.parse, urllib.request

VER = os.environ.get("META_GRAPH_VERSION", "v24.0")
# Instagram-Login tokens (start with "IG") use graph.instagram.com; Facebook-Login Page tokens use graph.facebook.com
_IG_LOGIN = os.environ.get("META_ACCESS_TOKEN", "").startswith("IG")
GRAPH = f"https://graph.instagram.com/{VER}" if _IG_LOGIN else f"https://graph.facebook.com/{VER}"


def _call(method, url, params=None, data=None, headers=None):
    if params:
        url += ("&" if "?" in url else "?") + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"Meta API {e.code}: {e.read().decode()[:600]}")


def publish(ep, video_path, caption):
    token = os.environ["META_ACCESS_TOKEN"]
    ig = os.environ.get("META_IG_USER_ID") or _call("GET", f"{GRAPH}/me", {"fields": "user_id", "access_token": token}).get("user_id")
    c = _call("POST", f"{GRAPH}/{ig}/media", {
        "media_type": "REELS", "upload_type": "resumable", "caption": caption[:2200],
        "share_to_feed": "true", "thumb_offset": "1500", "access_token": token})
    cid = c["id"]
    size = os.path.getsize(video_path)
    with open(video_path, "rb") as f:
        up = _call("POST", c.get("uri") or f"https://rupload.facebook.com/ig-api-upload/{VER}/{cid}", data=f.read(),
                   headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)})
    print("  meta upload:", up)
    for _ in range(60):
        st = _call("GET", f"{GRAPH}/{cid}", {"fields": "status_code,status", "access_token": token})
        code = st.get("status_code")
        print("  meta status:", code)
        if code == "FINISHED":
            break
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Meta processing failed: {st}")
        time.sleep(10)
    else:
        raise TimeoutError("Meta processing took too long")
    pub = _call("POST", f"{GRAPH}/{ig}/media_publish", {"creation_id": cid, "access_token": token})
    mid = pub.get("id")
    link = _call("GET", f"{GRAPH}/{mid}", {"fields": "permalink", "access_token": token}).get("permalink") if mid else None
    print("Instagram (Meta):", link or mid)
    return {"id": mid, "url": link}
