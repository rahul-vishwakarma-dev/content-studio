"""Publish a rendered episode through the Upload-Post API."""
import os, time


def build_caption(ep, handle):
    # 5 focused hashtags beat 12 generic ones on Reels/Shorts
    base = {"#hindumythology", "#sanatandharma", "#bhakti", "#kahani"}
    tl = ep.get("tags", []); specific = [t for t in tl if t not in base]
    tags = " ".join((specific + [t for t in tl if t in base])[:5])
    cta = ep.get("cta_line", "कमेंट में लिखें — जय श्री राम 🚩")
    num = f"कथा #{ep['num']} · " if ep.get("num") else ""
    nxt = f"\n⏭️ अगली कथा: {ep['next_title']} — फॉलो करें ताकि छूटे नहीं!" if ep.get("next_title") else ""
    return (f"{num}{ep['yt_title'].replace(' #shorts', '')}\n\n{ep['summary']}\n{ep['moral']}\n\n"
            f"{cta}{nxt}\nऐसी ही कथाओं के लिए {handle} को फॉलो करें 🪔\n\n{tags}")


def publish(ep, video_path, platforms, user, api_key, cover=None, ig_handle="@kathakosh_official", yt_handle="@KathaKosh"):
    from upload_post import UploadPostClient
    client = UploadPostClient(api_key=api_key)
    kw = {}
    if "instagram" in platforms:
        kw.update(instagram_title=build_caption(ep, ig_handle) + " #reels", media_type="REELS", share_to_feed=True)
        if cover and os.path.exists(cover):
            kw["cover_url"] = cover  # SDK uploads a local file as the Reel cover
    if "youtube" in platforms:
        kw.update(youtube_title=ep["yt_title"][:100], youtube_description=build_caption(ep, yt_handle) + " #shorts",
                  tags=[t.lstrip("#") for t in ep.get("tags", [])], privacyStatus="public", selfDeclaredMadeForKids=False,
                  containsSyntheticMedia=True, defaultLanguage="hi", defaultAudioLanguage="hi", categoryId="24")
    res = client.upload_video(video_path, title=ep["yt_title"][:100], user=user, platforms=platforms,
                              first_comment=ep.get("first_comment", "आपको रामायण की कौन सी कथा सबसे प्रिय है? 👇"), **kw)
    print("upload response:", res)
    rid = res.get("request_id")
    if not rid:
        if not res.get("success", False):
            raise RuntimeError(f"upload failed: {res}")
        return res
    for _ in range(60):
        time.sleep(20)
        st = client.get_status(rid)
        status = str(st.get("status", "")).lower()
        print("status:", status)
        if status in ("success", "completed", "done"):
            return st
        if status in ("failed", "error"):
            raise RuntimeError(f"publish failed: {st}")
    raise TimeoutError(f"still processing after 20 min: {rid}")
