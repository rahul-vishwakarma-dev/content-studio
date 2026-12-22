"""Big Head Tales: upload one film straight to YouTube (@bigheadtalestv) with the YouTube Data API (free).

    python channels/big_head_tales/yt_direct.py <film> [publish_at_utc]
    python channels/big_head_tales/yt_direct.py verify        # (cron) check every scheduled direct upload whose time passed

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


def fetch(url, path):
    """R2's public URL refuses urllib's default User-Agent (HTTP 403), so send a normal one."""
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (big-head-tales uploader)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(path, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b: break
            f.write(b)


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
        fetch(src, path)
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


def upload_post_fallback(film, spec, path):
    """Post the film through Upload-Post (profile bigheadtales) when the direct upload stayed private."""
    from upload_post import UploadPostClient
    cl = UploadPostClient(api_key=os.environ["UPLOAD_POST_API_KEY"])
    tags = [t.lstrip("#") for t in spec.get("tags", [])] or ["history", "ancient history", "true story", "shorts"]
    res = cl.upload_video(path, title=spec["title"][:100], user=os.environ.get("BHT_UPLOAD_POST_USER", "bigheadtales"), platforms=["youtube"],
                          youtube_title=spec["title"][:100], youtube_description=spec.get("description", "")[:4900], tags=tags[:15],
                          privacyStatus="public", selfDeclaredMadeForKids=False, containsSyntheticMedia=True, categoryId="27")
    print("upload-post:", res)
    return res


def verify():
    """For each publish branch whose youtube_direct.json has a publish_at in the past: is the video public now?
    If not (audit lock), post it through Upload-Post instead, once. Results are written back to each branch."""
    import subprocess
    from googleapiclient.discovery import build
    now = datetime.datetime.now(datetime.timezone.utc)
    refs = subprocess.run(["git", "ls-remote", "origin", "refs/heads/publish/big-head-tales/*"], capture_output=True, text=True).stdout.split()
    yt = None
    for ref in refs[1::2]:
        film = ref.rsplit("/", 1)[1]; br = ref.replace("refs/heads/", "")
        subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", br], check=True)
        raw = subprocess.run(["git", "show", f"FETCH_HEAD:productions/{film}/youtube_direct.json"], capture_output=True, text=True)
        if raw.returncode: continue
        rec = json.loads(raw.stdout)
        if rec.get("verified") or not rec.get("publish_at"): continue
        if datetime.datetime.fromisoformat(rec["publish_at"].replace("Z", "+00:00")) > now: continue
        yt = yt or build("youtube", "v3", credentials=creds(), cache_discovery=False)
        vid = rec["result"].split(":", 1)[1]
        items = yt.videos().list(part="status", id=vid).execute().get("items", [])
        st = items[0]["status"] if items else {}
        rec["checked_at"] = now.isoformat(timespec="seconds"); rec["status_after"] = st
        if st.get("privacyStatus") == "public":
            rec["verified"] = "public"; print(f"{film}: public {rec['url']}")
        else:
            subprocess.run(["git", "worktree", "add", "-f", f"/tmp/wt_{film}", "FETCH_HEAD"], check=True)
            spec = json.load(open(f"/tmp/wt_{film}/productions/{film}/publish.json"))
            path = os.path.join(tempfile.mkdtemp(), f"{film}.mp4"); fetch(spec["video_url"], path)
            rec["fallback"] = upload_post_fallback(film, spec, path); rec["verified"] = "fallback-upload-post"
            print(f"{film}: NOT public ({st.get('privacyStatus')}): posted through Upload-Post instead")
        wt = f"/tmp/wt_{film}"
        if not os.path.exists(wt): subprocess.run(["git", "worktree", "add", "-f", wt, "FETCH_HEAD"], check=True)
        json.dump(rec, open(f"{wt}/productions/{film}/youtube_direct.json", "w"), indent=1, default=str)
        subprocess.run(f'cd {wt} && git add -A productions/{film} && git commit -qm "Big Head Tales: {film} 2 PM post checked [skip ci]" && git push -q origin HEAD:{br}', shell=True, check=True)


if __name__ == "__main__":
    if sys.argv[1] == "verify": verify()
    else: main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
