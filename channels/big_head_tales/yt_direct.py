"""Big Head Tales: upload one film straight to YouTube (@bigheadtalestv) with the YouTube Data API (free).

    python channels/big_head_tales/yt_direct.py <film> [publish_at_utc]

Run on the film's publish/big-head-tales/<film> branch (needs productions/<film>/publish.json with video_url).
With publish_at (e.g. 2026-12-23T08:30:00Z) the video goes up private and YouTube makes it public at that time.
Then the film's Buffer post (if any) is deleted with cancel_post.main, so it is never posted twice.

Secrets: BHT_YT_REFRESH_TOKEN (the Big Head Tales channel's sign-in), YT_CLIENT_ID + YT_CLIENT_SECRET (the same
Google Cloud OAuth client as Katha Kosh; BHT_YT_CLIENT_ID / BHT_YT_CLIENT_SECRET win if set).
Google keeps uploads from an UNAUDITED API project locked to private. The script reads the status back and fails
loudly ("locked private") if YouTube kept it private, so a slot is never silently lost.
"""
import datetime, json, os, sys, tempfile, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)


def creds():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = Credentials(None, refresh_token=os.environ["BHT_YT_REFRESH_TOKEN"],
                    client_id=os.environ.get("BHT_YT_CLIENT_ID") or os.environ["YT_CLIENT_ID"],
                    client_secret=os.environ.get("BHT_YT_CLIENT_SECRET") or os.environ["YT_CLIENT_SECRET"],
                    token_uri="https://oauth2.googleapis.com/token")
    c.refresh(Request())
    return c


def main(film, publish_at=None):
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    d = os.path.join("productions", film)
    spec = json.load(open(os.path.join(d, "publish.json")))
    src = spec.get("video_url") or spec["video"]
    path = src
    if src.startswith("http"):
        path = os.path.join(tempfile.mkdtemp(), f"{film}.mp4")
        urllib.request.urlretrieve(src, path)
    yt = build("youtube", "v3", credentials=creds(), cache_discovery=False)
    ch = yt.channels().list(part="snippet", mine=True).execute()["items"][0]["snippet"]["title"]
    print("channel:", ch)
    if "big head" not in ch.lower():
        raise SystemExit(f"refresh token belongs to '{ch}', not Big Head Tales: not uploading")
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    tags = [t.lstrip("#") for t in spec.get("tags", [])] or ["history", "ancient history", "true story", "shorts"]
    body = {"snippet": {"title": spec["title"][:100], "description": spec.get("description", "")[:4900], "tags": tags[:15],
                        "categoryId": "27", "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": status}
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(path, mimetype="video/mp4", chunksize=8 << 20, resumable=True))
    resp = None
    while resp is None:
        st, resp = req.next_chunk()
        if st: print(f"  upload {int(st.progress() * 100)}%")
    vid = resp["id"]
    got = yt.videos().list(part="status", id=vid).execute()["items"][0]["status"]
    url = f"https://www.youtube.com/shorts/{vid}"
    print("YouTube:", url, json.dumps(got))
    locked = got.get("privacyStatus") == "private" and not got.get("publishAt")
    out = {"result": f"youtube-direct:{vid}", "url": url, "status": got, "publish_at": publish_at,
           "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    json.dump(out, open(os.path.join(d, "youtube_direct.json"), "w"), indent=1)
    if locked:
        raise SystemExit("YouTube kept the video LOCKED PRIVATE: the API project is not audited yet. Post this slot another way.")
    import cancel_post
    cancel_post.main(film, f"posted directly on YouTube ({url}, publish_at {publish_at or 'now'})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
