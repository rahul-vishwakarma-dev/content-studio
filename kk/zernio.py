"""Publish through Zernio (free plan: 2 accounts, unlimited posts). Docs: https://docs.zernio.com
Two channels can share the login (Katha Kosh and Kabhi Socha), so an account is always picked by platform AND name."""
import json, os, time, urllib.request, urllib.error

BASE = "https://zernio.com/api/v1"


def _req(method, path, body=None, key=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(BASE + path, data=data, method=method, headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "content-studio"})
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            txt = resp.read().decode() or "{}"
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None


def _account(platform, key, name="kath"):
    """name: part of the account's handle or display name, e.g. "kath" (Katha Kosh) or "kabhi"."""
    for a in _req("GET", "/accounts", key=key).get("accounts", []):
        if a.get("platform") == platform and name.lower() in f"{a.get('username')} {a.get('displayName')}".lower():
            return a["_id"]
    raise RuntimeError(f"Zernio: no connected {platform} account named '{name}'")


def has_account(platform, name, key=None):
    try:
        return bool(_account(platform, key or os.environ["ZERNIO_API_KEY"], name))
    except Exception as ex:
        print("  ", str(ex)[:160]); return False


def post_status(pid, key=None):
    """{"status": "sent"|"error"|other, "externalLink", "error"} in the same shape as kk.buffer.post_status."""
    r = _req("GET", f"/posts/{pid}", key=key or os.environ["ZERNIO_API_KEY"]); p = r.get("post", r)
    x = (p.get("platforms") or [{}])[0]; s = str(x.get("status") or p.get("status")).lower()
    return {"status": {"published": "sent", "failed": "error"}.get(s, s),
            "externalLink": (x.get("platformPostUrl") or "").replace("/watch?v=", "/shorts/") or None,
            "error": {"message": str(x.get("errorMessage") or x.get("error") or "")}}


def _upload(video_path, key, ctype="video/mp4"):
    size = os.path.getsize(video_path)
    p = _req("POST", "/media/presign", {"filename": os.path.basename(video_path), "contentType": ctype, "size": size}, key)
    with open(video_path, "rb") as f:
        r = urllib.request.Request(p["uploadUrl"], data=f.read(), method="PUT", headers={"Content-Type": ctype})
        urllib.request.urlopen(r, timeout=600).read()
    return p["publicUrl"]


def publish(ep, video_path, platform, caption, key=None, cover=None, scheduled_for=None, account="kath", category="24", extra_tags=("katha kosh", "hindi kahani")):
    """scheduled_for (aware datetime): Zernio publishes at that exact time; returns as soon as it is scheduled."""
    key = key or os.environ["ZERNIO_API_KEY"]
    acct = _account(platform, key, account)
    url = _upload(video_path, key)
    entry = {"platform": platform, "accountId": acct}
    item = {"type": "video", "url": url}
    body = {"content": caption, "mediaItems": [item], "platforms": [entry], "publishNow": True}
    cover_url = None
    if cover and os.path.exists(cover):
        try:
            cover_url = _upload(cover, key, "image/jpeg")
        except Exception as e:
            print("cover upload failed:", e)
    if platform == "instagram":
        # designed cover; without it Instagram uses frame 0 (was dark from the fade-in)
        entry["platformSpecificData"] = {"instagramThumbnail": cover_url} if cover_url else {"thumbOffset": 1500}
    elif cover_url:
        item["thumbnail"] = cover_url
    if platform == "youtube":
        entry["platformSpecificData"] = {"title": ep["yt_title"][:100], "visibility": "public", "categoryId": category, "madeForKids": False}
        tags, total = [], 0
        for t in [x.lstrip("#") for x in ep.get("tags", [])] + list(extra_tags):
            if total + len(t) + 1 > 480: break
            tags.append(t); total += len(t) + 1
        body["tags"] = tags
    if scheduled_for:
        body["publishNow"] = False; body["scheduledFor"] = scheduled_for.isoformat(); body["timezone"] = "Asia/Kolkata"
    res = _req("POST", "/posts", body, key)
    post = res.get("post", res)
    pid = post.get("_id")
    print("Zernio post:", pid, post.get("status"), "scheduled for " + post.get("scheduledFor", "?") if scheduled_for else "")
    if scheduled_for:
        if not pid or str(post.get("status", "")).lower() in ("failed", "error"):
            raise RuntimeError(f"Zernio schedule failed: {json.dumps(res)[:500]}")
        return post
    for _ in range(40):  # wait up to ~13 min for the platform result
        st = _req("GET", f"/posts/{pid}", key=key).get("post", {}) if pid else post
        statuses = [str(p.get("status", "")).lower() for p in st.get("platforms", [])] + [str(st.get("status", "")).lower()]
        print("  zernio status:", statuses)
        if any(s in ("failed", "error") for s in statuses):
            raise RuntimeError(f"Zernio publish failed: {json.dumps(st)[:800]}")
        if any(s in ("published", "success", "completed", "posted") for s in statuses):
            return st
        time.sleep(20)
    return post
