"""Keeps the R2 bucket light: a film leaves the bucket once it is confirmed live everywhere it was meant to go.

  python -m studio.bucket_clean [--dry-run]     all channels; run every 2 h by stock.yml

"Confirmed" is asked from the services that publish (Zernio, Buffer) and from YouTube, never assumed from our own files:
  Katha Kosh      YouTube, Instagram and Telegram (the ones its slot gets), each one published
  Kabhi Socha     YouTube
  Big Head Tales  YouTube
  Oops Ahoy       YouTube
A film that is waiting, scheduled, failed, cancelled, parked, made again after its post, or that cannot be checked stays, and the
report says why. Posting services fetch the file at post time, so removal also waits an hour after the post.

stock.put() calls free() before an upload that would pass the size limit (stock.LIMIT): the oldest published films go first,
and if that is not enough the upload stops with an error. Films that are not published are never removed to make room.

Needs the R2 settings plus BUFFER_API_KEY and ZERNIO_API_KEY; without a service's key its films simply stay."""
import datetime as dt, json, os, subprocess, sys, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from studio import stock  # noqa: E402

UTC = dt.timezone.utc
GRACE = dt.timedelta(hours=1)
KK_PLATFORMS = ("youtube", "instagram", "telegram")
SCHEDULED = ("zernio", "buffer")   # these only tell us later whether the post went out; the others answer at once


class Keep(Exception):
    """Why a film stays in the bucket."""


def when(s):
    t = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=UTC)


def is_public(link):
    """True when YouTube shows the video to everyone (private, scheduled and deleted videos are refused)."""
    try:
        with urllib.request.urlopen("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(link, safe=""), timeout=30) as r:
            return r.status == 200
    except Exception:
        return False


def sent(service, pid):
    from kk import buffer, zernio
    s = {"zernio": zernio, "buffer": buffer}[service].post_status(pid).get("status")
    if s != "sent": raise Keep(f"{service} says {s}")


_POSTS = {}


def posts(service, platform, channel):
    """[(time, status, text)] of a channel's latest posts on a service."""
    k = (service, platform, channel)
    if k in _POSTS: return _POSTS[k]
    from kk import buffer, zernio
    if service == "buffer":
        c = buffer.channel_info(platform, channel)
        q = """query($o: OrganizationId!, $c: [ChannelId!]) { posts(first: 50, input: {organizationId: $o, filter: {channelIds: $c},
          sort: [{field: dueAt, direction: desc}]}) { edges { node { status dueAt text } } } }"""
        nodes = [e["node"] for e in buffer.gql(q, {"o": c["org"], "c": [c["id"]]})["posts"]["edges"]]
        out = [(when(n["dueAt"]), n["status"], n.get("text") or "") for n in nodes if n.get("dueAt")]
    else:
        key = os.environ["ZERNIO_API_KEY"]; mine = zernio._account(platform, key, channel); out = []
        for p in zernio._req("GET", "/posts?limit=100", key=key).get("posts", []):
            for x in p.get("platforms", []):
                a = x.get("accountId"); a = a.get("_id") if isinstance(a, dict) else a
                t = p.get("scheduledFor") or p.get("createdAt")
                if a == mine and t:
                    s = str(x.get("status") or p.get("status")).lower()
                    out.append((when(t), {"published": "sent"}.get(s, s), p.get("content") or ""))
    _POSTS[k] = out
    return out


def sent_at(service, platform, channel, t):
    """For posts recorded without an id: the one post on that account at that time must be out."""
    try: listed = posts(service, platform, channel)
    except RuntimeError as ex:   # Instagram moved from Zernio to Buffer on 22 Dec 2026; Buffer also lists the reels Zernio posted
        if service != "zernio" or platform != "instagram" or "no connected" not in str(ex): raise
        listed = posts("buffer", platform, channel)
    near = [s for at, s, _ in listed if abs(at - t) < dt.timedelta(minutes=10)]
    if near != ["sent"]: raise Keep(f"{platform}: {service} says {', '.join(near) or 'nothing about this post'}")


# Each check returns the time of the film's last post, or raises Keep.
def katha_kosh(ep, m):
    import run
    e = run.episodes().get(ep); log = run.load_state().get(ep, {}).get("log", [])
    if not log: raise Keep("not posted yet" if e else "not in the queue")
    need = [p for p in KK_PLATFORMS if not e or run.slot_ok(e, p)]
    missing = [p for p in need if p not in {x["platform"] for x in log}]
    if missing: raise Keep("not on " + ", ".join(missing) + " yet")
    for x in log:
        if when(x["at"]) > dt.datetime.now(UTC): raise Keep("scheduled")
        if x["provider"] == "api" and x.get("id"):
            if not is_public(f"https://www.youtube.com/watch?v={x['id']}"): raise Keep("YouTube does not show it publicly")
            continue
        if x["provider"] not in SCHEDULED: continue
        if x.get("id"): sent(x["provider"], x["id"])
        else: sent_at(x["provider"], x["platform"], "kath", when(x["at"]))
    return max(when(x["at"]) for x in log)


def kabhi_socha(ep, m):
    d = os.path.join(ROOT, "kabhi-socha"); v = json.load(open(os.path.join(d, "state.json"), encoding="utf-8")).get(ep)
    if not v: raise Keep("not posted yet" if os.path.exists(os.path.join(d, "episodes", ep + ".json")) else "not in the queue")
    at = when(v.get("at") or v.get("slot") or v["posted_at"]); kind, _, pid = v["url"].partition("-scheduled:")
    if at > dt.datetime.now(UTC): raise Keep("scheduled")
    if pid and kind in SCHEDULED: sent(kind, pid)
    elif pid or not is_public(v["url"]): raise Keep("YouTube does not show it publicly")
    return max(at, when(v["posted_at"]))


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, text=True, capture_output=True, check=True).stdout


def big_head_tales(film, m):
    b = "publish/big-head-tales/"
    if "_bht" not in _POSTS:
        _git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{b}*:refs/remotes/origin/{b}*"); _POSTS["_bht"] = True
    def read(name):
        try: return json.loads(_git("show", f"origin/{b}{film}:productions/{film}/{name}"))
        except subprocess.CalledProcessError: return {}
    res, direct, spec = read("publish_result.json"), read("youtube_direct.json"), read("publish.json")
    if res.get("result"):
        kind, _, pid = res["result"].partition("-scheduled:"); at = when(res["due_at"])
        if at > dt.datetime.now(UTC): raise Keep("scheduled")
        if pid: sent(kind, pid)
        elif not is_public(res["result"]): raise Keep("YouTube does not show it publicly")
        return at
    if direct.get("url"):
        if not is_public(direct["url"]): raise Keep("YouTube does not show it publicly")
        return when(direct.get("publish_at") or direct["at"])
    if not spec: raise Keep("no publish branch")
    if not spec.get("manual"): raise Keep("not posted yet")
    # posted by hand or through Upload-Post: Buffer lists everything on the channel, so look for the same description
    same = [t for t, s, text in posts("buffer", "youtube", "Big Head Tales") if s == "sent" and text.strip() == spec["description"][:4900].strip()]
    if not same: raise Keep("posted another way, not found on the channel")
    return max(same)


def oops_ahoy(film, m):
    v = json.load(open(os.path.join(ROOT, "channels", "oops_ahoy", "posted.json"), encoding="utf-8")).get(film)
    if not v: raise Keep("not posted yet")
    if when(v["publish_at"]) > dt.datetime.now(UTC): raise Keep("scheduled")
    if not is_public(v["url"]): raise Keep("YouTube does not show it publicly")
    return when(v["publish_at"])


CHECKS = {"kk": katha_kosh, "ks": kabhi_socha, "bht": big_head_tales, "oa": oops_ahoy}


def sets(c):
    """{(channel, id): (meta, bytes)}: every complete stocked film, and Big Head Tales films from before the naming rule (bht/)."""
    objs = stock._objects(c, ""); out = {}
    for (ch, ep), m in stock.listing().items():
        dirs = (stock.prefix(ch, ep), stock.old_prefix(ch, ep))
        out[(ch, ep)] = (m, sum(n for k, n in objs if k.startswith(dirs)))
    for k, n in objs:
        if k.startswith("bht/") and k.count("/") == 2:
            i = ("bht", k.split("/")[1]); m, size = out.get(i, ({}, 0)); out[i] = (m, size + n)
    return out, sum(n for _, n in objs)


def published(items):
    """([(last post, channel, id, bytes)] oldest first, [(channel, id, why it stays)])"""
    gone, stay = [], []
    for (ch, ep), (m, size) in items.items():
        try:
            if ch not in CHECKS: raise Keep("unknown channel")
            at = CHECKS[ch](ep, m)
            if dt.datetime.now(UTC) - at < GRACE: raise Keep("just posted")
            if m.get("rendered_at") and when(m["rendered_at"]) > at: raise Keep("made again after its post")
            gone.append((at, ch, ep, size))
        except Keep as why: stay.append((ch, ep, str(why)))
        except Exception as ex: stay.append((ch, ep, f"could not be checked: {str(ex)[:120]}"))
    return sorted(gone), stay


def remove(c, ch, ep):
    stock.delete(ch, ep)
    if ch == "bht":
        for k, _ in stock._objects(c, f"bht/{ep}/"): c.delete_object(Bucket=stock.BUCKET, Key=k)


def free(need, spare=()):
    """Remove the oldest published films until `need` bytes are free. spare = (channel, id) being uploaded. Returns the bytes freed."""
    c = stock._client(); items, _ = sets(c); done = 0
    for at, ch, ep, size in published(items)[0]:
        if done >= need: break
        if (ch, ep) == tuple(spare): continue
        remove(c, ch, ep); done += size
        print(f"   bucket: removed {ep} ({size / 1e6:.0f} MB), live since {at:%d %b}")
    return done


def main():
    dry = "--dry-run" in sys.argv; c = stock._client(); items, used = sets(c); gone, stay = published(items); freed = 0
    print(f"| Channel | Episode | {'Would happen' if dry else 'Result'} |\n|---|---|---|")
    for at, ch, ep, size in gone:
        if not dry: remove(c, ch, ep)
        freed += size
        print(f"| {stock.CHANNELS[ch]} | {ep} | {'remove' if dry else 'removed'}, live since {at.astimezone(stock.IST):%d %b %H:%M} IST ({size / 1e6:.0f} MB) |")
    for ch, ep, why in sorted(stay): print(f"| {stock.CHANNELS.get(ch, ch)} | {ep} | stays: {why} |")
    left = used - (0 if dry else freed)
    print(f"\nBucket: {left / 1e9:.2f} GB of the {stock.LIMIT / 1e9:g} GB limit; {len(gone)} published films {'could be ' if dry else ''}removed ({freed / 1e6:.0f} MB), {len(stay)} stay.")
    if left > 0.8 * stock.LIMIT: print(f"::warning::The bucket is {left / stock.LIMIT:.0%} full with films that are not published yet")


if __name__ == "__main__":
    main()
