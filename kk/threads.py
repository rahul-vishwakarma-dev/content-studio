"""Free Threads video posts via Meta's official Threads API.
Secrets: THREADS_ACCESS_TOKEN (long-lived, threads_basic + threads_content_publish). The video needs a
public URL, provided by kk.media_host."""
import os, time, requests

G = "https://graph.threads.net/v1.0"


def publish(ep, video_path, caption):
    tok = os.environ["THREADS_ACCESS_TOKEN"]
    from kk.media_host import public_url
    url = public_url(ep, video_path)
    uid = os.environ.get("THREADS_USER_ID") or requests.get(f"{G}/me", params={"fields": "id", "access_token": tok}, timeout=60).json()["id"]
    c = requests.post(f"{G}/{uid}/threads", timeout=120, data={
        "media_type": "VIDEO", "video_url": url, "text": caption[:500], "access_token": tok}).json()
    if "id" not in c:
        raise RuntimeError(f"Threads container: {str(c)[:400]}")
    for _ in range(40):
        time.sleep(15)
        s = requests.get(f"{G}/{c['id']}", params={"fields": "status,error_message", "access_token": tok}, timeout=60).json()
        if s.get("status") == "FINISHED": break
        if s.get("status") in ("ERROR", "EXPIRED"): raise RuntimeError(f"Threads processing: {s}")
    else:
        raise TimeoutError("Threads processing took too long")
    p = requests.post(f"{G}/{uid}/threads_publish", timeout=120, data={"creation_id": c["id"], "access_token": tok}).json()
    if "id" not in p:
        raise RuntimeError(f"Threads publish: {str(p)[:400]}")
    link = requests.get(f"{G}/{p['id']}", params={"fields": "permalink", "access_token": tok}, timeout=60).json().get("permalink")
    print("Threads:", link or p["id"])
    return {"id": p["id"], "url": link}
