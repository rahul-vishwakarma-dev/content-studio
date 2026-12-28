"""Our own YouTube route (Google's free Data API): Katha Kosh, Kabhi Socha. Rahul, 25 Dec 2026: YouTube posts go through our own API, not Zernio.

A film for a later slot goes up private with publishAt, and YouTube itself makes it public at that time. The channel is checked before
every upload and the answer is read back after it, so a film can't land on another channel or stay private unnoticed.
Secrets: BHT_YT_CLIENT_ID / BHT_YT_CLIENT_SECRET (the one, audited, Google app of all channels) and the channel's own sign-in (CHANNELS in tools/yt_studio.py)."""
import datetime as dt, os, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
UTC = dt.timezone.utc
THUMB_MAX = 2 * 1024 * 1024   # YouTube's limit


def _when(s): return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def connect(slug):
    """The API client of a channel (its slug in tools/yt_studio.py). Stops when the sign-in belongs to another channel."""
    import yt_studio
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    channel, secret = yt_studio.CHANNELS[slug]
    yt = build("youtube", "v3", credentials=Credentials(yt_studio.access_token(os.environ[secret])), cache_discovery=False)
    mine = (yt.channels().list(part="id,snippet,contentDetails", mine=True).execute().get("items") or [{}])[0]
    if mine.get("id") != channel: raise RuntimeError(f"youtube: the sign-in {secret} belongs to another channel ({mine.get('id')}), nothing uploaded")
    print(f"  YouTube channel: {mine['snippet']['title']} ({channel})")
    return yt, mine["contentDetails"]["relatedPlaylists"]["uploads"]


def latest(yt, uploads, n=20):
    """The channel's newest videos, private and scheduled ones included."""
    ids = [i["contentDetails"]["videoId"] for i in yt.playlistItems().list(part="contentDetails", playlistId=uploads, maxResults=n).execute().get("items", [])]
    return yt.videos().list(part="snippet,status", id=",".join(ids)).execute().get("items", []) if ids else []


def _thumbnail(yt, vid, cover):
    """Best effort: a refused thumbnail never costs the slot."""
    from googleapiclient.http import MediaFileUpload
    try:
        if os.path.getsize(cover) > THUMB_MAX:
            from PIL import Image
            small = os.path.join(tempfile.mkdtemp(), "cover.jpg"); Image.open(cover).convert("RGB").save(small, quality=80); cover = small
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(cover, mimetype="image/jpeg")).execute(); print("  thumbnail set")
    except Exception as ex: print("::warning::youtube thumbnail refused:", " ".join(str(ex).split())[:200])


def upload(slug, title, description, video, cover=None, tags=(), publish_at=None, category="24", lang="hi"):
    """Uploads and returns {"id", "url", "publish_at"}. publish_at (aware datetime) = scheduled, None = public now.
    A video with the same title that is already among the channel's newest ones is kept and only gets the time: a run that broke off
    after the upload must not post the film twice."""
    from googleapiclient.http import MediaFileUpload
    yt, uploads = connect(slug); title = title[:100]; at = publish_at.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if publish_at else None
    status = {"privacyStatus": "private" if at else "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True, **({"publishAt": at} if at else {})}
    old = next((v for v in latest(yt, uploads) if v["snippet"]["title"].strip() == title.strip()), None)
    if old:
        vid = old["id"]; print(f"  already on YouTube ({vid}, {old['status']['privacyStatus']}), not uploading it again")
        if old["status"]["privacyStatus"] == "public": return {"id": vid, "url": f"https://www.youtube.com/shorts/{vid}", "publish_at": None}
        yt.videos().update(part="status", body={"id": vid, "status": status}).execute()
    else:
        out, total = [], 0
        for t in dict.fromkeys(x.lstrip("#") for x in tags):
            if total + len(t) + 3 > 480: break
            out.append(t); total += len(t) + 3
        body = {"snippet": {"title": title, "description": description[:4900], "tags": out, "categoryId": category, "defaultLanguage": lang, "defaultAudioLanguage": lang}, "status": status}
        req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(video, mimetype="video/mp4", chunksize=8 << 20, resumable=True)); done = None
        while done is None: _, done = req.next_chunk(num_retries=4)
        vid = done["id"]
    if cover and os.path.exists(cover): _thumbnail(yt, vid, cover)
    got = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]; url = f"https://www.youtube.com/shorts/{vid}"
    print(f"  YouTube: {url} | {got.get('uploadStatus')} | {got['privacyStatus']} | goes public: {got.get('publishAt', 'now' if got['privacyStatus'] == 'public' else 'never')}")
    if at and (got["privacyStatus"] != "private" or not got.get("publishAt") or _when(got["publishAt"]) != _when(at)): raise RuntimeError(f"youtube: {url} did not take the time {at}: {got}")
    if not at and got["privacyStatus"] != "public": raise RuntimeError(f"youtube: {url} is {got['privacyStatus']}, not public")
    return {"id": vid, "url": url, "publish_at": at}


def publish(ep, video, description, cover=None, publish_at=None):
    """A Katha Kosh film."""
    return upload("katha-kosh", ep["yt_title"], description, video, cover, [*ep.get("tags", []), "katha kosh", "hindi kahani"], publish_at)


def unschedule(slug, vid, mark=True):
    """Takes the time off a video that is not public yet. It stays on the channel, private; nothing is deleted.
    mark=True writes "[not used]" in its title, for a film that will be uploaded again. mark=False keeps the title, so the film can
    simply get a new time later (upload() finds it by its title)."""
    yt, _ = connect(slug); v = yt.videos().list(part="snippet,status", id=vid).execute()["items"][0]
    if v["status"]["privacyStatus"] == "public": raise RuntimeError(f"youtube: {vid} is already public, left as it is")
    body = {"id": vid, "status": {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    if mark:
        s = {k: v["snippet"][k] for k in ("description", "tags", "categoryId", "defaultLanguage", "defaultAudioLanguage") if k in v["snippet"]}
        body["snippet"] = {**s, "title": ("[not used] " + v["snippet"]["title"])[:100]}
    yt.videos().update(part="snippet,status" if mark else "status", body=body).execute()
    got = yt.videos().list(part="snippet,status", id=vid).execute()["items"][0]
    print(f"  YouTube: {vid} | {got['snippet']['title']} | {got['status']['privacyStatus']} | goes public: {got['status'].get('publishAt', 'never')}")
    if got["status"].get("publishAt") or got["status"]["privacyStatus"] != "private": raise RuntimeError(f"youtube: {vid} still has a time or is not private: {got['status']}")
