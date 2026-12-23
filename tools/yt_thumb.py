"""Put the designed tall thumbnail on Katha Kosh Shorts that are already live. Changes nothing else on the video.

Usage: yt_thumb.py <folder for the check pictures> <episode id>=<video id> [...]
Needs <folder>/<episode id>/thumb.jpg (storybook2d render.mjs --thumb). Stops unless the video is on the channel and carries the
episode's title. YouTube cuts a Short's thumbnail to the 9:16 middle, so only a 9:16 picture is accepted here.
Saves what YouTube serves afterwards as <folder>/<episode id>/youtube_<size>.jpg.
"""
import json, os, sys, time, urllib.parse, urllib.request

from PIL import Image

import yt_studio as yt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://www.googleapis.com/youtube/v3/videos?"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/thumbnails/set?"
MAX_BYTES = 2 * 1024 * 1024


def snippet(video, auth):
    items = yt.call(API + urllib.parse.urlencode({"part": "snippet", "id": video}), headers=auth).get("items")
    if not items:
        raise SystemExit(f"{video}: no such video")
    return items[0]["snippet"]


def replace(folder, episode, video, channel, auth):
    title = json.load(open(os.path.join(ROOT, "episodes", episode + ".json"), encoding="utf-8"))["yt_title"][:100]
    s = snippet(video, auth)
    if s["channelId"] != channel or s["title"].strip() != title.strip():
        raise SystemExit(f"{video}: not changed, the channel or the title does not match ({s['channelTitle']} | {s['title']})")
    path = os.path.join(folder, episode, "thumb.jpg")
    w, h = Image.open(path).size
    if w * 16 != h * 9 or os.path.getsize(path) > MAX_BYTES:
        raise SystemExit(f"{path}: {w}x{h}, {os.path.getsize(path)} bytes; it must be 9:16 and at most 2 MB")
    print(f"{video} | {title}\n  before: {sorted(s['thumbnails'])}")
    with open(path, "rb") as f:
        yt.call(UPLOAD + urllib.parse.urlencode({"videoId": video, "uploadType": "media"}), f.read(), {**auth, "Content-Type": "image/jpeg"})
    time.sleep(20)   # YouTube makes its own sizes from the upload
    for size, t in snippet(video, auth)["thumbnails"].items():
        print(f"  now: {size} {t.get('width')}x{t.get('height')} {t['url']}")
        if size in ("shortsAspectRatio", "maxres", "high"):
            urllib.request.urlretrieve(t["url"], os.path.join(folder, episode, f"youtube_{size}.jpg"))


def main(folder, *pairs):
    channel, secret = yt.CHANNELS["katha-kosh"]
    auth = {"Authorization": f"Bearer {yt.access_token(os.environ[secret])}"}
    for pair in pairs:
        episode, video = pair.split("=", 1)
        replace(folder, episode, video, channel, auth)


if __name__ == "__main__":
    main(*sys.argv[1:])
