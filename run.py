"""Katha Kosh runner.

python run.py                       # post the oldest overdue katha to every platform still missing it
python run.py --check               # just report what is due (stdlib only, used by the workflow)
python run.py --episode 02_diwali   # force a specific episode (platforms from KK_PLATFORMS)
python run.py --dry-run             # render only, no upload
python run.py --stills 3 20 40      # quick preview frames only

Schedule rules
- Each episode has a date and a slot (am = 09:00 IST, pm = 19:00 IST).
- An episode is due once its slot time has passed. Nothing is ever skipped: if a run
  is missed, the next run posts the backlog, oldest first, one episode per run.
- Posting is tracked per platform, so an episode on Instagram but not on YouTube
  is still due for YouTube.
- An overdue katha is still posted up to KK_MAX_LATE_DAYS (default 3) after its slot;
  older ones are not posted late.
- YouTube gets the evening (pm) katha only by default (KK_YT_SLOTS), Instagram both
  (KK_IG_SLOTS), so the free YouTube posts last the month.
- Providers that aren't set up (no secret) are skipped.
- Free-plan budgets are counted per provider per month (KK_CAPS, e.g.
  "upload-post:10,zernio:20"). A provider at its cap is skipped; if every provider
  for a platform is used up, that platform waits (still due) until capacity returns.
"""
import argparse, datetime, glob, json, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

STATE = os.path.join(ROOT, "state", "posted.json")
SLOT_TIME = {"am": (9, 0), "pm": (19, 0)}
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))


def now_ist():
    fake = os.environ.get("KK_NOW")  # for testing: "2026-11-08T19:30"
    if fake:
        return datetime.datetime.fromisoformat(fake).replace(tzinfo=IST)
    return datetime.datetime.now(IST)


def load_state():
    st = json.load(open(STATE)) if os.path.exists(STATE) else {}
    st.setdefault("_usage", {})
    return st


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)


def episodes():
    return {os.path.basename(p)[:-5]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json")))}


def enrich(ep):
    """Series hooks: episode number, a teaser for the next katha and a short CTA (keeps reels ~30-40 s)."""
    eps = sorted(episodes().values(), key=slot_dt)
    ids = [e["id"] for e in eps]
    i = ids.index(ep["id"]) if ep["id"] in ids else 0
    ep["num"] = i + 1
    nxt = eps[i + 1] if i + 1 < len(eps) else None
    ep["next_title"] = nxt["title"] if nxt else None
    jay = ep.get("cta_title", "जय श्री राम")
    for s in ep["segments"]:
        if s["bg"] == "cta":
            s["text"] = (f"{jay} लिखिए, और फॉलो कीजिए। अगली कथा, {ep['next_title']}।" if ep["next_title"]
                         else f"{jay} लिखिए, और फॉलो कीजिए।")
    return ep


def slot_dt(ep):
    h, m = SLOT_TIME[ep.get("slot", "pm")]
    d = datetime.date.fromisoformat(ep["date"])
    return datetime.datetime(d.year, d.month, d.day, h, m, tzinfo=IST)


def wanted_platforms():
    return [p.strip() for p in os.environ.get("KK_PLATFORMS", "instagram").split(",") if p.strip()]


NEEDS = {"upload-post": "UPLOAD_POST_API_KEY", "zernio": "ZERNIO_API_KEY", "meta": "META_ACCESS_TOKEN", "api": "YT_REFRESH_TOKEN"}


def configured(prov):
    return bool(os.environ.get(NEEDS.get(prov, ""), "")) or os.environ.get("KK_ASSUME_CONFIGURED") == "1"


def providers_for(plat):
    default = {"instagram": "meta,upload-post,zernio", "youtube": "zernio,upload-post"}[plat]
    env = {"instagram": "KK_IG_PROVIDERS", "youtube": "KK_YT_PROVIDERS"}[plat]
    return [x.strip() for x in os.environ.get(env, default).split(",") if x.strip()]


def caps():
    out = {}
    for part in os.environ.get("KK_CAPS", "upload-post:10,zernio:20").split(","):
        if ":" in part:
            k, v = part.split(":"); out[k.strip()] = int(v)
    return out


def month_key(t=None):
    return (t or now_ist()).strftime("%Y-%m")


def provider_has_room(st, prov):
    cap = caps().get(prov)
    if cap is None:
        return True  # e.g. "api": no monthly cap
    return st["_usage"].get(month_key(), {}).get(prov, 0) < cap


def platform_has_room(st, plat):
    return any(configured(p) and provider_has_room(st, p) for p in providers_for(plat))


def platform_slots(plat):
    env = {"instagram": "KK_IG_SLOTS", "youtube": "KK_YT_SLOTS"}[plat]
    default = {"instagram": "am,pm", "youtube": "pm"}[plat]
    return [x.strip() for x in os.environ.get(env, default).split(",") if x.strip()]


def due_work(st):
    """[(episode, [missing platforms with capacity])], oldest slot first."""
    now = now_ist(); out = []
    max_late = datetime.timedelta(days=float(os.environ.get("KK_MAX_LATE_DAYS", "3")))
    for ep in sorted(episodes().values(), key=slot_dt):
        if slot_dt(ep) > now:
            continue
        if now - slot_dt(ep) > max_late:
            continue  # too old to post late (e.g. a Diwali katha weeks after Diwali)
        have = set(st.get(ep["id"], {}).get("platforms", []))
        missing = [p for p in wanted_platforms() if p not in have and ep.get("slot", "pm") in platform_slots(p)
                   and platform_has_room(st, p)]
        if missing:
            out.append((ep, missing))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    st = load_state()

    if a.episode:
        ep, platforms = episodes()[a.episode], wanted_platforms()
    else:
        work_list = due_work(st)
        print(f"IST {now_ist():%Y-%m-%d %H:%M} | usage {month_key()}: {st['_usage'].get(month_key(), {})} | caps {caps()}")
        for e, m in work_list:
            print(f"  due: {e['id']} ({e['date']} {e.get('slot', 'pm')}) -> {m}")
        ep, platforms = (work_list[0] if work_list else (None, []))

    if a.check:
        with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
            gh.write(f"due={'true' if ep else 'false'}\n")
        print("Due now:", f"{ep['id']} -> {platforms}" if ep else "nothing")
        return
    if not ep:
        print("Nothing due. All slots are posted (or waiting for free-plan capacity).")
        return

    from kk import tts, music, render, illus, scenes
    enrich(ep)
    print("Episode:", ep["id"], ep["title"], "->", platforms)
    work = os.path.join(ROOT, "build", ep["id"]); os.makedirs(work, exist_ok=True)
    out = os.path.join(ROOT, "build", f"katha_kosh_{ep['id']}.mp4")
    if ep.get("prebuilt") and not a.stills:
        out = os.path.join(ROOT, ep["prebuilt"])
    else:
        models = os.environ.get("KK_MODELS", os.path.join(ROOT, "models"))
        if not illus.scene_paths(ep) and scenes.available():
            try:
                scenes.prepare(ep)  # just-in-time art if the nightly job hasn't drawn it
            except Exception as e:
                print("Scene art unavailable, using classic look:", e)
        if illus.scene_paths(ep):
            render = illus; print("Look: illustrated scenes")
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
    print("Video:", out)
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
        gh.write(f"video={out}\nepisode={ep['id']}\nbuild={work}\n")
    if a.dry_run:
        return

    from kk.publish import publish, build_caption
    key = os.environ.get("UPLOAD_POST_API_KEY")
    ig_h = os.environ.get("KK_IG_HANDLE", "@kathakosh_official"); yt_h = os.environ.get("KK_HANDLE", "@KathaKosh")
    done, errors = [], []
    for plat in platforms:
        cap = build_caption(ep, ig_h if plat == "instagram" else yt_h) + (" #reels" if plat == "instagram" else " #shorts")
        for prov in providers_for(plat):
            if not configured(prov):
                print(f"-- {plat}: {prov} not configured, skipping"); continue
            if not provider_has_room(st, prov):
                print(f"-- {plat}: {prov} monthly cap reached, skipping"); continue
            try:
                print(f"--> {plat} via {prov}")
                if prov == "upload-post":
                    if not key: raise RuntimeError("UPLOAD_POST_API_KEY not set")
                    publish(ep, out, [plat], os.environ.get("UPLOAD_POST_USER", "default"), key,
                            cover=covers[0], ig_handle=ig_h, yt_handle=yt_h)
                elif prov == "zernio":
                    if not os.environ.get("ZERNIO_API_KEY"): raise RuntimeError("ZERNIO_API_KEY not set")
                    from kk import zernio
                    zernio.publish(ep, out, plat, cap)
                elif prov == "meta" and plat == "instagram":
                    from kk import meta
                    meta.publish(ep, out, cap)
                elif prov == "api" and plat == "youtube":
                    from kk import youtube
                    youtube.upload(ep, out, cap)
                else:
                    raise RuntimeError(f"unknown provider {prov}")
                u = st["_usage"].setdefault(month_key(), {}); u[prov] = u.get(prov, 0) + 1
                rec = st.setdefault(ep["id"], {"platforms": []})
                rec["platforms"] = sorted(set(rec.get("platforms", [])) | {plat})
                rec.setdefault("log", []).append({"platform": plat, "provider": prov, "at": datetime.datetime.now(datetime.timezone.utc).isoformat()})
                rec["posted_at"] = rec["log"][-1]["at"]
                save_state(st)  # save after every success so nothing is double-posted
                done.append(plat); print(f"OK {plat} via {prov}")
                break
            except Exception as e:
                msg = f"{plat} via {prov} failed: {e}"; print("!!", msg); errors.append(msg)
    if errors:
        print("\n".join(["Problems:"] + errors))
    if not done:
        sys.exit("Nothing was posted this run.")


if __name__ == "__main__":
    main()
