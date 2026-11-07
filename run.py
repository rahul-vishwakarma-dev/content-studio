"""Katha Kosh daily runner.

python run.py                      # today's episode (IST date), render + publish
python run.py --episode 02_diwali  # force a specific episode
python run.py --dry-run            # render only, no upload
python run.py --stills 3 20 40     # quick preview frames only
"""
import argparse, datetime, glob, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

STATE = os.path.join(ROOT, "state", "posted.json")


def load_state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def pick(ep_id=None):
    eps = {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json")))}
    if ep_id:
        return eps[ep_id]
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=5, minutes=30)
    today = now.date().isoformat()
    slot = os.environ.get("KK_SLOT", "auto")
    if slot not in ("am", "pm"):
        slot = "am" if now.hour < 14 else "pm"
    posted = load_state()
    print(f"IST {now:%Y-%m-%d %H:%M}, slot {slot}")
    for e in eps.values():
        if e.get("date") == today and e.get("slot", "pm") == slot and e["id"] not in posted:
            return e
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--check", action="store_true", help="only report whether an episode is due")
    a = ap.parse_args()

    ep = pick(a.episode)
    if a.check:
        with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
            gh.write(f"due={'true' if ep else 'false'}\n")
        print("Due:", ep["id"] if ep else "nothing")
        return
    if not ep:
        print("No episode scheduled for today (or already posted). Nothing to do.")
        return
    from kk import tts, music, render
    print("Episode:", ep["id"], ep["title"])
    work = os.path.join(ROOT, "build", ep["id"]); os.makedirs(work, exist_ok=True)
    out = os.path.join(ROOT, "build", f"katha_kosh_{ep['id']}.mp4")

    if ep.get("prebuilt") and not a.stills:
        out = os.path.join(ROOT, ep["prebuilt"])
    else:
        models = os.environ.get("KK_MODELS", os.path.join(ROOT, "models"))
        tts.synth(ep, work, models)
        if a.stills is not None:
            for p in render.render(ep, work, None, stills=a.stills or [3, 15, 30]): print("still:", p)
            print("Covers:", render.make_covers(ep, work))
            return
        music.mix(work, seed=sum(map(ord, ep["id"])))
        render.render(ep, work, out)
    covers = (None, None)
    if not ep.get("prebuilt"):
        covers = render.make_covers(ep, work)
        print("Covers:", covers)
    print("Video:", out)
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
        gh.write(f"video={out}\nepisode={ep['id']}\nbuild={work}\n")

    if a.dry_run:
        return
    key = os.environ.get("UPLOAD_POST_API_KEY")
    from kk.publish import publish, build_caption
    platforms = [p.strip() for p in os.environ.get("KK_PLATFORMS", "instagram").split(",") if p.strip()]
    order = {
        "instagram": os.environ.get("KK_IG_PROVIDERS", "upload-post,zernio"),
        "youtube": os.environ.get("KK_YT_PROVIDERS", "zernio,upload-post"),
    }
    ig_h = os.environ.get("KK_IG_HANDLE", "@kathakosh_official"); yt_h = os.environ.get("KK_HANDLE", "@KathaKosh")
    res, done, errors = {}, [], []
    for plat in platforms:
        cap = build_caption(ep, ig_h if plat == "instagram" else yt_h) + (" #reels" if plat == "instagram" else " #shorts")
        for prov in [x.strip() for x in order.get(plat, "upload-post").split(",") if x.strip()]:
            try:
                print(f"--> {plat} via {prov}")
                if prov == "upload-post":
                    if not key: raise RuntimeError("UPLOAD_POST_API_KEY not set")
                    res[plat] = publish(ep, out, [plat], os.environ.get("UPLOAD_POST_USER", "default"), key,
                                        cover=covers[0], ig_handle=ig_h, yt_handle=yt_h)
                elif prov == "zernio":
                    if not os.environ.get("ZERNIO_API_KEY"): raise RuntimeError("ZERNIO_API_KEY not set")
                    from kk import zernio
                    res[plat] = zernio.publish(ep, out, plat, cap)
                elif prov == "api" and plat == "youtube":
                    from kk import youtube
                    res[plat] = youtube.upload(ep, out, cap)
                else:
                    raise RuntimeError(f"unknown provider {prov}")
                done.append(plat); print(f"OK {plat} via {prov}")
                break
            except Exception as e:
                msg = f"{plat} via {prov} failed: {e}"
                print("!!", msg); errors.append(msg)
    if not done:
        sys.exit("Nothing was posted:\n" + "\n".join(errors))
    platforms = done
    st = load_state()
    prev = st.get(ep["id"], {})
    st[ep["id"]] = {"posted_at": datetime.datetime.utcnow().isoformat() + "Z",
                    "platforms": sorted(set(prev.get("platforms", [])) | set(platforms))}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)
    print("Posted:", res)


if __name__ == "__main__":
    main()
