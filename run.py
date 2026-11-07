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
    yt_mode = os.environ.get("KK_YT_MODE", "upload-post")
    res = {}
    via_up = [p for p in platforms if not (p == "youtube" and yt_mode == "api")]
    if via_up:
        if not key:
            sys.exit("UPLOAD_POST_API_KEY is not set")
        res["upload_post"] = publish(ep, out, via_up, os.environ.get("UPLOAD_POST_USER", "default"), key, cover=covers[0],
                                     ig_handle=os.environ.get("KK_IG_HANDLE", "@kathakosh_official"),
                                     yt_handle=os.environ.get("KK_HANDLE", "@KathaKosh"))
    if "youtube" in platforms and yt_mode == "api":
        from kk import youtube
        desc = build_caption(ep, os.environ.get("KK_HANDLE", "@KathaKosh")) + " #shorts"
        res["youtube"] = youtube.upload(ep, out, desc)
    st = load_state()
    prev = st.get(ep["id"], {})
    st[ep["id"]] = {"posted_at": datetime.datetime.utcnow().isoformat() + "Z",
                    "platforms": sorted(set(prev.get("platforms", [])) | set(platforms))}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)
    print("Posted:", res)


if __name__ == "__main__":
    main()
