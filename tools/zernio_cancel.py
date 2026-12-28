"""Cancel the Katha Kosh posts that are still scheduled for an episode's slot (YouTube, Instagram on Buffer) and mark the
episode as not posted there, so the next "Katha Kosh" run makes it again and schedules it for the same slot.
python tools/zernio_cancel.py <episode_id> [<episode_id> ...]
python tools/zernio_cancel.py --to-youtube <episode_id> [...]     move a YouTube post from Zernio to our own YouTube access, same slot
python tools/zernio_cancel.py --youtube-off <episode_id> [...]    take only our own YouTube upload off its time (private, title kept); the rest still goes out

A video we uploaded ourselves is not deleted: it loses its time and stays private on the channel, marked "[not used]".

Only Katha Kosh's own accounts are touched (Kabhi Socha shares both logins and also posts at 7 PM), and nothing is cancelled in the
last hour before a slot."""
import datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import run
from kk import buffer, zernio

key = os.environ["ZERNIO_API_KEY"]
mine = {zernio._account("youtube", key, "kath")}
reels = buffer.channel_info("instagram", "kath")


def at_slot(when, slot):
    return bool(when) and abs((datetime.datetime.fromisoformat(when.replace("Z", "+00:00")) - slot).total_seconds()) < 120


def account(x):
    a = x.get("accountId"); return a.get("_id") if isinstance(a, dict) else a


def cancel(ep):
    slot = run.slot_dt(ep).astimezone(datetime.timezone.utc)
    if slot - datetime.datetime.now(datetime.timezone.utc) < datetime.timedelta(hours=1):
        sys.exit(f"{ep['id']}: its slot is less than an hour away or past, nothing cancelled")
    gone = []
    for p in zernio._req("GET", "/posts?status=scheduled&limit=100", key=key).get("posts", []):
        accounts = {account(x) for x in p.get("platforms", [])}
        if at_slot(p.get("scheduledFor"), slot) and accounts and accounts <= mine:
            zernio._req("DELETE", f"/posts/{p['_id']}", key=key)
            gone += [x.get("platform") for x in p["platforms"]]; print("cancelled on Zernio", p["_id"], p["scheduledFor"])
    q = """query($o: OrganizationId!, $c: [ChannelId!]) { posts(first: 50, input: {organizationId: $o, filter: {channelIds: $c},
      sort: [{field: dueAt, direction: desc}]}) { edges { node { id status dueAt } } } }"""
    for e in buffer.gql(q, {"o": reels["org"], "c": [reels["id"]]})["posts"]["edges"]:
        if e["node"]["status"] == "scheduled" and at_slot(e["node"].get("dueAt"), slot):
            buffer.delete_post(e["node"]["id"]); gone.append("instagram"); print("cancelled on Buffer", e["node"]["id"], e["node"]["dueAt"])
    st = run.load_state(); rec = st.get(ep["id"], {})
    for l in rec.get("log", []):
        if l.get("provider") == "api" and l.get("scheduled"):
            from kk import youtube
            youtube.unschedule("katha-kosh", l["id"]); gone.append("youtube"); print("time taken off on YouTube", l["id"])
    rec["log"] = [l for l in rec.get("log", []) if not (l.get("scheduled") and l.get("platform") in gone)]
    rec["platforms"] = [x for x in rec.get("platforms", []) if x not in gone]
    if not rec["platforms"]: st.pop(ep["id"], None)   # untouched again, so stock and post runs treat it as new
    run.save_state(st)
    print(ep["id"], "still on:", rec["platforms"] or "nothing")


def youtube_off(ep):
    """Only for a film run.slot_ok keeps off YouTube, or the next run would upload it there again. Instagram is read back, not touched."""
    if run.slot_ok(ep, "youtube"): sys.exit(f"{ep['id']}: YouTube still gets this film by the rules in run.py, nothing changed")
    from kk import youtube
    st = run.load_state(); rec = st.get(ep["id"], {})
    l = next((x for x in rec.get("log", []) if x.get("platform") == "youtube" and x.get("provider") == "api" and x.get("scheduled")), None)
    if not l: sys.exit(f"{ep['id']}: has no YouTube upload of ours with a time")
    youtube.unschedule("katha-kosh", l["id"], mark=False)
    rec["log"].remove(l); rec["platforms"] = [p for p in rec["platforms"] if p != "youtube"]; run.save_state(st)
    for x in rec["log"]:
        if x.get("provider") == "buffer": print("  Instagram on Buffer:", x["id"], buffer.post_status(x["id"]))
    print(ep["id"], "still on:", rec["platforms"] or "nothing")


def to_youtube(ep):
    """First our own upload with its time confirmed, only then Zernio's post goes, so the slot is never empty."""
    from kk import youtube
    from kk.publish import build_caption
    st = run.load_state(); slot = run.slot_dt(ep); l = next((x for x in st.get(ep["id"], {}).get("log", []) if x.get("platform") == "youtube"), None)
    if not l or l["provider"] != "zernio" or not l.get("scheduled"): sys.exit(f"{ep['id']}: has no YouTube post scheduled on Zernio")
    if slot - run.now_ist() < datetime.timedelta(minutes=45): sys.exit(f"{ep['id']}: less than 45 minutes to its slot, nothing changed")
    if zernio.post_status(l["id"], key)["status"] not in ("scheduled", "pending"): sys.exit(f"{ep['id']}: Zernio already took it on, nothing changed")
    run.enrich(ep); work = os.path.join(run.ROOT, "build", ep["id"]); out = os.path.join(work, "film.mp4")
    if not run.stock_fetch(ep, work, out, "eleven"): sys.exit(f"{ep['id']}: its film is not in the bucket, nothing changed")
    cap = build_caption(ep, os.environ.get("KK_HANDLE", "@KathaKosh"), plat="youtube") + " #shorts"   # as in run.py
    got = youtube.publish(ep, out, cap, cover=os.path.join(work, "cover_vertical.jpg"), publish_at=slot); old = l["id"]
    l.update(provider="api", id=got["id"]); run.save_state(st)
    zernio._req("DELETE", f"/posts/{old}", key=key)
    left = [p["_id"] for p in zernio._req("GET", "/posts?status=scheduled&limit=100", key=key).get("posts", [])
            if at_slot(p.get("scheduledFor"), slot) and mine & {account(x) for x in p.get("platforms", [])}]
    print("Zernio posts left for this slot:", left or "none")
    if left: sys.exit("::error::Zernio still holds a post for this slot")


if __name__ == "__main__":
    act = {"--to-youtube": to_youtube, "--youtube-off": youtube_off}.get((sys.argv[1:2] or [""])[0])
    for i in sys.argv[2 if act else 1:]: (act or cancel)(run.episodes()[i])
