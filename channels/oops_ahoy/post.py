"""Oops Ahoy: upload finished films from the bucket straight to YouTube with Google's free API, scheduled for their slot.

    python channels/oops_ahoy/post.py stash <film> <video.mp4> <thumbnail.jpg>   put a rendered film in the bucket (stock/oops-ahoy/<film>/)
    python channels/oops_ahoy/post.py run                                        hand every film due in the next DAYS days to YouTube, then check the past ones
    python channels/oops_ahoy/post.py plan                                       print what `run` would upload; uploads nothing

films.json is the queue:  {"oa_whistle": {"publish_at": "2026-12-25T15:00:00Z", "title": "...", "description": "...", "tags": ["..."]}}
posted.json is written by `run`:  {"oa_whistle": {"video": "<id>", "url": "...", "publish_at": "...", "at": "...", "checked": "public"}}
A film goes up private with publishAt, and YouTube makes it public at that time. A film is never uploaded twice, never without a
matching channel, and never after its slot has passed: a missed slot is an error, so give the film a new publish_at.
To move a film that is already on YouTube but not public yet, change its publish_at in films.json: the next `run` moves it there too.

Secrets: OA_YT_REFRESH_TOKEN (this channel's sign-in) and BHT_YT_CLIENT_ID / BHT_YT_CLIENT_SECRET (the one Google app of all channels).
"""
import datetime as dt, json, os, sys, tempfile, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
from studio import stock  # noqa: E402

SLUG = "oops-ahoy"   # in tools/yt_studio.py
STOCK = "oa"        # in studio/stock.py
DAYS = 3          # a few days ahead is enough, and a slot can still be changed until then
PER_RUN = 6       # YouTube also limits uploads per channel and day, more tightly for new channels
FILMS, POSTED = os.path.join(HERE, "films.json"), os.path.join(HERE, "posted.json")
VIDEOS = "https://www.googleapis.com/youtube/v3/videos?"
UTC = dt.timezone.utc


def load(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def when(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    if not t.tzinfo: raise ValueError(f"{s}: write the time in UTC, ending in Z")
    return t


def due(films, posted, now):
    """([films to upload, soonest first], [films whose slot has passed without an upload])"""
    todo = sorted((when(f["publish_at"]), name) for name, f in films.items() if name not in posted)
    soon = now + dt.timedelta(minutes=15)   # the upload itself takes a few minutes
    return ([n for t, n in todo if soon <= t <= now + dt.timedelta(days=DAYS)], [n for t, n in todo if t < soon])


def moved(films, posted, now):
    """Films on YouTube, not public yet, that have another slot in the queue now."""
    return [n for n, r in posted.items() if n in films and films[n]["publish_at"] != r["publish_at"] and when(r["publish_at"]) > now + dt.timedelta(minutes=2)]


def body(f):
    return {"snippet": {"title": f["title"][:100], "description": f.get("description", "")[:4900], "tags": f.get("tags", [])[:15],
                        "categoryId": "24", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": "private", "publishAt": f["publish_at"], "selfDeclaredMadeForKids": False}}


def sign_in():
    import yt_studio as yt
    channel, secret = yt.CHANNELS[SLUG]
    token = yt.access_token(os.environ[secret])
    mine = yt.call("https://www.googleapis.com/youtube/v3/channels?part=id&mine=true", headers={"Authorization": f"Bearer {token}"}).get("items") or [{}]
    if mine[0].get("id") != channel: raise SystemExit(f"this sign-in belongs to another channel ({mine[0].get('id')}): nothing uploaded")
    return token


def download(name, m, folder):
    paths = {}
    for short in ("video.mp4", "thumbnail.jpg"):
        paths[short] = os.path.join(folder, short)
        req = urllib.request.Request(stock.url(STOCK, name, short, m), headers={"User-Agent": "Mozilla/5.0 (content-studio)"})
        with urllib.request.urlopen(req, timeout=300) as r, open(paths[short], "wb") as f:
            while b := r.read(1 << 20): f.write(b)
        if os.path.getsize(paths[short]) != m["files"][short]: raise RuntimeError(f"{name}: {short} did not download completely")
    return paths


def upload(yt, name, f, m):
    from googleapiclient.http import MediaFileUpload
    with tempfile.TemporaryDirectory() as folder:
        p = download(name, m, folder)
        req = yt.videos().insert(part="snippet,status", body=body(f), media_body=MediaFileUpload(p["video.mp4"], mimetype="video/mp4", chunksize=8 << 20, resumable=True))
        done = None
        while done is None: _, done = req.next_chunk()
        rec = {"video": done["id"], "url": f"https://www.youtube.com/shorts/{done['id']}", "publish_at": f["publish_at"],
               "at": dt.datetime.now(UTC).isoformat(timespec="seconds")}
        try: yt.thumbnails().set(videoId=done["id"], media_body=MediaFileUpload(p["thumbnail.jpg"], mimetype="image/jpeg")).execute()
        except Exception as ex: rec["thumbnail"] = f"refused: {' '.join(str(ex).split())[:160]}"   # needs a phone-verified channel
    return rec


def run():
    films, posted, errors, now = load(FILMS), load(POSTED), [], dt.datetime.now(UTC)
    todo, missed = due(films, posted, now)
    errors += [f"{n}: its slot {films[n]['publish_at']} passed without an upload" for n in missed]
    past = [n for n, r in posted.items() if r.get("checked") != "public" and when(r["publish_at"]) + dt.timedelta(minutes=10) < now]
    move = moved(films, posted, now)
    if todo or past or move:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        yt = build("youtube", "v3", credentials=Credentials(sign_in()), cache_discovery=False)
        for n in move:   # first: the old time may be near
            try:
                st = {"privacyStatus": "private", "publishAt": films[n]["publish_at"], "selfDeclaredMadeForKids": False}
                got = yt.videos().update(part="status", body={"id": posted[n]["video"], "status": st}).execute()["status"]
                if when(got.get("publishAt", "2000-01-01T00:00:00Z")) != when(films[n]["publish_at"]): raise RuntimeError(f"YouTube answered {got}")
                posted[n]["publish_at"] = films[n]["publish_at"]; save(posted); print(f"{n}: moved to {films[n]['publish_at']}")
            except Exception as ex: errors.append(f"{n}: not moved to {films[n]['publish_at']}: {' '.join(str(ex).split())[:300]}")
        for n in past:
            items = yt.videos().list(part="status", id=posted[n]["video"]).execute().get("items", [])
            posted[n]["checked"] = items[0]["status"]["privacyStatus"] if items else "not found"
            if posted[n]["checked"] != "public": errors.append(f"{n}: should be public since {posted[n]['publish_at']} but is {posted[n]['checked']}")
        for n in todo[:PER_RUN]:
            try:
                m = stock.meta(STOCK, n)
                if not m: raise RuntimeError("not in the bucket yet")
                posted[n] = upload(yt, n, films[n], m)
                save(posted)   # straight away: a later error must not lose it
                print(f"{n}: {posted[n]['url']} goes public {films[n]['publish_at']}", posted[n].get("thumbnail", ""))
            except Exception as ex: errors.append(f"{n} ({films[n]['publish_at']}): {' '.join(str(ex).split())[:300]}")
        save(posted)
    else: print("nothing to upload or check")
    if errors: print(*(f"::error::{e}" for e in errors), sep="\n"); raise SystemExit(1)


def save(posted):
    with open(POSTED, "w", encoding="utf-8") as f: json.dump(posted, f, indent=1, ensure_ascii=False); f.write("\n")


def stash(name, video, thumb):
    stock.put(STOCK, name, "", {"video.mp4": video, "thumbnail.jpg": thumb}, title=load(FILMS).get(name, {}).get("title", ""))


def plan():
    films, posted = load(FILMS), load(POSTED); todo, missed = due(films, posted, dt.datetime.now(UTC))
    for n in todo: print("upload", films[n]["publish_at"], n, "|", films[n]["title"])
    for n in moved(films, posted, dt.datetime.now(UTC)): print("move", posted[n]["publish_at"], "->", films[n]["publish_at"], n)
    for n in missed: print("MISSED", films[n]["publish_at"], n)
    print(f"{len(films)} in the queue, {len(posted)} handed to YouTube")


if __name__ == "__main__":
    {"stash": stash, "run": run, "plan": plan}[sys.argv[1]](*sys.argv[2:])
