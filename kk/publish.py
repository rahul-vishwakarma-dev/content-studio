"""Publish a rendered episode through the Upload-Post API."""
import os, time


def build_caption(ep, handle, plat=None):
    # 5 focused hashtags beat 12 generic ones on Reels/Shorts
    base = {"#hindumythology", "#sanatandharma", "#bhakti", "#kahani"}
    tl = ep.get("tags", []); specific = [t for t in tl if t not in base]
    tags = " ".join((specific + [t for t in tl if t in base])[:5])
    cta = ep.get("cta_line", "कमेंट में लिखें — जय श्री राम 🚩")
    if plat == "instagram":
        # Instagram shows ~2 lines before "more": open on the hook itself (Hindi line 1 + the English hook), not "कथा #N ·".
        # Theme name = the recurring series, so a viewer who liked one knows there are more.
        segs = [s for s in ep.get("segments", []) if s.get("text") and s.get("bg") != "cta"]
        hook_hi = segs[0]["text"].strip() if segs else ep["title"]
        hook_en = ep.get("yt_title", "").replace(" #shorts", "").split(" | ")[0].strip()
        theme = f"\n🔖 {ep['theme']} · कथा कोश सीरीज" if ep.get("theme") else ""
        nxt = f"\n⏭️ अगली कथा: {ep['next_title_ig']} — फॉलो करें ताकि छूटे नहीं!" if ep.get("next_title_ig") else ""
        en = f"\n{hook_en}" if hook_en and hook_en.lower() not in hook_hi.lower() else ""
        summ = ep["summary"].split("\n")[0] if ep.get("summary") else ""
        moral = ep.get("moral", "")
        moral = "" if moral and moral.split("?")[0][:15] in cta else f"\n{moral}"   # don't ask the same question twice
        return (f"{hook_hi}{en}{theme}\n\n{summ}{moral}\n\n"
                f"{cta}{nxt}\nऐसी ही कथाओं के लिए {handle} को फॉलो करें 🪔\n\n{tags}")
    num = f"कथा #{ep['num']} · " if ep.get("num") else ""
    nt = ep.get("next_title_yt" if plat == "youtube" else "next_title")
    nxt = f"\n⏭️ अगली कथा: {nt} — फॉलो करें ताकि छूटे नहीं!" if nt else ""
    return (f"{num}{ep['yt_title'].replace(' #shorts', '')}\n\n{ep['summary']}\n{ep['moral']}\n\n"
            f"{cta}{nxt}\nऐसी ही कथाओं के लिए {handle} को फॉलो करें 🪔\n\n{tags}")


def publish(ep, video_path, platforms, user, api_key, cover=None, ig_handle="@kathakosh_official", yt_handle="@KathaKosh"):
    from upload_post import UploadPostClient
    client = UploadPostClient(api_key=api_key)
    kw = {}
    if "instagram" in platforms:
        kw.update(instagram_title=build_caption(ep, ig_handle, plat="instagram") + " #reels", media_type="REELS", share_to_feed=True)
        if cover and os.path.exists(cover):
            kw["cover_url"] = cover  # SDK uploads a local file as the Reel cover
    if "youtube" in platforms:
        kw.update(youtube_title=ep["yt_title"][:100], youtube_description=build_caption(ep, yt_handle, plat="youtube") + " #shorts",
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
