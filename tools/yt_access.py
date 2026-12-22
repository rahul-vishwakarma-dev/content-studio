"""What each channel's Google sign-in is allowed to do. Read-only: it never edits, uploads, deletes or comments.

For every channel in yt_studio.CHANNELS: does the sign-in work, is it the right channel, which permissions does it hold, and does
YouTube really answer each kind of request. Red when a sign-in fails, is another channel's, or lacks one of SCOPES.
"""
import datetime, os, urllib.parse

import yt_studio as yt

SCOPES = {   # permission: what it is for
    "youtube": "manage the channel",
    "youtube.force-ssl": "comments and captions",
    "youtube.upload": "upload videos",
    "youtube.readonly": "read the channel",
    "yt-analytics.readonly": "watch time and audience",
    "yt-analytics-monetary.readonly": "revenue",
}
DATA = "https://www.googleapis.com/youtube/v3/"
REPORTS = "https://youtubeanalytics.googleapis.com/v2/reports"


def check(slug, channel_id, refresh):
    """Prints the findings, returns what is wrong."""
    form = {"grant_type": "refresh_token", "refresh_token": refresh, "client_id": os.environ["BHT_YT_CLIENT_ID"],
            "client_secret": os.environ["BHT_YT_CLIENT_SECRET"]}
    d = yt.call("https://oauth2.googleapis.com/token", urllib.parse.urlencode(form).encode())
    held = {s.rsplit("/", 1)[-1] for s in d.get("scope", "").split()}
    auth = {"Authorization": f"Bearer {d['access_token']}"}

    def get(url, **q):
        return yt.call(f"{url}?{urllib.parse.urlencode(q)}", headers=auth)

    for scope, use in SCOPES.items():
        print(f"  {'yes' if scope in held else 'NO '} {scope} ({use})")
    missing = [s for s in SCOPES if s not in held]
    wrong = [f"{slug}: permission missing: {', '.join(missing)}"] if missing else []

    ch = (get(DATA + "channels", part="id,status,contentDetails", mine="true").get("items") or [{}])[0]
    if ch.get("id") != channel_id:
        return wrong + [f"{slug}: this sign-in belongs to another channel ({ch.get('id')})"]
    status = ch["status"]
    print(f"  right channel; privacy {status.get('privacyStatus')}, videos over 15 minutes: {status.get('longUploadsStatus')} (allowed = phone verified)")
    uploads = get(DATA + "playlistItems", part="contentDetails", playlistId=ch["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=1)
    video = uploads["items"][0]["contentDetails"]["videoId"] if uploads.get("items") else None

    days = {"ids": "channel==MINE", "startDate": "2026-11-01", "endDate": str(datetime.date.today())}
    probes = {
        "watch time": lambda: get(REPORTS, **days, metrics="views,estimatedMinutesWatched")["rows"],
        "revenue": lambda: get(REPORTS, **days, metrics="estimatedRevenue").get("rows"),
        "held comments": lambda: len(get(DATA + "commentThreads", part="id", allThreadsRelatedToChannelId=channel_id, moderationStatus="heldForReview")["items"]),
        "playlists": lambda: len(get(DATA + "playlists", part="id", mine="true")["items"]),
        "live streaming": lambda: len(get(DATA + "liveBroadcasts", part="id", mine="true")["items"]),
    }
    if video:
        probes["owner-only video details"] = lambda: get(DATA + "videos", part="processingDetails,status", id=video)["items"][0]["status"]["privacyStatus"]
        probes["captions"] = lambda: len(get(DATA + "captions", part="id", videoId=video)["items"])
    for name, probe in probes.items():
        try:
            print(f"  ok      {name}: {probe()}")
        except (RuntimeError, OSError, KeyError, IndexError) as e:
            print(f"  refused {name}: {' '.join(str(e).split())}")
    return wrong


def main():
    wrong = []
    for slug, (channel_id, secret) in yt.CHANNELS.items():
        print(slug)
        try:
            wrong += check(slug, channel_id, os.environ[secret])
        except (RuntimeError, OSError) as e:
            wrong.append(f"{slug}: {e}")
    if wrong:
        print(*(f"::error::{w}" for w in wrong), sep="\n"); raise SystemExit(1)


if __name__ == "__main__":
    main()
