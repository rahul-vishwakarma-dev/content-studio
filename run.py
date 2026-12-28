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
- Instagram gets the morning and evening katha, YouTube only the evening one from 29 Dec 2026 (YT_AM_UNTIL; KK_YT_SLOTS / KK_IG_SLOTS).
  Zernio has no monthly post cap; capped providers (Upload-Post) are still counted by KK_CAPS.
- Providers that aren't set up (no secret) are skipped.
- Free-plan budgets are counted per provider per month (KK_CAPS, e.g.
  "upload-post:10"). A provider at its cap is skipped; if every provider
  for a platform is used up, that platform waits (still due) until capacity returns.
"""
import argparse, subprocess, datetime, glob, json, os, sys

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


JAY_EN = {"जय श्री राम": "Jai Shri Ram", "जय श्री कृष्ण": "Jai Shri Krishna", "हर हर महादेव": "Har Har Mahadev",
          "जय बजरंगबली": "Jai Bajrangbali", "जय गणेश": "Jai Ganesh", "जय माता दी": "Jai Mata Di",
          "ॐ नमः शिवाय": "Om Namah Shivaya", "जय श्री हरि": "Jai Shri Hari", "हरि ॐ": "Hari Om", "जय गंगा मैया": "Jai Ganga Maiya"}


def enrich(ep):
    """Series hooks: episode number, a teaser for the next katha and a short CTA (keeps reels ~30-40 s)."""
    eps = sorted(episodes().values(), key=slot_dt)
    ids = [e["id"] for e in eps]
    i = ids.index(ep["id"]) if ep["id"] in ids else 0
    ep["num"] = i + 1
    nxt = eps[i + 1] if i + 1 < len(eps) else None
    if ep.get("film"): nxt = next((e for e in eps[i + 1:] if e.get("film")), None)   # a series points to its own next part
    ep["next_title"] = nxt["title"] if nxt else None
    ep["next_title_en"] = nxt.get("title_en") if nxt else None
    # Instagram only gets some slots (KK_IG_SLOTS) and no famous re-runs, so its caption teases the next reel it will really get
    nxt_ig = next((e for e in eps[i + 1:] if slot_ok(e, "instagram") and bool(e.get("film")) == bool(ep.get("film"))), None)
    ep["next_title_ig"] = nxt_ig["title"] if nxt_ig else None
    # YouTube gets no morning films (YT_AM_UNTIL), so its description teases the next one it will really get. next_title stays: Telegram uses it
    nxt_yt = next((e for e in eps[i + 1:] if slot_ok(e, "youtube") and bool(e.get("film")) == bool(ep.get("film"))), None)
    ep["next_title_yt"] = nxt_yt["title"] if nxt_yt else None
    jay = ep.get("cta_title", "जय श्री राम")
    jay_en = ep.get("cta_en") or JAY_EN.get(jay, "Jai Shri Ram")
    for s in ep["segments"]:
        if s["bg"] == "cta":
            s["text"] = f"{jay} लिखिए, और फॉलो कीजिए।"  # next-katha teaser stays on screen + caption only
            s["en"] = f"Comment *{jay_en}* and follow"
    return ep


def slot_dt(ep):
    h, m = SLOT_TIME[ep.get("slot", "pm")]
    d = datetime.date.fromisoformat(ep["date"])
    return datetime.datetime(d.year, d.month, d.day, h, m, tzinfo=IST)


def wanted_platforms():
    """Main platforms plus free extras (Telegram, Threads). A platform with no credentials is simply skipped."""
    ps = [p.strip() for p in os.environ.get("KK_PLATFORMS", "instagram").split(",") if p.strip()]
    if not os.environ.get("KK_PLATFORMS_ONLY"):
        ps += [p.strip() for p in os.environ.get("KK_EXTRA_PLATFORMS", "telegram,threads").split(",")
               if p.strip() and p.strip() not in ps]
    return ps


NEEDS = {"upload-post": "UPLOAD_POST_API_KEY", "zernio": "ZERNIO_API_KEY", "buffer": "BUFFER_API_KEY", "meta": "META_ACCESS_TOKEN", "api": "KK_YT_STATS_REFRESH_TOKEN",
         "telegram": "TELEGRAM_BOT_TOKEN", "threads": "THREADS_ACCESS_TOKEN"}


def configured(prov):
    return bool(os.environ.get(NEEDS.get(prov, ""), "")) or os.environ.get("KK_ASSUME_CONFIGURED") == "1"


def providers_for(plat):
    default = {"instagram": "buffer,meta,upload-post,zernio", "youtube": "api,upload-post",
               "telegram": "telegram", "threads": "threads"}[plat]
    env = {"instagram": "KK_IG_PROVIDERS", "youtube": "KK_YT_PROVIDERS",
           "telegram": "KK_TG_PROVIDERS", "threads": "KK_TH_PROVIDERS"}[plat]
    return [x.strip() for x in os.environ.get(env, default).split(",") if x.strip()]


def caps():
    out = {}
    for part in os.environ.get("KK_CAPS", "upload-post:10").split(","):
        if ":" in part:
            k, v = part.split(":"); out[k.strip()] = int(v)
    return out


def month_key(t=None):
    return (t or now_ist()).strftime("%Y-%m")


def provider_has_room(st, prov):
    cap = caps().get(prov)
    if cap is None:
        return True  # e.g. "api": no monthly cap
    if st["_usage"].get(month_key(), {}).get(prov, 0) < cap:
        return True
    # Free plans reset on the provider's own billing date, not the 1st: probe again every few days
    b = st.get("_blocked", {}).get(prov)
    if not b:  # only our own count says full; the provider never refused, so keep trying until it does
        return True
    probe = float(os.environ.get("KK_PROBE_DAYS", "3")) * 86400
    return bool(b) and (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(b)).total_seconds() > probe


def linked(st, prov, plat):
    """False if the provider told us (within the last day) it has no account for this platform."""
    t = st.get("_unlinked", {}).get(f"{prov}:{plat}")
    return not t or (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(t)).total_seconds() > 86400


def platform_has_room(st, plat):
    return any(configured(p) and provider_has_room(st, p) and linked(st, p, plat) for p in providers_for(plat))


def platform_slots(plat):
    env = {"instagram": "KK_IG_SLOTS", "youtube": "KK_YT_SLOTS", "telegram": "KK_TG_SLOTS", "threads": "KK_TH_SLOTS"}[plat]
    default = {"instagram": "am,pm", "youtube": "am,pm", "telegram": "am,pm", "threads": "am,pm"}[plat]
    return [x.strip() for x in os.environ.get(env, default).split(",") if x.strip()]


YT_AM_SINCE = os.environ.get("KK_YT_AM_SINCE", "2026-12-11")  # morning reels go to YouTube from this date (older ones are not posted late)
YT_AM_UNTIL = os.environ.get("KK_YT_AM_UNTIL", "2026-12-29")  # and stop from this one: Instagram only, while YouTube views are low (Rahul, 28 Dec 2026; review on 10 Jan 2027)

IG_PM_SINCE = os.environ.get("KK_IG_PM_SINCE", "2026-12-23")  # evening reels go to Instagram from this date (older ones are not posted late)


def slot_ok(ep, plat):
    sl = ep.get("slot", "pm")
    # Instagram data (Nov-Dec 2026): famous, already-known stories got 100-250 views vs 700-1,600 for rare ones, and a run
    # of them pulled the whole account's reach down. Famous fill-ins (unparked when the AI refill is short) stay off Instagram.
    if plat == "instagram" and ep.get("famous") and os.environ.get("KK_IG_FAMOUS") != "1":
        return False
    if plat == "youtube" and sl == "am" and not YT_AM_SINCE <= ep["date"] < YT_AM_UNTIL:
        return False
    if plat == "instagram" and sl == "pm" and ep["date"] < IG_PM_SINCE:
        return False
    return sl in platform_slots(plat)


def last_post_at(st, plat):
    ts = [l["at"] for k, v in st.items() if not k.startswith("_") for l in v.get("log", []) if l.get("platform") == plat]
    return datetime.datetime.fromisoformat(max(ts)) if ts else None


def spaced(st, plat):
    """Never post two reels minutes apart: Instagram/YouTube split reach between them. Keep a gap (default 3h)."""
    gap = float(os.environ.get("KK_MIN_GAP_HOURS", "3"))
    if plat in ("telegram",) or gap <= 0:
        return True
    # Compare with every post on this platform, past AND already scheduled for later: a reel scheduled for 7 PM used to
    # count as "the last post", so nothing else could ever go out earlier that day and old backlog items starved.
    now = datetime.datetime.now(datetime.timezone.utc)
    ts = [datetime.datetime.fromisoformat(l["at"]) for k, v in st.items() if not k.startswith("_")
          for l in v.get("log", []) if l.get("platform") == plat]
    return all(abs((now - t).total_seconds()) >= gap * 3600 for t in ts)


def public_link(ep, mp4):
    """A public https address of the reel, for services that fetch the video themselves."""
    try:
        from studio import stock   # R2: the address stays valid until the reel is out everywhere, so Buffer can fetch it any time
        key = stock_key(ep); m = stock.ready(STOCK_CH, ep["id"], key)
        if not m and stock.can_write():
            files = {n: f for n, f in stock_files(os.path.join(ROOT, "build", ep["id"]), mp4).items() if os.path.exists(f)}
            stock.put(STOCK_CH, ep["id"], key, files, slot=slot_dt(ep).isoformat(), title=ep["title"], voice="eleven")
            m = stock.ready(STOCK_CH, ep["id"], key)
        if m: return stock.url(STOCK_CH, ep["id"], "video.mp4", m)
    except Exception as ex:
        print("  R2 link unavailable:", str(ex)[:160])
    if os.environ.get("MEDIA_REPO_TOKEN"):
        from kk import media_host
        return media_host.public_url(ep, mp4)
    from kk import temp_host
    return temp_host.public_url(mp4)


LEAD = datetime.timedelta(hours=float(os.environ.get("KK_LEAD_HOURS", "20")))   # GitHub runs come up to ~14 h apart; 20 h gives every slot 2+ chances
SCHEDULERS = ("api", "zernio", "buffer")   # providers that can publish at an exact future time


def ahead(ep):
    """Slot is still in the future: we make the reel now and let the provider publish it at the exact time.
    (GitHub's cron often runs hours late, so waiting for the slot made posts late.)"""
    return slot_dt(ep) - now_ist() > datetime.timedelta(minutes=10)


def due_work(st):
    """[(episode, [missing platforms with capacity])]: on-time slots first (oldest first), then the YouTube backlog.
    Upcoming slots (within KK_LEAD_HOURS) are included for platforms a scheduling provider can publish at the exact time."""
    now = now_ist(); out, backlog = [], []
    max_late = datetime.timedelta(days=float(os.environ.get("KK_MAX_LATE_DAYS", "3")))
    for ep in sorted(episodes().values(), key=slot_dt):
        if not ep.get("storybook") and not ep.get("film"):   # Rahul, 22 Dec 2026: only storybook-look films go out, on every platform; "film" = the Vikram and Betaal series (his ask, 24 Dec)
            continue
        if slot_dt(ep) > now:
            if slot_dt(ep) - now <= LEAD:
                have = set(st.get(ep["id"], {}).get("platforms", []))
                early = [p for p in wanted_platforms() if p not in have and slot_ok(ep, p)
                         and any(configured(pr) and provider_has_room(st, pr) and linked(st, pr, p) for pr in providers_for(p) if pr in SCHEDULERS)]
                if early:
                    out.append((ep, early))
            continue
        have = set(st.get(ep["id"], {}).get("platforms", []))
        if now - slot_dt(ep) > max_late:
            # too old for a late post, except YouTube: anything already on Instagram drips onto YouTube (3h apart)
            if "instagram" in have and "youtube" not in have and "youtube" in wanted_platforms() and slot_ok(ep, "youtube") \
                    and platform_has_room(st, "youtube") and spaced(st, "youtube"):
                backlog.append((ep, ["youtube"]))
            continue
        missing = [p for p in wanted_platforms() if p not in have and slot_ok(ep, p)
                   and platform_has_room(st, p) and spaced(st, p)]
        if missing:
            out.append((ep, missing))
    # old YouTube backlog only in daytime IST: uploads at night got ~0 views (insights, 21-22 Nov)
    return out + (backlog[:1] if 10 <= now.hour < 21 else [])


QUOTA_HINTS = ("monthly limit", "exceed", "quota", "limit of", "remaining this period", "upgrade")


def mark_exhausted(st, prov):
    """Provider says its allowance is used up: pause it, re-probe every KK_PROBE_DAYS until its period resets."""
    u = st["_usage"].setdefault(month_key(), {}); u[prov] = max(u.get(prov, 0), caps().get(prov, 10 ** 9))
    st.setdefault("_blocked", {})[prov] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    save_state(st)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stills", nargs="*", type=float)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--stock", action="store_true", help="render upcoming reels ahead into R2")
    ap.add_argument("--stock-max", type=int, default=int(os.environ.get("KK_STOCK_PER_RUN", "3")))
    ap.add_argument("--stock-budget", type=float, default=float(os.environ.get("KK_STOCK_BUDGET_MIN", "60")))
    a = ap.parse_args()
    if a.stock:
        return stock_run(a.stock_max, a.stock_budget)
    st = load_state()

    if a.episode and a.check:  # a manual run of a named episode is always due
        with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
            gh.write(f"due=true\nlabel={a.episode} (manual)\n")
        print("Manual run:", a.episode); return
    if a.episode:
        ep = episodes()[a.episode]
        have = {l.get("platform") for l in st.get(ep["id"], {}).get("log", [])}
        platforms = [p for p in wanted_platforms() if p not in have]  # never post the same episode twice to a platform
        print("Already on:", sorted(have), "| posting to:", platforms)
        done, blocked = do_episode(ep, platforms, st, a)
        if not a.dry_run and a.stills is None and not done:
            sys.exit("Nothing was posted this run.")
        return

    hold = os.path.join(ROOT, "state", "hold.json")
    if os.path.exists(hold):   # posting paused on purpose (e.g. while a new visual style is being approved)
        print("Posting is on hold:", open(hold).read().strip())
        if a.check:
            with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh: gh.write("due=false\nlabel=on hold\n")
        return
    work_list = due_work(st)
    print(f"IST {now_ist():%Y-%m-%d %H:%M} | usage {month_key()}: {st['_usage'].get(month_key(), {})} | caps {caps()}")
    for e, m in work_list:
        print(f"  due: {e['id']} ({e['date']} {e.get('slot', 'pm')}) -> {m}")
    if a.check:
        with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
            gh.write(f"due={'true' if work_list else 'false'}\n")
            if work_list:
                e0, m0 = work_list[0]
                more = f" +{len(work_list) - 1} more" if len(work_list) > 1 else ""
                gh.write(f"label={e0['id']} -> {', '.join(m0)}{more}\n")
        print("Due now:", f"{work_list[0][0]['id']} -> {work_list[0][1]}" if work_list else "nothing")
        return
    if not work_list:
        print("Nothing due. All slots are posted (or waiting for free-plan capacity).")
        return

    # Work through the backlog oldest-first. One stuck platform never blocks the others:
    # a provider that reports its quota is used up is parked for the month and we move on.
    tried, posted, failed = set(), 0, 0
    for _ in range(int(os.environ.get("KK_MAX_EPISODES_PER_RUN", "3"))):
        work_list = [(e, m) for e, m in due_work(st) if e["id"] not in tried]
        if not work_list: break
        ep, platforms = work_list[0]; tried.add(ep["id"])
        if not viraj_ready(ep, st):
            print(f"::warning::{ep['id']}: no Viraj voice (needs a paid ElevenLabs plan), so it is not posted"); continue
        done, hard_fail = do_episode(ep, platforms, st, a)
        posted += len(done); failed += hard_fail
        if a.dry_run: break
    print(f"Run summary: posted {posted}, hard failures {failed}")
    if posted == 0 and failed:
        sys.exit("Nothing was posted this run.")


def do_episode(ep, platforms, st, a):
    from kk import tts, music, render, illus, scenes
    enrich(ep)
    print("\nEpisode:", ep["id"], ep["title"], "->", platforms)
    work = os.path.join(ROOT, "build", ep["id"]); os.makedirs(work, exist_ok=True)
    out = os.path.join(ROOT, "build", f"katha_kosh_{ep['id']}.mp4")
    puppet = os.environ.get("KK_LOOK", "puppet") == "puppet" and not ep.get("prebuilt")
    if ep.get("prebuilt") and not a.stills:
        out = os.path.join(ROOT, ep["prebuilt"])
    elif puppet and not a.dry_run and a.stills is None and stock_fetch(ep, work, out, None if st.get(ep["id"], {}).get("platforms") else "eleven"):
        print(f"Look: {look_name(ep)} (rendered ahead, from R2)")
    elif puppet:
        render_reel(ep, work, out)
        print("Look:", look_name(ep))
    else:
        models = os.environ.get("KK_MODELS", os.path.join(ROOT, "models"))
        fresh = now_ist() - slot_dt(ep) < datetime.timedelta(hours=6)
        if scenes.available() and (not illus.scene_paths(ep) or (fresh and not scenes.ready(ep))):
            try:
                scenes.prepare(ep)  # just-in-time art if the nightly job hasn't drawn it
            except Exception as e:
                print("Scene art unavailable, using classic look:", e)
        if illus.scene_paths(ep):
            render = illus; print("Look: illustrated scenes")
        if os.environ.get("KK_CAPTIONS", "hi") == "en":
            from kk import english
            english.ensure(ep, work)  # English on-screen captions, Hindi voice
        tts.synth(ep, work, models)
        if a.stills is not None:
            for p in render.render(ep, work, None, stills=a.stills or [3, 15, 30]): print("still:", p)
            print("Covers:", render.make_covers(ep, work))
            return [], 0
        music.mix(work, seed=sum(map(ord, ep["id"])))
        render.render(ep, work, out)
    covers = (None, None)
    if puppet:
        covers = (os.path.join(work, "cover_vertical.jpg"), os.path.join(work, "cover_landscape.jpg"))
    elif not ep.get("prebuilt"):
        covers = render.make_covers(ep, work)
    print("Video:", out)
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
        gh.write(f"video={out}\nepisode={ep['id']}\nbuild={work}\n")
    if a.dry_run:
        return [], 0

    from kk.publish import publish, build_caption
    key = os.environ.get("UPLOAD_POST_API_KEY")
    ig_h = os.environ.get("KK_IG_HANDLE", "@kathakosh_official"); yt_h = os.environ.get("KK_HANDLE", "@KathaKosh")
    done, errors, hard = [], [], 0
    early = ahead(ep)
    if early:
        print(f"Slot {slot_dt(ep):%d %b %H:%M} IST is ahead: scheduling on the provider for the exact time")
    for plat in platforms:
        cap = build_caption(ep, yt_h if plat == "youtube" else ig_h, plat=plat) + {"instagram": " #reels", "youtube": " #shorts"}.get(plat, "")
        ok = False; quota_only = True
        for prov in providers_for(plat):
            if not configured(prov):
                print(f"-- {plat}: {prov} not configured, skipping"); continue
            if not provider_has_room(st, prov):
                print(f"-- {plat}: {prov} monthly cap reached, skipping"); continue
            if not linked(st, prov, plat):
                print(f"-- {plat}: no {plat} account linked on {prov}, skipping"); continue
            if early and prov not in SCHEDULERS:
                print(f"-- {plat}: {prov} can't schedule, will post after the slot"); continue
            try:
                print(f"--> {plat} via {prov}"); pid = None   # the service's post id: studio/bucket_clean.py asks it whether the post went out
                if prov == "upload-post":
                    if not key: raise RuntimeError("UPLOAD_POST_API_KEY not set")
                    publish(ep, out, [plat], os.environ.get("UPLOAD_POST_USER", "default"), key,
                            cover=covers[0], ig_handle=ig_h, yt_handle=yt_h)
                elif prov == "zernio":
                    if not os.environ.get("ZERNIO_API_KEY"): raise RuntimeError("ZERNIO_API_KEY not set")
                    from kk import zernio
                    # the tall 9:16 cover on YouTube too: it cuts a Short's thumbnail to the 9:16 middle, so a wide one loses its text
                    pid = zernio.publish(ep, out, plat, cap, cover=covers[0],
                                   scheduled_for=slot_dt(ep) if early else None).get("_id")
                elif prov == "buffer" and plat == "instagram":   # Buffer's third free channel; leaves a Zernio seat for Kabhi Socha
                    from kk import buffer
                    pid = buffer.publish_instagram(public_link(ep, out), cap, channel="kath", due_at=slot_dt(ep) if early else None).split(":", 1)[1]
                elif prov == "meta" and plat == "instagram":
                    from kk import meta
                    meta.publish(ep, out, cap)
                elif prov == "telegram":
                    from kk import telegram
                    telegram.publish(ep, out, cap, cover=covers[0])
                elif prov == "threads":
                    from kk import threads
                    threads.publish(ep, out, cap)
                elif prov == "api" and plat == "youtube":
                    from kk import youtube   # our own YouTube access; no other service in between
                    pid = youtube.publish(ep, out, cap, cover=covers[0], publish_at=slot_dt(ep) if early else None)["id"]
                else:
                    raise RuntimeError(f"unknown provider {prov}")
                u = st["_usage"].setdefault(month_key(), {})
                if u.get(prov, 0) >= caps().get(prov, 10 ** 9):  # a probe went through: new billing period
                    u[prov] = 0; st.get("_blocked", {}).pop(prov, None)
                u[prov] = u.get(prov, 0) + 1
                rec = st.setdefault(ep["id"], {"platforms": []})
                rec["platforms"] = sorted(set(rec.get("platforms", [])) | {plat})
                at = slot_dt(ep).astimezone(datetime.timezone.utc) if early else datetime.datetime.now(datetime.timezone.utc)
                rec.setdefault("log", []).append({"platform": plat, "provider": prov, "at": at.isoformat(), **({"scheduled": True} if early else {}), **({"id": pid} if pid else {})})
                rec["posted_at"] = rec["log"][-1]["at"]
                save_state(st)  # save after every success so nothing is double-posted
                done.append(plat); ok = True; print(f"OK {plat} via {prov}")
                break
            except Exception as e:
                msg = f"{plat} via {prov} failed: {e}"; print("!!", msg); errors.append(msg)
                if "no connected" in str(e).lower() or "not connected" in str(e).lower():
                    st.setdefault("_unlinked", {})[f"{prov}:{plat}"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
                    save_state(st); print(f"   {plat} not linked on {prov}: rechecking in 24h")
                elif any(h in str(e).lower() for h in QUOTA_HINTS):
                    mark_exhausted(st, prov); print(f"   {prov} allowance used up: parked until next month")
                else:
                    quota_only = False
        if not ok and not quota_only:
            hard += 1
    if errors:
        print("\n".join(["Problems:"] + errors))
    return done, hard


# ---------------------------------------------------------------- 2D puppet render + render-ahead stock (R2)
def render_puppet(ep, work, out):
    """Approved look (21 Nov 2026): flat 2D cut-out puppets drawn in code (katha-puppet/), voice from kk.tts.
    Writes the reel to `out` and cover_vertical.jpg / cover_landscape.jpg to `work`."""
    from kk import tts
    tts.synth(ep, work, os.environ.get("KK_MODELS", os.path.join(ROOT, "models")))
    pdir = os.path.join(ROOT, "katha-puppet")
    subprocess.run([sys.executable, os.path.join(pdir, "prep.py"), ep["id"], "--work", work], check=True)
    r = ["npx", "remotion"]
    subprocess.run(r + ["render", "src/index.ts", "Katha", out, "--concurrency=100%", "--crf=20", "--log=error"], cwd=pdir, check=True)
    vc = os.path.join(work, "cover_vertical.jpg")
    subprocess.run(r + ["still", "src/index.ts", "Cover", vc, "--image-format=jpeg", "--jpeg-quality=92", "--log=error"], cwd=pdir, check=True)
    from PIL import Image
    im = Image.open(vc).convert("RGB"); bg = im.resize((1280, 2276)).crop((0, 600, 1280, 1320))
    bg.save(os.path.join(work, "cover_landscape.jpg"), quality=90)


def render_storybook(ep, work, out):
    """Video Type 4 (illustrated storybook). ep["storybook"] is a folder in productions/ that already holds the script,
    drawings and voice, so no voice service is called here. Writes the same files as render_puppet."""
    import shutil
    if subprocess.run(["node", "-e", "require('playwright')"], cwd=ROOT, stderr=subprocess.DEVNULL).returncode:
        subprocess.run(["npm", "install", "--no-save", "--no-package-lock", "--prefix", ".", "playwright@1.56.1"], cwd=ROOT, check=True,
                       env={**os.environ, "PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD": "1"})
    env = dict(os.environ)
    if os.path.exists("/usr/bin/google-chrome"):
        env.setdefault("CHROME_PATH", "/usr/bin/google-chrome")
    film = os.path.join(work, "film")
    subprocess.run(["bash", "studio/storybook2d/build.sh", ep["storybook"], film, "film"], cwd=ROOT, check=True, env=env)
    shutil.move(os.path.join(film, "film.mp4"), out)
    shutil.copy(os.path.join(ROOT, ep["storybook"], "voice", "timing.json"), os.path.join(work, "timing.json"))
    vc = os.path.join(work, "cover_vertical.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ep.get("cover_at", 1.0)), "-i", out, "-frames:v", "1", "-q:v", "2", vc], check=True)
    thumb = os.path.join(film, "thumb.jpg")   # the designed thumbnail; its two big lines sit in the upper third
    if os.path.exists(thumb): shutil.copy(thumb, vc)
    from PIL import Image
    top = 330 if os.path.exists(thumb) else 620
    im = Image.open(vc).convert("RGB"); bg = im.resize((1280, 2276)).crop((0, top, 1280, top + 720))
    bg.save(os.path.join(work, "cover_landscape.jpg"), quality=90)


def look_name(ep):
    if ep.get("film"): return "cartoon film"
    return "illustrated storybook" if ep.get("storybook") else "2D puppet"


def render_reel(ep, work, out):
    if ep.get("film"): raise RuntimeError(f"{ep['id']} is made by katha_kosh_betaal.yml and is not in the bucket yet")
    (render_storybook if ep.get("storybook") else render_puppet)(ep, work, out)


STOCK_CH = "kk"
STOCK_DAYS = float(os.environ.get("KK_STOCK_DAYS", "10"))
STOCK_VERSION = "1"   # bump when kk/tts.py or the voice settings change the sound, so stocked reels are made again


def stock_key(ep):
    """Everything that shows up in the reel (what prep.py reads, with the enriched CTA line) + the puppet code."""
    from studio import stock
    if ep.get("film"): return stock.film_key(ep["id"])
    if ep.get("storybook"):   # only the files a render reads, not the ones it writes (voice/track.json, voice/mix.m4a)
        film = [os.path.join(ep["storybook"], f) for f in ("index.html", "film.js", "script.json", "voice/voice.mp3", "voice/timing.json")]
        return stock.key_of({"storybook": ep["storybook"], "cover_at": ep.get("cover_at")}, STOCK_VERSION,
                            stock.tree_key(ROOT, film + ["studio/storybook2d", "assets/story_music"]))
    look = {k: ep.get(k) for k in ("segments", "title", "subtitle", "hero", "heroItem", "cta_title", "cta_line", "part",
                                   "series_name", "theme", "art", "cover", "palette")}
    return stock.key_of(look, STOCK_VERSION, os.environ.get("KK_TTS", ""),
                        stock.tree_key(os.path.join(ROOT, "katha-puppet"), ["src", "prep.py", "director.py", "bed.py"]))


def stock_files(work, out):
    return {"video.mp4": out, "cover_vertical.jpg": os.path.join(work, "cover_vertical.jpg"),
            "cover_landscape.jpg": os.path.join(work, "cover_landscape.jpg")}


def stock_fetch(ep, work, out, voice=None):
    from studio import stock
    return stock.fetch(STOCK_CH, ep["id"], stock_key(ep), stock_files(work, out), voice)


def viraj_ready(ep, st):
    """Every post uses the Viraj voice, never a stand-in (Rahul, 22 Dec 2026). True when this reel has his take or can get one.
    A reel already out on one platform goes to the others as it is."""
    if st.get(ep["id"], {}).get("platforms") or ep.get("prebuilt"):
        return True
    if ep.get("film"):
        from studio import stock
        m = stock.ready(STOCK_CH, ep["id"], stock.film_key(ep["id"])); return bool(m and m.get("voice") == "eleven")
    if ep.get("storybook"):
        p = os.path.join(ROOT, ep["storybook"], "voice", "timing.json")
        t = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
        return t.get("engine") == "eleven" and t.get("narrator") == "viraj"
    from studio import stock
    m = stock.ready(STOCK_CH, ep["id"], stock_key(enrich(dict(ep))))
    return bool(m and m.get("voice") == "eleven") or stock.paid_voice_ready("KK")


def stock_run(max_new, budget_min):
    """Render upcoming reels ahead (soonest first) into R2, so the posting runs only upload. studio/bucket_clean.py drops posted ones."""
    import time
    from studio import stock
    if not stock.can_write():
        print("R2 not configured: nothing to stock"); return
    if os.environ.get("KK_LOOK", "puppet") != "puppet":
        print("Stock only covers the 2D puppet look"); return
    st, now, t0 = load_state(), now_ist(), time.time()
    have = {ep: m for (_, ep), m in stock.listing(STOCK_CH).items()}
    eps = episodes(); order = sorted(eps.values(), key=slot_dt)
    todo = []
    for e in order:
        if e.get("prebuilt") or e.get("film") or e["id"] in st or not (now + LEAD + datetime.timedelta(hours=1) < slot_dt(e) <= now + datetime.timedelta(days=STOCK_DAYS)):
            continue
        if not e.get("opt") and not e.get("storybook") and slot_dt(e) - now > datetime.timedelta(hours=36):   # the nightly optimiser may still tighten the script
            continue
        todo.append(enrich(e))
    ready = [e["id"] for e in todo if have.get(e["id"], {}).get("key") == stock_key(e)]
    ready = [i for i in ready if have[i].get("voice") == "eleven"]   # a reel with a stand-in voice is never posted, so it is made again
    print(f"Katha Kosh stock: {len(ready)}/{len(todo)} upcoming reels ready (window {STOCK_DAYS:g} days)")
    made = 0
    for e in todo:
        if e["id"] in ready: continue
        if not viraj_ready(e, st):
            print(f"   {e['id']}: waits for the Viraj voice"); continue
        if made >= max_new or (time.time() - t0) / 60 > budget_min: break
        print(f"\n== stocking {e['id']} ({e['date']} {e.get('slot', 'pm')}) {e['title']}")
        work = os.path.join(ROOT, "build", e["id"]); os.makedirs(work, exist_ok=True)
        out = os.path.join(ROOT, "build", f"katha_kosh_{e['id']}.mp4")
        try:
            render_reel(e, work, out)
        except Exception as ex:
            print(f"::warning::{e['id']}: could not stock it: {str(ex)[:300]}"); continue
        engine = json.load(open(os.path.join(work, "timing.json"))).get("engine")
        if engine != "eleven":
            print(f"::warning::{e['id']}: voice came from {engine}, not stocking it; stopping this run"); break
        stock.put(STOCK_CH, e["id"], stock_key(e), stock_files(work, out), slot=slot_dt(e).isoformat(), title=e["title"], voice=engine)
        made += 1
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as gh:
        gh.write(f"made={made}\nready={len(ready) + made}\nupcoming={len(todo)}\n")


if __name__ == "__main__":
    main()
