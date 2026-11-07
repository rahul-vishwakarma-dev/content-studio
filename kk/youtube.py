"""Direct YouTube Data API upload (free).

Needs three repo secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN
(get them once with `python tools/yt_auth.py`).

Note: Google locks uploads from *unaudited* API projects to private. Until the
project passes YouTube's (free) API compliance audit, keep "api" out of KK_YT_PROVIDERS
or set KK_YT_PRIVACY=private for testing.
"""
import os


def _tags(ep, limit=480):
    out, total = [], 0
    for t in ep.get("tags", []) + ["katha kosh", "hindi kahani", "ramayan katha"]:
        t = t.lstrip("#")
        if total + len(t) + 1 > limit:
            break
        out.append(t); total += len(t) + 1
    return out


def upload(ep, video_path, description):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials(
        None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        token_uri="https://oauth2.googleapis.com/token",
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    body = {
        "snippet": {
            "title": ep["yt_title"][:100],
            "description": description[:4900],
            "tags": _tags(ep),
            "categoryId": "24",
            "defaultLanguage": "hi",
            "defaultAudioLanguage": "hi",
        },
        "status": {
            "privacyStatus": os.environ.get("KK_YT_PRIVACY", "public"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": True,
        },
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(video_path, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        status, resp = req.next_chunk()
        if status:
            print(f"  youtube upload {int(status.progress() * 100)}%")
    vid = resp["id"]
    print("YouTube:", f"https://youtube.com/shorts/{vid}")
    return {"youtube_id": vid, "url": f"https://youtube.com/shorts/{vid}"}
