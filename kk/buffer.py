"""Publish through Buffer's GraphQL API (free plan: 3 channels, 10 queued posts per channel, no monthly post cap).
Buffer has no upload endpoint: the video must be at a public, stable URL (we use kk.media_host)."""
import json, os, time, urllib.request, urllib.error

API = "https://api.buffer.com"
TRANSIENT = ("timeout", "timed out", "aborted", "temporarily", "try again", "connection", "reset by peer", "remote end closed",
             "http 429", "http 500", "http 502", "http 503", "http 504", "internal server error", "bad gateway", "service unavailable")


def transient(ex):
    """Network blips and Buffer-side timeouts: worth retrying. Quota/validation errors are not."""
    m = str(ex).lower()
    return isinstance(ex, (TimeoutError, OSError)) or any(t in m for t in TRANSIENT)


def gql(query, variables=None, retries=3):
    """Read-only queries retry on network blips; mutations never do here (createPost is retried by publish_youtube
    after checking that Buffer didn't create it anyway)."""
    if query.lstrip().startswith("mutation"): retries = 1
    for attempt in range(1, retries + 1):
        r = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables or {}}).encode(), method="POST",
                                   headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json",
                                            "User-Agent": "kabhi-socha-bot/1.0"})
        try:
            try:
                with urllib.request.urlopen(r, timeout=120) as resp:
                    d = json.loads(resp.read().decode())
            except urllib.error.HTTPError as e:
                raise RuntimeError(f"buffer HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None
            if d.get("errors"):
                raise RuntimeError(f"buffer: {json.dumps(d['errors'])[:400]}")
            return d["data"]
        except Exception as ex:
            if attempt >= retries or not transient(ex):
                raise
            print(f"   buffer busy ({str(ex)[:100]}), retry {attempt}/{retries - 1} in {20 * attempt}s")
            time.sleep(20 * attempt)


def channels():
    out = []
    for org in gql("query { account { organizations { id name } } }")["account"]["organizations"]:
        for c in gql("query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name displayName service isQueuePaused } }", {"o": org["id"]})["channels"]:
            out.append({**c, "org": org["id"]})
    return out


def channel_info(service="youtube", name=None):
    for c in channels():
        if c["service"] == service and (not name or name.lower() in f"{c.get('name')} {c.get('displayName')}".lower()):
            return c
    raise RuntimeError(f"no {service} channel '{name or ''}' connected on Buffer")


def channel_for(service="youtube", name=None):
    return channel_info(service, name)["id"]


def find_post(ch, text):
    """A post on this channel with exactly this text that hasn't failed, or None. Used before every createPost, because
    Buffer can create the post and still answer with a timeout; posting again would put the Short on YouTube twice."""
    q = """query($o: OrganizationId!, $c: [ChannelId!]) { posts(first: 50, input: {organizationId: $o, filter: {channelIds: $c}}) {
      edges { node { id status dueAt externalLink text } } } }"""
    for e in gql(q, {"o": ch["org"], "c": [ch["id"]]})["posts"]["edges"]:
        n = e["node"]
        if (n.get("text") or "").strip() == text.strip() and n.get("status") != "error":
            return n
    return None


def publish_youtube(video_url, title, description, channel=None, wait=900, privacy="public", due_at=None):
    """due_at (aware datetime) -> Buffer publishes it at that exact time; returns "buffer-scheduled:<post id>" right away."""
    ch = channel_info("youtube", channel); cid = ch["id"]
    q = """mutation($in: CreatePostInput!) { createPost(input: $in) {
      ... on PostActionSuccess { post { id status } }
      ... on MutationError { message } } }"""
    inp = {"text": description[:4900], "channelId": cid, "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"video": {"url": video_url}}],
           "metadata": {"youtube": {"title": title[:100], "categoryId": "27", "privacy": privacy, "madeForKids": False,
                                    "isAiGenerated": True, "notifySubscribers": True}}}
    if due_at:
        inp["mode"] = "customScheduled"; inp["dueAt"] = due_at.astimezone(__import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z")
    def existing():
        try:
            return find_post(ch, inp["text"])
        except Exception as ex:   # can't tell: don't risk a duplicate
            raise RuntimeError(f"buffer: couldn't check for an earlier copy of this post ({str(ex)[:160]})") from None

    pid = st = None
    for attempt in range(1, 4):
        old = existing()
        if old:
            print(f"   buffer: this Short is already on Buffer ({old['id']}, {old.get('status')}), not posting it again")
            pid, st = old["id"], old.get("status"); break
        try:
            res = gql(q, {"in": inp}, retries=1)["createPost"]
        except Exception as ex:
            if attempt >= 3 or not transient(ex):
                raise
            print(f"   buffer createPost: {str(ex)[:120]} -> checking and retrying in {60 * attempt}s")
            time.sleep(60 * attempt); continue
        if "post" not in res:
            raise RuntimeError(f"buffer createPost: {res.get('message')}")
        pid, st = res["post"]["id"], res["post"]["status"]; break
    t0 = time.time()
    if due_at:
        return f"buffer-scheduled:{pid}"
    while time.time() - t0 < wait:
        p = gql("query($id: PostId!) { post(input: {id: $id}) { status externalLink error { message } } }", {"id": pid})["post"]
        st = p["status"]
        if st == "sent":
            link = p.get("externalLink") or pid
            return link.replace("/watch?v=", "/shorts/") if "youtube.com/watch" in link else link
        if st == "error":
            raise RuntimeError(f"buffer post failed: {(p.get('error') or {}).get('message')}")
        time.sleep(15)
    raise RuntimeError(f"buffer post {pid} still {st} after {wait}s")


def publish_instagram(video_url, caption, channel=None, due_at=None):
    """Schedule or post a Reel (free plan: up to 50 Instagram posts in 24 h). Returns "buffer-scheduled:<post id>"."""
    try:
        ch = channel_info("instagram", channel)
    except RuntimeError:
        raise RuntimeError(f"buffer: instagram account '{channel or ''}' is not connected") from None
    text = caption[:2200]; old = find_post(ch, text)
    if old:
        print(f"   buffer: this Reel is already on Buffer ({old['id']}, {old.get('status')}), not posting it again")
        return f"buffer-scheduled:{old['id']}"
    inp = {"text": text, "channelId": ch["id"], "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"video": {"url": video_url, "metadata": {"thumbnailOffset": 1500}}}],   # frame 0 can be dark (fade-in)
           "metadata": {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}}}
    if due_at:
        inp["mode"] = "customScheduled"; inp["dueAt"] = due_at.astimezone(__import__("datetime").timezone.utc).isoformat().replace("+00:00", "Z")
    res = gql("""mutation($in: CreatePostInput!) { createPost(input: $in) {
      ... on PostActionSuccess { post { id status } }
      ... on MutationError { message } } }""", {"in": inp}, retries=1)["createPost"]
    if "post" not in res:
        raise RuntimeError(f"buffer createPost: {res.get('message')}")
    return f"buffer-scheduled:{res['post']['id']}"


def delete_post(pid):
    """Delete a queued post (e.g. a film that was remade or posted another way). Returns the deleted id."""
    q = """mutation($id: PostId!) { deletePost(input: {id: $id}) {
      __typename ... on DeletePostSuccess { id } ... on MutationError { message } } }"""
    res = gql(q, {"id": pid})["deletePost"]
    if res.get("__typename") != "DeletePostSuccess":
        raise RuntimeError(f"buffer deletePost: {res.get('message') or res}")
    return res["id"]


def post_status(pid):
    p = gql("query($id: PostId!) { post(input: {id: $id}) { status dueAt externalLink error { message } } }", {"id": pid})["post"]
    link = p.get("externalLink")
    if link and "youtube.com/watch" in link: p["externalLink"] = link.replace("/watch?v=", "/shorts/")
    return p


if __name__ == "__main__":
    for c in channels(): print("channel:", c)
