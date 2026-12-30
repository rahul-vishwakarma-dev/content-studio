"""Live posting status of every channel, read from the services that publish (YouTube itself, Buffer, Zernio, bundle.social), not from our files.

  python tools/post_status.py [--days-back 3]

Prints what went out in the last days, what is scheduled, and what failed, in IST. Exit code 1 when a post failed in the last
24 hours, so the run turns red in Actions. Reads only; posts nothing."""
import datetime as dt, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
NOW = dt.datetime.now(IST)


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(IST) if s else None


def row(service, channel, t, status, title, note=""):
    return {"service": service, "channel": channel, "t": t, "status": status.lower(), "title": " ".join((title or "").split())[:60], "note": note}


def from_buffer():
    from kk import buffer
    q = """query($o: OrganizationId!, $c: [ChannelId!]) { posts(first: 50, input: {organizationId: $o, filter: {channelIds: $c},
      sort: [{field: dueAt, direction: desc}]}) { edges { node { id status dueAt externalLink text error { message } } } } }"""
    out = []
    for c in buffer.channels():
        name = f"{c.get('displayName') or c.get('name')} ({c['service']})"
        if c.get("isQueuePaused"): print(f"!! Buffer queue is paused for {name}")
        for e in buffer.gql(q, {"o": c["org"], "c": [c["id"]]})["posts"]["edges"]:
            n = e["node"]
            out.append(row("Buffer", name, when(n.get("dueAt")), n["status"], n.get("text"), (n.get("error") or {}).get("message") or n.get("externalLink") or ""))
    return out


def from_zernio():
    from kk.zernio import _req
    key, out = os.environ["ZERNIO_API_KEY"], []
    names = {}
    for a in _req("GET", "/accounts", key=key).get("accounts", []):
        names[a["_id"]] = "Kabhi Socha" if "kabhi" in f"{a.get('username')} {a.get('displayName')}".lower() else "Katha Kosh"
        print("Zernio account:", a.get("platform"), a.get("username") or a.get("displayName"), "active:", a.get("isActive"))
    for p in _req("GET", "/posts?limit=60", key=key).get("posts", []):
        for x in p.get("platforms", []):
            note = x.get("errorMessage") or x.get("error") or x.get("platformPostUrl") or ""
            acc = x.get("accountId"); acc = acc.get("_id") if isinstance(acc, dict) else acc
            out.append(row("Zernio", f"{names.get(acc, 'Katha Kosh')} ({x.get('platform')})", when(p.get("scheduledFor") or p.get("createdAt")),
                           str(x.get("status") or p.get("status")), p.get("content"), str(note)[:200]))
    return out


def from_youtube():
    """Our own uploads that still wait for their time, and any whose time passed without going public."""
    from kk import youtube
    out = []
    for slug, name, env in (("big-head-tales", "Big Head Tales", "BHT_YT_REFRESH_TOKEN"), ("katha-kosh", "Katha Kosh", "KK_YT_STATS_REFRESH_TOKEN"), ("kabhi-socha", "Kabhi Socha", "KS_YT_STATS_REFRESH_TOKEN")):
        if not os.environ.get(env): continue
        yt, uploads = youtube.connect(slug)
        for v in youtube.latest(yt, uploads):
            t = when(v["status"].get("publishAt"))
            if t: out.append(row("YouTube API", f"{name} (youtube)", t, "scheduled" if t > NOW - dt.timedelta(minutes=10) else "failed", v["snippet"]["title"], f"https://www.youtube.com/shorts/{v['id']}"))
    return out


def from_bundle():
    from kk import bundle
    u = bundle._req("GET", "/organization/usage/posts")
    print(f"bundle.social posts this month: {u.get('used')} of {u.get('limit')} used, {u.get('remaining')} left (resets on the 1st, UTC)")
    out = []
    for team, typ, user, disp in bundle.accounts():
        print("bundle.social account:", typ, disp or user)
        r = bundle._req("GET", f"/post/?teamId={team}&limit=20&orderBy=postDate&order=DESC")
        for p in r.get("items", []):
            out.append(row("bundle.social", f"{disp or user} ({str(typ).lower()})", when(p.get("postDate")), str(p.get("status")), p.get("title"),
                           json.dumps(p.get("errors") or p.get("error") or "")[:200]))
    return out


def main():
    back = float(sys.argv[sys.argv.index("--days-back") + 1]) if "--days-back" in sys.argv else 3
    rows, broken = [], False
    for name, env, fn in (("YouTube", "BHT_YT_CLIENT_ID", from_youtube), ("Buffer", "BUFFER_API_KEY", from_buffer), ("Zernio", "ZERNIO_API_KEY", from_zernio), ("bundle.social", "BUNDLE_SOCIAL_API_KEY", from_bundle)):
        if not os.environ.get(env): print(name, "key not set"); continue
        try: rows += fn()
        except Exception as ex:
            broken = True; print(f"::error::{name} could not be read: {str(ex)[:300]}")
    rows = sorted((r for r in rows if r["t"] and r["t"] > NOW - dt.timedelta(days=back)), key=lambda r: (r["channel"], r["t"]))
    print("\n| Channel | Time (IST) | Status | Service | Post | Link or error |\n|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['channel']} | {r['t']:%a %d %b %H:%M} | {r['status']} | {r['service']} | {r['title'].replace('|', '/')} | {r['note'].replace('|', '/')} |")
    bad = [r for r in rows if r["status"] in ("error", "failed") and r["t"] > NOW - dt.timedelta(days=1)]
    for r in bad: print(f"::error::{r['channel']} {r['t']:%d %b %H:%M}: {r['note'][:200]}")
    sys.exit(1 if bad or broken else 0)


if __name__ == "__main__":
    main()
