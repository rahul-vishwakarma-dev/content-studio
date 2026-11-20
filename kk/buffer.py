"""Publish through Buffer's GraphQL API (free plan: 3 channels, 10 queued posts per channel, no monthly post cap).
Buffer has no upload endpoint: the video must be at a public, stable URL (we use kk.media_host)."""
import json, os, time, urllib.request, urllib.error

API = "https://api.buffer.com"


def gql(query, variables=None):
    r = urllib.request.Request(API, data=json.dumps({"query": query, "variables": variables or {}}).encode(), method="POST",
                               headers={"Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "Content-Type": "application/json",
                                        "User-Agent": "kabhi-socha-bot/1.0"})
    try:
        with urllib.request.urlopen(r, timeout=120) as resp:
            d = json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"buffer HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None
    if d.get("errors"):
        raise RuntimeError(f"buffer: {json.dumps(d['errors'])[:400]}")
    return d["data"]


def channels():
    out = []
    for org in gql("query { account { organizations { id name } } }")["account"]["organizations"]:
        for c in gql("query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name displayName service isQueuePaused } }", {"o": org["id"]})["channels"]:
            out.append({**c, "org": org["id"]})
    return out


def channel_for(service="youtube", name=None):
    for c in channels():
        if c["service"] == service and (not name or name.lower() in f"{c.get('name')} {c.get('displayName')}".lower()):
            return c["id"]
    raise RuntimeError(f"no {service} channel '{name or ''}' connected on Buffer")


def publish_youtube(video_url, title, description, channel=None, wait=900, privacy="public"):
    cid = channel_for("youtube", channel)
    q = """mutation($in: CreatePostInput!) { createPost(input: $in) {
      ... on PostActionSuccess { post { id status } }
      ... on MutationError { message } } }"""
    inp = {"text": description[:4900], "channelId": cid, "schedulingType": "automatic", "mode": "shareNow",
           "assets": [{"video": {"url": video_url}}],
           "metadata": {"youtube": {"title": title[:100], "categoryId": "27", "privacy": privacy, "madeForKids": False,
                                    "isAiGenerated": True, "notifySubscribers": True}}}
    res = gql(q, {"in": inp})["createPost"]
    if "post" not in res:
        raise RuntimeError(f"buffer createPost: {res.get('message')}")
    pid = res["post"]["id"]; t0 = time.time(); st = res["post"]["status"]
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


if __name__ == "__main__":
    for c in channels(): print("channel:", c)
