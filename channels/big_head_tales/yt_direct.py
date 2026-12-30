"""Big Head Tales: upload one film straight to YouTube (@bigheadtalestv) with the YouTube Data API (free).

    python channels/big_head_tales/yt_direct.py <film> [publish_at_utc]
    python channels/big_head_tales/yt_direct.py verify        # (cron) check every scheduled direct upload whose time passed
    python channels/big_head_tales/yt_direct.py auto          # (cron) fill the next 2 PM IST slot from the stock
    python channels/big_head_tales/yt_direct.py evening       # (cron) fill every empty 7 PM IST slot of the next days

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
    me = yt.channels().list(part="snippet,contentDetails", mine=True).execute()["items"][0]; ch = me["snippet"]["title"]
    print("channel:", ch)
    if "big head" not in ch.lower():
        raise SystemExit(f"refresh token belongs to '{ch}', not Big Head Tales: not uploading")
    status = {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}
    if publish_at:
        status.update(privacyStatus="private", publishAt=publish_at)
    tags = [t.lstrip("#") for t in spec.get("tags", [])] or ["history", "ancient history", "true story", "shorts"]
    body = {"snippet": {"title": spec["title"][:100], "description": spec.get("description", "")[:4900], "tags": tags[:15],
                        "categoryId": "27", "defaultLanguage": "en", "defaultAudioLanguage": "en"}, "status": status}
    from kk import youtube
    old = next((v for v in youtube.latest(yt, me["contentDetails"]["relatedPlaylists"]["uploads"]) if v["snippet"]["title"].strip() == spec["title"][:100].strip()), None)
    if old:   # a run that broke off after the upload must not post the film twice
        vid = old["id"]; print(f"already on YouTube ({vid}, {old['status']['privacyStatus']}), not uploading it again")
        if publish_at and old["status"]["privacyStatus"] == "private": yt.videos().update(part="status", body={"id": vid, "status": status}).execute()
    else:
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
    note = cancel_post.main(film, f"posted directly on YouTube ({url}, publish_at {publish_at or 'now'})")
    if note.get("delete_error"):
        raise SystemExit(f"{film}: is on YouTube ({url}) but its Buffer post could not be deleted, delete it by hand or it goes out twice: {note['delete_error']}")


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


SLOT_UTC = (8, 30)   # 2:00 PM IST


def _publish_refs():
    import subprocess
    subprocess.run(["git", "fetch", "-q", "origin", "+refs/heads/publish/big-head-tales/*:refs/remotes/origin/publish/big-head-tales/*"], check=True)
    out = subprocess.run(["git", "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/publish/big-head-tales"],
                         capture_output=True, text=True).stdout.split()
    return [(r.rsplit("/", 1)[1], r) for r in out]


def _show(ref, path):
    import subprocess
    r = subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def pick(refs, slot):
    """The film for a 2 PM slot: one already given this slot, else the stocked film whose evening slot is FURTHEST
    away (so the near evening posts stay as they are, and the next rendered film fills the gap at the end).
    Films already queued in Buffer are taken only if nothing is stocked; yt_direct then deletes their Buffer post."""
    stocked, queued = [], []
    for film, ref in refs:
        yd = _show(ref, f"productions/{film}/youtube_direct.json")
        if yd:
            if yd.get("publish_at") == slot: return None, f"{film} already has this slot ({yd.get('url')})"
            continue
        spec = _show(ref, f"productions/{film}/publish.json") or {}
        if spec.get("manual") or not spec.get("video_url") or not spec.get("due_at"): continue
        due = datetime.datetime.fromisoformat(spec["due_at"].replace("Z", "+00:00"))
        res = _show(ref, f"productions/{film}/publish_result.json")
        if res and res.get("result"):
            rdue = datetime.datetime.fromisoformat(res["due_at"].replace("Z", "+00:00"))
            if rdue > datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=3) and "buffer-scheduled:" in res["result"]:
                queued.append((rdue, film, ref))
        else:
            stocked.append((due, film, ref))
    for pool in (stocked, queued):
        if pool:
            due, film, ref = max(pool)
            return (film, ref), f"{film} (was due {due.isoformat()} in the evening queue)"
    return None, "NO FILM IN STOCK for this slot"


def auto():
    """Make sure the next 2 PM IST slot has a film scheduled straight on YouTube."""
    now = datetime.datetime.now(datetime.timezone.utc)
    t = now.replace(hour=SLOT_UTC[0], minute=SLOT_UTC[1], second=0, microsecond=0)
    if t < now + datetime.timedelta(hours=1): t += datetime.timedelta(days=1)
    slot = t.strftime("%Y-%m-%dT%H:%M:%SZ")
    choice, why = pick(_publish_refs(), slot)
    print(f"2 PM slot {slot}: {why}")
    if not choice:
        if why.startswith("NO FILM"): raise SystemExit(why)
        return
    send(*choice, slot)


def send(film, ref, slot):
    """Upload a stocked film for a slot and save the result on its publish branch."""
    import subprocess
    wt = f"/tmp/auto_{film}"
    subprocess.run(["git", "worktree", "add", "-f", "--detach", wt, ref], check=True)
    cwd = os.getcwd(); os.chdir(wt)
    try:
        main(film, slot)
    finally:
        os.chdir(cwd)
        subprocess.run(f'cd {wt} && git add -A productions/{film} && (git diff --cached --quiet || git commit -qm "Big Head Tales: {film} scheduled for {slot} [skip ci]") '
                       f'&& git push -q origin HEAD:refs/heads/publish/big-head-tales/{film}', shell=True, check=True)


EVENING_UTC = (13, 30)   # 7:00 PM IST
EVENINGS = 6             # how many evenings ahead are handed to YouTube


def pick_evening(films, day):
    """The film for an evening: the one planned for that day (in Buffer or stocked), else the stocked film planned furthest away.
    films = [(due, film, ref, in_buffer)]. A film Buffer holds for another day stays on its day."""
    own = [f for f in films if f[0].date() == day]
    return min(own) if own else max((f for f in films if not f[3]), default=None)


def evening():
    """Fill every empty 7 PM IST slot of the next days straight on YouTube (Buffer refuses new YouTube posts since 28 Dec 2026)."""
    now = datetime.datetime.now(datetime.timezone.utc); day0 = now.replace(hour=EVENING_UTC[0], minute=EVENING_UTC[1], second=0, microsecond=0)
    when = lambda s: datetime.datetime.fromisoformat(s.replace("Z", "+00:00")); films, taken = [], set()
    for film, ref in _publish_refs():
        read = lambda name: _show(ref, f"productions/{film}/{name}") or {}
        yd, res, spec = read("youtube_direct.json"), read("publish_result.json"), read("publish.json")
        if yd:
            if yd.get("publish_at") and when(yd["publish_at"]).hour >= 12: taken.add(when(yd["publish_at"]).date())
        elif res.get("result"):
            if when(res["due_at"]) > now: films.append((when(res["due_at"]), film, ref, True))
        elif spec.get("due_at") and spec.get("video_url") and not spec.get("manual"): films.append((when(spec["due_at"]), film, ref, False))
    empty = []
    for t in (day0 + datetime.timedelta(days=n) for n in range(EVENINGS)):
        slot = t.strftime("%Y-%m-%dT%H:%M:%SZ")
        if t.date() in taken: print(f"evening {slot}: already on YouTube"); continue
        if t < now + datetime.timedelta(hours=1): continue
        f = pick_evening(films, t.date())
        if not f: print(f"evening {slot}: NO FILM IN STOCK"); empty.append(t); continue
        films.remove(f); print(f"evening {slot}: {f[1]} (was due {f[0].isoformat()}{', in Buffer' if f[3] else ''})"); send(f[1], f[2], slot)
    if empty and empty[0] < now + datetime.timedelta(days=2): raise SystemExit("no film for the evening of " + empty[0].strftime("%d %b"))


if __name__ == "__main__":
    if sys.argv[1] == "verify": verify()
    elif sys.argv[1] == "auto": auto()
    elif sys.argv[1] == "evening": evening()
    else: main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
