"""Delete one video from a channel, only by hand and only when Rahul asked for it.

Usage: yt_delete.py <channel slug> <video id> <a part of its title>
Stops unless the video is on that channel and its title contains the given text. Prints what it deleted.
"""
import os, sys, urllib.parse, urllib.request

import yt_studio as yt

API = "https://www.googleapis.com/youtube/v3/videos?"


def main(slug, video, title):
    channel, secret = yt.CHANNELS[slug]
    auth = {"Authorization": f"Bearer {yt.access_token(os.environ[secret])}"}
    items = yt.call(API + urllib.parse.urlencode({"part": "snippet,statistics", "id": video}), headers=auth).get("items")
    if not items:
        raise SystemExit(f"{video}: no such video")
    s = items[0]["snippet"]
    print(f"{video} | {s['channelTitle']} | {s['title']} | {s['publishedAt']} | {items[0]['statistics'].get('viewCount')} views")
    if s["channelId"] != channel or not title.strip() or title not in s["title"]:
        raise SystemExit("Not deleted: the channel or the title does not match")
    urllib.request.urlopen(urllib.request.Request(API + urllib.parse.urlencode({"id": video}), headers=auth, method="DELETE"), timeout=60)
    print("Deleted")


if __name__ == "__main__":
    main(*sys.argv[1:4])
