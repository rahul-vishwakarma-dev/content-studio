"""Cancel the Katha Kosh posts that are still scheduled for an episode's slot (YouTube on Zernio, Instagram on Buffer) and mark the
episode as not posted there, so the next "Katha Kosh" run makes it again and schedules it for the same slot.
python tools/zernio_cancel.py <episode_id> [<episode_id> ...]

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
    rec["log"] = [l for l in rec.get("log", []) if not (l.get("scheduled") and l.get("platform") in gone)]
    rec["platforms"] = [x for x in rec.get("platforms", []) if x not in gone]
    if not rec["platforms"]: st.pop(ep["id"], None)   # untouched again, so stock and post runs treat it as new
    run.save_state(st)
    print(ep["id"], "still on:", rec["platforms"] or "nothing")


if __name__ == "__main__":
    for i in sys.argv[1:]: cancel(run.episodes()[i])
