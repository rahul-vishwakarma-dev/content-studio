"""Big Head Tales: upload one finished film to the Big Head Tales YouTube channel through Buffer.

Reads productions/<film>/publish.json:
  {"video": "productions/<film>/upload.mp4", "title": "...", "description": "...",
   "privacy": "public", "due_at": "2026-12-16T13:30:00Z" (optional; omit = next free 13:30 UTC slot)}
Re-running after a post only prints its Buffer status (handy to get the YouTube link).
Writes productions/<film>/publish_result.json. If that file already says it was posted or scheduled,
it does nothing, so a re-run or a re-push never posts the same film twice.
"""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from kk import buffer, media_host, temp_host  # noqa: E402

CHANNEL = "Big Head Tales"
STOCK_DAYS = 6  # only Shorts due within this many days go into Buffer (free plan: max 10 queued posts)
# Buffer free plan: 1 YouTube post per channel per day, and its "day" is not UTC (17 Dec 2026 a post failed with
# "daily posting limit" 14.5 h after the one before). Posts at least 24 h apart always fall on different days in
# every time zone, so every post keeps that gap from every other Big Head Tales post, sent or scheduled.
MIN_GAP = datetime.timedelta(hours=24) - datetime.timedelta(minutes=1)
SLOT_H, SLOT_M = 13, 30  # 13:30 UTC = 7:00 PM IST (Rahul, 17 Dec: one Short a day at 7 PM)


def other_dues(film):
    """due_at of every other Big Head Tales post (publish branches), from publish_result.json or publish.json."""
    from channels.big_head_tales import render_next as rn
    rn.fetch("publish/big-head-tales/")
    out = []
    for b in rn.branches("publish/big-head-tales/"):
        if b == film: continue
        for f in ("publish_result.json", "publish.json"):
            try: d = json.loads(rn.sh(f"git show origin/publish/big-head-tales/{b}:productions/{b}/{f}", check=False)).get("due_at")
            except Exception: d = None
            if d:
                out.append(datetime.datetime.fromisoformat(d.replace("Z", "+00:00"))); break
    return out


def safe_due(film, due_at, now):
    """The time to post: due_at if it is ahead and 24 h clear of every other post, else the next 13:30 UTC (7 PM IST) slot that is."""
    others = other_dues(film)
    clear = lambda t: t >= now + datetime.timedelta(minutes=5) and all(abs(t - o) >= MIN_GAP for o in others)
    if due_at and clear(due_at): return due_at
    s = now.replace(hour=SLOT_H, minute=SLOT_M, second=0, microsecond=0)
    while not clear(s): s += datetime.timedelta(days=1)
    print(f"LIMIT GUARD: {due_at and due_at.isoformat()} is too close to another post or past, using {s.isoformat()}")
    return s


def main(film):
    d = os.path.join("productions", film)
    spec = json.load(open(os.path.join(d, "publish.json")))
    if spec.get("manual"):
        print("manual: this film is posted another way (see publish_cancelled.json), not sending it to Buffer"); return
    res_path = os.path.join(d, "publish_result.json")
    if os.path.exists(res_path):
        old = json.load(open(res_path))
        if old.get("result"):
            print("already done, not posting again:", old["result"])
            pid = old["result"].split("buffer-scheduled:")[-1]
            try: print("buffer status now:", buffer.post_status(pid))
            except Exception as e: print("status check failed:", e)
            return
    due = spec.get("due_at")
    now = dt_now = datetime.datetime.now(datetime.timezone.utc)
    if due and datetime.datetime.fromisoformat(due.replace("Z", "+00:00")) > now + datetime.timedelta(days=STOCK_DAYS):
        # stock: too far ahead for Buffer's 10-post queue; the daily "release stock" run schedules it later
        print(f"STOCKED: due {due} is more than {STOCK_DAYS} days away, kept on this branch for now")
        return
    buffer.channel_for("youtube", CHANNEL)  # fail early if the channel is not connected
    if spec.get("video_url") and temp_host._ok(spec["video_url"]):  # stored on Cloudflare R2 (r2.py)
        url = spec["video_url"]
    elif os.environ.get("MEDIA_REPO_TOKEN"):  # same stable host as Kabhi Socha (GitHub release in the public media repo)
        url = media_host.public_url({"id": "bht-" + film, "title": spec["title"]}, spec["video"])
    else:
        url = None
        if os.environ.get("BUNDLE_SOCIAL_API_KEY"):  # upload-only on bundle.social (no post, no quota), as Kabhi Socha does
            try:
                from kk import bundle
                up = bundle.upload(spec["video"], bundle.team_for("YOUTUBE", "Kabhi"))
                url = up.get("url") or up.get("publicUrl")
                if url and not temp_host._ok(url): url = None
            except Exception as ex:
                print("bundle host failed:", str(ex)[:200])
        url = url or temp_host.public_url(spec["video"])
    print("public copy:", url)
    due = spec.get("due_at")
    now = datetime.datetime.now(datetime.timezone.utc)
    due_at = datetime.datetime.fromisoformat(due.replace("Z", "+00:00")) if due else None
    # always schedule (not "share now"), so the Buffer post id is saved at once and can never be posted twice
    due_at = safe_due(film, due_at, now)
    if due_at > now + datetime.timedelta(days=STOCK_DAYS):
        print(f"STOCKED: next free slot {due_at.isoformat()} is more than {STOCK_DAYS} days away")
        spec["due_at"] = due_at.strftime("%Y-%m-%dT%H:%M:%SZ"); json.dump(spec, open(os.path.join(d, "publish.json"), "w"), indent=2)
        return
    result = buffer.publish_youtube(url, spec["title"], spec["description"], channel=CHANNEL,
                                    privacy=spec.get("privacy", "public"), due_at=due_at, wait=1500)
    print("result:", result)
    json.dump({"result": result, "due_at": due_at.isoformat(), "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               "title": spec["title"]}, open(res_path, "w"), indent=2)


if __name__ == "__main__":
    main(sys.argv[1])
