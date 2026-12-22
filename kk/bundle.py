"""Publish through bundle.social (free: 20 posts/month, own approved Google app => public uploads)."""
import json, os, time, urllib.request, urllib.error
API = "https://api.bundle.social/api/v1"


def _req(method, path, body=None, raw=None, headers=None, url=None):
    h = {"x-api-key": os.environ["BUNDLE_SOCIAL_API_KEY"]} if url is None else {}
    h["User-Agent"] = "kabhi-socha-bot/1.0 (+github actions)"
    data = None
    if body is not None:
        data = json.dumps(body).encode(); h["content-type"] = "application/json"
    if raw is not None:
        data = raw
    h.update(headers or {})
    r = urllib.request.Request(url or API + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=300) as resp:
            t = resp.read().decode() or "{}"
            return json.loads(t) if t.strip().startswith(("{", "[")) else {}
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"bundle {method} {path or 'upload'} HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None


def accounts():
    """[(teamId, type, username, displayName)] for every connected account."""
    out = []
    for t in _req("GET", "/team/").get("items", []):
        for a in t.get("socialAccounts") or []:
            out.append((t["id"], a.get("type"), a.get("username"), a.get("displayName")))
    return out


def team_for(platform="YOUTUBE", name=None):
    for tid, typ, user, disp in accounts():
        if typ == platform and (not name or name.lower() in f"{user} {disp}".lower()):
            return tid
    raise RuntimeError(f"no {platform} account '{name or ''}' connected on bundle.social")


def upload(path, team, mime="video/mp4"):
    size = os.path.getsize(path)
    init = _req("POST", "/upload/init", {"teamId": team, "fileName": os.path.basename(path), "mimeType": mime, "fileSize": size})
    _req("PUT", None, raw=open(path, "rb").read(), headers={"content-type": mime}, url=init["url"])
    return _req("POST", "/upload/finalize", {"teamId": team, "path": init["path"]})


def post_status(pid):
    """{"status": "sent"|"error"|other, "externalLink", "error"} in the same shape as kk.buffer.post_status."""
    p = _req("GET", f"/post/{pid}"); vid = ((p.get("externalData") or {}).get("YOUTUBE") or {}).get("id")
    st = {"POSTED": "sent", "ERROR": "error"}.get(p.get("status"), str(p.get("status")).lower())
    return {"status": st, "externalLink": f"https://www.youtube.com/shorts/{vid}" if vid else None,
            "error": {"message": str(p.get("errors") or p.get("error") or "")}}


def publish_youtube(video, title, description, channel=None, privacy="PUBLIC", lang="hi", wait=900, cover=None, due_at=None):
    """due_at (aware datetime) -> bundle.social publishes it at that time; returns "bundle-scheduled:<post id>" right away."""
    team = team_for("YOUTUBE", channel)
    if due_at:   # a run that died after scheduling must not schedule the same Short again
        for p in _req("GET", f"/post/?teamId={team}&limit=20&orderBy=postDate&order=DESC").get("items", []):
            if p.get("title") == title[:100] and p.get("status") in ("SCHEDULED", "PROCESSING", "POSTED"):
                print("  bundle: this Short is already there:", p["id"], p.get("status")); return f"bundle-scheduled:{p['id']}"
    up = upload(video, team)["id"]
    thumb = None
    if cover:
        try: thumb = upload(cover, team, "image/jpeg").get("url")
        except Exception as e: print("  thumbnail upload failed:", e)
    post = _req("POST", "/post/", {
        "teamId": team, "title": title[:100], "postDate": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", due_at.utctimetuple() if due_at else time.gmtime()),
        "status": "SCHEDULED", "socialAccountTypes": ["YOUTUBE"],
        "data": {"YOUTUBE": {"type": "SHORT", "uploadIds": [up], "text": title[:100], "description": description[:4900],
                             "privacy": privacy, "madeForKids": False, **({"thumbnail": thumb} if thumb else {}), "containsSyntheticMedia": True,
                             "defaultLanguage": lang, "defaultAudioLanguage": lang}}})
    pid = post["id"]; t0 = time.time()
    if due_at:
        return f"bundle-scheduled:{pid}"
    while time.time() - t0 < wait:
        p = _req("GET", f"/post/{pid}")
        st = p.get("status")
        if st == "POSTED":
            ext = (p.get("externalData") or {}).get("YOUTUBE") or {}
            vid = ext.get("id")
            return f"https://www.youtube.com/shorts/{vid}" if vid else (ext.get("permalink") or pid)
        if st == "ERROR":
            raise RuntimeError(f"bundle post failed: {p.get('errors') or p.get('error')}")
        time.sleep(15)
    raise RuntimeError(f"bundle post {pid} still {st} after {wait}s")
