"""Kabhi Socha: make and publish one YouTube Short.

  python kabhi-socha/ks_run.py --check            # writes due=, episode=, label= to $GITHUB_OUTPUT (stdlib only)
  python kabhi-socha/ks_run.py [--episode ID] [--dry-run]

Steps: voice (ElevenLabs Viraj, per scene, cached in assets/voice/ks_<id>) -> scene photos (Cloudflare FLUX)
-> mix (bed + whoosh/impact) -> Remotion render (video + cover thumbnail) -> bundle.social -> state.
"""
import argparse, datetime, glob, json, os, re, shutil, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(ROOT)
sys.path.insert(0, REPO)
STATE = os.path.join(ROOT, "state.json")
REM = os.path.join(ROOT, "remotion")
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
MAX_LATE = datetime.timedelta(hours=float(os.environ.get("KS_MAX_LATE_HOURS", "6")))   # older missed slots are moved to the end of the queue by the refill job (they lost their place at the posting service)
# GitHub often runs scheduled jobs hours late, so we make each Short early and let Buffer publish it at the exact slot.
LEAD = datetime.timedelta(hours=float(os.environ.get("KS_LEAD_HOURS", "20")))
QA_WAIT_BUDGET = int(os.environ.get("KS_QA_WAIT_BUDGET", "480"))   # seconds the image check may spend waiting out Gemini limits per run
_QA_WAITED = 0
STY = ", ultra realistic cinematic photograph, 9:16 vertical, shallow depth of field, rich color grade, high detail, no text, no watermark, no logo"


def episodes():
    return {e["id"]: e for e in (json.load(open(f)) for f in sorted(glob.glob(os.path.join(ROOT, "episodes", "*.json"))))}


def state():
    return json.load(open(STATE)) if os.path.exists(STATE) else {}


def slot(e):
    h, m = map(int, e.get("time_ist", "19:00").split(":"))
    return datetime.datetime.fromisoformat(e["date"]).replace(hour=h, minute=m, tzinfo=IST)


def reconcile(st):
    """A scheduled post can still fail later at the service. Drop failed ones so they get posted again; record the real
    link of the ones that went out."""
    from kk import buffer, bundle, zernio
    svc = {"zernio-scheduled": (zernio, "ZERNIO_API_KEY"), "buffer-scheduled": (buffer, "BUFFER_API_KEY"), "bundle-scheduled": (bundle, "BUNDLE_SOCIAL_API_KEY")}
    for k, v in list(st.items()):
        kind, _, pid = str(v.get("url", "")).partition(":")
        if kind not in svc or not v.get("slot") or not os.environ.get(svc[kind][1]):
            continue
        if datetime.datetime.fromisoformat(v.get("at") or v["slot"]) > datetime.datetime.now(IST) - datetime.timedelta(minutes=10):
            continue
        try:
            p = svc[kind][0].post_status(pid)
        except Exception as ex:
            print("   status error:", k, str(ex)[:120]); continue
        if p.get("status") == "error":
            print(f"   {k}: {kind} failed ({(p.get('error') or {}).get('message', '')[:120]}) -> will post again")
            del st[k]
        elif p.get("externalLink"):
            v["url"] = p["externalLink"]


# ---------------------------------------------------------------- which service posts which slot
# Two Shorts a day (5 PM and 8 PM IST since 24 Dec 2026: own numbers + Buffer study) on free plans:
#   Zernio          no post cap: carries both Shorts once Kabhi Socha's YouTube is one of its 2 free accounts.
#   Buffer          5 PM only: 1 YouTube post per channel per 24 h; one exactly 24 h later can already fail (21 Dec 2026),
#                   so posts stay 24 h 10 min apart: 5:00, 5:10, 5:20 ... up to BUFFER_DRIFT late.
#   bundle.social   20 posts per calendar month (UTC), but it refused YouTube on the Free plan on 16 Dec 2026: last resort.
# When none can take a slot, the Short waits and the refill job moves it to the end of the queue.
BUFFER_GAP = datetime.timedelta(hours=24, minutes=10)
BUFFER_DRIFT = datetime.timedelta(minutes=90)


def buffer_time(st, want):
    """The first time from `want` on (10-minute steps, at most BUFFER_DRIFT late) that is clear of every other Buffer post."""
    sent = []
    for v in st.values():
        if isinstance(v, dict) and v.get("provider") == "buffer" and v.get("slot"):
            at = datetime.datetime.fromisoformat(v.get("at") or v["slot"]); done = datetime.datetime.fromisoformat(v["posted_at"])
            sent.append(max(at, done))   # posted_at is later than the slot when a Short went out late
    t = want
    while t <= want + BUFFER_DRIFT:
        if all(abs(t - x) >= BUFFER_GAP for x in sent): return t
        t += datetime.timedelta(minutes=10)
    return None


def bundle_open(st):
    """False while this calendar month's free posts are used up."""
    b = st.get("_blocked", {}).get("bundle")
    return not b or b[:7] != datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m")


def zernio_open():
    global _ZERNIO
    if _ZERNIO is None:
        from kk import zernio
        _ZERNIO = bool(os.environ.get("ZERNIO_API_KEY")) and zernio.has_account("youtube", os.environ.get("KS_CHANNEL", "Kabhi"))
    return _ZERNIO


_ZERNIO = None


def route(st, e, now=None):
    """[(service, publish time)] to try for this Short, best first."""
    now = now or datetime.datetime.now(IST); want = max(slot(e), now); out = []
    for p in [x.strip() for x in os.environ.get("KS_PROVIDERS", "zernio,buffer,bundle").split(",") if x.strip()]:
        t = None
        if p == "zernio" and zernio_open(): t = want
        elif p == "buffer" and slot(e).hour < 18: t = buffer_time(st, want)   # an 8 PM post would push out the next 5 PM one
        elif p == "bundle" and bundle_open(st): t = want
        if t: out.append((p, t))
    return out


# Since 24 Dec 2026 every new Short is a 3D film (Rahul, 23 Dec 2026): productions/<id>/, made by the workflow "Kabhi Socha 3D · render",
# which puts the finished film in R2. Its episode file holds "film": true and the title; photo episodes are parked in episodes_photo/.
# plan.json: "order" = films in posting order, "slots" = [[from date, [times]], ...]. Every slot takes the next film that is
# finished, so a film that is late never blocks the queue; a slot with no finished film stays empty.
PLAN = os.path.join(ROOT, "plan.json")


def next_slots(st, now):
    """Open slots from now on, inside the time we may hand a film to the posting service."""
    rules = sorted(json.load(open(PLAN, encoding="utf-8"))["slots"]); taken = {v.get("slot") for v in st.values() if isinstance(v, dict)}
    for d in range(-1, 3):
        day = (now + datetime.timedelta(days=d)).date().isoformat()
        for hm in next((times for since, times in reversed(rules) if since <= day), []):
            at = slot({"date": day, "time_ist": hm})
            if at - LEAD <= now <= at + MAX_LATE and at.isoformat() not in taken: yield day, hm


def due(st, now=None):
    now = now or datetime.datetime.now(IST)
    from studio import stock
    eps = episodes(); left = [eps[i] for i in json.load(open(PLAN, encoding="utf-8"))["order"] if i in eps and i not in st]
    for day, hm in next_slots(st, now):
        e = next((x for x in left if stock.ready(STOCK_CH, x["id"], stock_key(x))), None)
        if not e:
            print(f"   {day} {hm}: no finished 3D film, this slot stays empty"); return None
        e = {**e, "date": day, "time_ist": hm}
        if route(st, e, now): return e
        print(f"   {day} {hm}: no service has room for this slot")
    return None


def gh_out(**kv):
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as f:
        for k, v in kv.items(): f.write(f"{k}={v}\n")


# ---------------------------------------------------------------- voice
# Each topic gets the Viraj profile that fits its mood, so the channel never sounds the same every day.
VOICES = {
    "energetic": "FmBhnvP58BK0vz65OOj7",  # Viraj - Energetic & Clear Hindi Narrator (tech, vehicles, how-it-works)
    "mystery":   "K24eC7JpUgk8zMtQYrpV",  # Viraj - Suspense Stories ka Badshah (planes, secrets, "what if")
    "curious":   "pHG3exaXQt8bmTWbaVOs",  # Viraj - Viral Ad & Content Voice (home, food, everyday)
}
KS_MODEL = os.environ.get("KS_ELEVEN_MODEL", "eleven_turbo_v2_5")  # half the credits of multilingual v2


# The ElevenLabs plan is shared with Katha Kosh and Big Head Tales. Rendering ahead stops when Kabhi Socha has used this many
# credits in 30 days (a Short takes about 180); a Short that is due to be posted still gets its voice.
VOICE_BUDGET = float(os.environ.get("KS_VOICE_BUDGET", "8000"))


def voice_dir(e):
    return os.path.join(REPO, "assets", "voice", "ks_" + e["id"])


def note_credits(e, used):
    """One small file per Short, next to its cached voice, so parallel runs never edit the same file."""
    p = os.path.join(voice_dir(e), "credits.json"); os.makedirs(voice_dir(e), exist_ok=True)
    old = json.load(open(p)) if os.path.exists(p) else []
    json.dump(old + [{"day": datetime.date.today().isoformat(), "credits": round(used)}], open(p, "w"))


def voice_spent(days=30):
    import glob
    since = (datetime.date.today() - datetime.timedelta(days=days)).isoformat()
    return sum(x["credits"] for p in glob.glob(os.path.join(REPO, "assets", "voice", "ks_*", "credits.json")) for x in json.load(open(p)) if x["day"] >= since)


def voice(e, work):
    """Whole script in ONE take, so tone and pitch stay the same from hook to CTA. Scene timings come from the word alignment."""
    import numpy as np, soundfile as sf
    from kk import tts
    tts.EL_STORY = {"stability": 0.5, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True, "speed": 1.05}
    SR = 48000
    says = [sc["say"] for sc in e["scenes"]]
    tts.EL_MODEL = KS_MODEL
    tts.EL_VOICE = VOICES.get(e.get("mood"), VOICES["curious"])
    print("   voice:", e.get("mood", "curious"), tts.EL_VOICE, KS_MODEL)
    text = " ".join(says)
    tts.EL_TASK = "KS"
    from studio.voice import eleven
    before = eleven.SPENT.get("KS", 0)
    try:   # no other voice ever stands in (Rahul, 22 Dec 2026): the Short waits, and a later run tries again
        mp3, b = tts._eleven_cached({"id": "ks_" + e["id"]}, 0, text, None, None, work, hook=False)
    except Exception as ex:
        print(f"::error::{e['id']}: no Viraj voice from ElevenLabs, so this Short waits: {str(ex)[:200]}"); raise
    finally:
        if eleven.SPENT.get("KS", 0) > before: note_credits(e, eleven.SPENT["KS"] - before)
    wav = os.path.join(work, "v.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", mp3, "-ar", str(SR), "-ac", "1", wav], check=True)
    a, _ = sf.read(wav)
    lead = 0.12
    v = np.concatenate([np.zeros(int(lead * SR)), a, np.zeros(int(0.8 * SR))])
    sf.write(os.path.join(work, "vo.wav"), v, SR)
    counts = [len(x.split()) for x in says]
    words, bounds, k = [], [], 0
    for i, n in enumerate(counts):
        chunk = b[k:k + n]; k += n
        for w, t0, t1 in chunk: words.append({"w": w, "t": round(t0 + lead, 3), "scene": i})
        if chunk: bounds.append((chunk[0][1] + lead, chunk[-1][2] + lead))
        else: bounds.append((bounds[-1][1] if bounds else lead, bounds[-1][1] if bounds else lead))
    return words, bounds, len(v) / SR


# ---------------------------------------------------------------- images
def matches(im, want):
    """Gemini vision gate for every scene photo: on topic, clean and safe. (ok, issue).
    BLOCKS when the check can't run: an unchecked image is never posted."""
    import base64, io, requests
    key = os.environ.get("GEMINI_API_KEY")
    if not key: return False, "image check unavailable (no GEMINI_API_KEY)"
    b = io.BytesIO(); r = im.copy(); r.thumbnail((576, 1024)); r.convert("RGB").save(b, "JPEG", quality=85)
    q = ("You check stock photos for a family-friendly Hindi explainer Short. The photo should show: " + want +
         ". Judge only whether the MAIN object is clearly shown; small details (exact count of parts, motion, labels, a person "
         "mentioned in the description) don't matter. Reject if ANY of these: the main object is missing or a different object; any visible text, logo or watermark; "
         "it looks broken; any sexual, suggestive or revealing content, swimwear/lingerie, glamour or model-style posing; "
         "any person who is not needed for the scene (object scenes must have no people); violence, gore or anything unsafe for kids. "
         'Reply JSON only: {"ok": true} or {"ok": false, "issue": "<short>"}')
    body = {"contents": [{"parts": [{"text": q}, {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(b.getvalue()).decode()}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    global _QA_WAITED
    for rnd in range(3):   # free Gemini keys mostly hit a per-MINUTE limit: wait it out instead of failing the Short
        for m in _gem_models():
            try:
                resp = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key}", json=body, timeout=60)
                if resp.ok:
                    d = json.loads(resp.json()["candidates"][0]["content"]["parts"][0]["text"]); return d.get("ok") is True, d.get("issue", "")
                print("   qa", m, resp.status_code)
            except Exception as ex:
                print("   qa error:", str(ex)[:100])
        wait = (30, 65)[rnd] if rnd < 2 else 0
        if not wait or _QA_WAITED + wait > QA_WAIT_BUDGET: break
        print(f"   qa: every model busy, waiting {wait}s"); time.sleep(wait); _QA_WAITED += wait
    return False, "image check unavailable (Gemini busy/out of quota)"


def images(e, pub):
    """One photo per scene, generated fresh from that scene's own prompt, checked that it actually shows the topic."""
    from kk import scenes
    d = os.path.join(pub, "img"); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    base = sum(map(ord, e["id"])) % 997
    reused = False
    for i, s in enumerate(e["scenes"]):
        best = None
        prompts = [s["img"], re.sub(r"\b(hand|hands|finger|fingers|person|man|woman|people|child|blood|knife|pin|password|card)\b", "", s["img"], flags=re.I)
                   + ", object close-up, no people", f"{e['title']} concept, clean product photo, no people"]
        for k in range(3):
            im = None
            for pr in prompts[k:] + prompts[:k]:   # if the image filter flags a prompt, fall back to a safer wording
                try:
                    im = scenes.draw(pr + STY, 7000 + base + i * 13 + k * 101); used_pr = pr; break
                except RuntimeError as ex:
                    print(f"  image {i}: prompt refused ({str(ex)[:90]}), trying safer wording")
            if im is None:
                continue
            ok, issue = matches(im, used_pr)   # judged against the prompt it was drawn from; only an image that PASSED the check is ever used
            print(f"  image {i} try {k + 1}: {'ok' if ok else 'redraw - ' + issue}")
            if ok: best = im; break
        if best is None and i > 0 and not reused:   # at most one scene may reuse the previous (approved) photo
            reused = True
            shutil.copy(os.path.join(d, f"{i - 1:02d}.jpg"), os.path.join(d, f"{i:02d}.jpg")); continue
        if best is None: raise RuntimeError(f"scene {i}: no image passed the on-topic/safety check, not posting")
        best.convert("RGB").save(os.path.join(d, f"{i:02d}.jpg"), quality=93)
    missing = [i for i in range(len(e["scenes"])) if not os.path.exists(os.path.join(d, f"{i:02d}.jpg"))]
    if missing: raise RuntimeError(f"scene images missing: {missing}")


# ---------------------------------------------------------------- mix
def mix(work, pub, dur, cuts, punches):
    import numpy as np, soundfile as sf
    sr = 48000; n = int(dur * sr); t = np.arange(n) / sr; rng = np.random.default_rng(3)
    V = np.zeros(n); vo, _ = sf.read(os.path.join(work, "vo.wav")); V[:min(n, len(vo))] = vo[:n]
    def env(L, a=.005, d=1.): x = np.arange(L) / sr; return np.minimum(1, x / a) * np.exp(-x * d)
    def add(buf, at, sig, g=1.):
        s = int(at * sr); L = min(len(sig), n - s)
        if L > 0 and s >= 0: buf[s:s + L] += sig[:L] * g
    bed = np.zeros(n); beat = 60 / 96
    chords = [[146.8, 220, 293.7, 370], [123.5, 185, 246.9, 311.1], [110, 164.8, 220, 277.2], [130.8, 196, 261.6, 329.6]]
    for i in range(int(dur / (beat / 2))):   # light marimba-like pluck, no kick drum
        at = i * beat / 2; f0 = chords[(i // 8) % 4][i % 4] * 2; L = int(.5 * sr); x = np.arange(L) / sr
        add(bed, at, (np.sin(2 * np.pi * f0 * x) + .25 * np.sin(4 * np.pi * f0 * x)) * env(L, .004, 7), .07)
    for j, f in enumerate((146.8, 220, 293.7)):   # soft warm pad
        bed += np.sin(2 * np.pi * f * t + j) * .01 * (1 + .3 * np.sin(2 * np.pi * t / 6 + j))
    sfx = np.zeros(n)
    for c in cuts:   # very soft air swish on cuts
        m = int(.35 * sr); x = np.arange(m) / sr; w = np.convolve(rng.standard_normal(m), np.ones(160) / 160, "same")
        add(sfx, c - .18, w * np.sin(np.pi * x / .35) ** 2, .12)
    act = np.convolve((np.abs(V) > .02).astype(float), np.ones(int(.25 * sr)) / (.25 * sr), "same")
    out = V + bed * (1 - .5 * np.clip(act * 3, 0, 1)) * .8 + sfx
    out *= np.clip((dur - t) / .6, 0, 1); out /= max(1, np.abs(out).max() / .95)
    sf.write(os.path.join(work, "mix_raw.wav"), out, sr)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(work, "mix_raw.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", "48000", os.path.join(pub, "mix.wav")], check=True)


# ---------------------------------------------------------------- props for the Remotion template
def props(e, words, bounds, dur):
    zooms = [((1.3, 1.12), (0, 0)), ((1.05, 1.25), (40, 0)), ((1.2, 1.08), (0, -30)), ((1.08, 1.24), (-40, 0)), ((1.25, 1.1), (0, 30))]
    shots, cuts, punches = [], [], []
    for i, (s, (a, b)) in enumerate(zip(e["scenes"], bounds)):
        a0 = 0 if i == 0 else a - 0.14
        b0 = bounds[i + 1][0] - 0.14 if i + 1 < len(bounds) else dur
        z, pan = zooms[i % len(zooms)]
        sh = {"img": f"{i:02d}", "a": round(a0, 3), "b": round(b0, 3), "zoom": list(z), "pan": list(pan)}
        last = i == len(e["scenes"]) - 1
        if last: sh.update(end=True, zoom=[1.1, 1.0], tint="rgba(10,16,48,.35)")
        if s.get("badge"): sh.update(badge=s["badge"], color=s.get("color", "coral"), shake=False); punches.append(a0 + .6)
        if s.get("title"): sh.update(title=s["title"], sub=s.get("sub")); punches.append(a0 + .6)
        if s.get("chips"):
            n = len(s["chips"]); span = max(1.2, (b - a) - 1.0)
            sh["chips"] = [{"text": c, "t": round(a + 0.5 + k * span / n, 3)} for k, c in enumerate(s["chips"])]
        shots.append(sh)
        if i: cuts.append(a0)
    key = set()
    for s in e["scenes"]:
        for txt in [s.get("badge", ""), s.get("title", "")] + s.get("chips", []):
            key |= {re.sub(r"[^\wऀ-ॿ]", "", w) for w in txt.split() if len(w) > 2}
    caps, cur = [], []
    def flush():
        if cur: caps.append({"words": [{"w": w["w"], "t": w["t"], "hi": re.sub(r"[^\wऀ-ॿ]", "", w["w"]) in key or w["w"].endswith("?")} for w in cur]})
    for w in words:
        if cur and (len(cur) >= 3 or w["scene"] != cur[-1]["scene"] or re.search(r"[,।?!]$", cur[-1]["w"])):
            flush(); cur = []
        cur.append(w)
    flush()
    for k, c in enumerate(caps):
        c["start"] = c["words"][0]["t"]; c["end"] = caps[k + 1]["words"][0]["t"] if k + 1 < len(caps) else dur - 0.3
    cover_img = f"{e.get('cover_scene', 0):02d}"
    return {"dur": round(dur, 3), "shots": shots, "captions": caps, "cover": {"q": e["cover"], "img": cover_img}, "coverHold": 0.7}, cuts, punches


def public_link(e, mp4):
    try:
        from studio import stock   # a stocked Short is already on a public URL Buffer can fetch
        m = stock.ready(STOCK_CH, e.get("id", ""), stock_key(e)) if e.get("scenes") else None
        if m:
            return stock.url(STOCK_CH, e["id"], "video.mp4", m)
    except Exception as ex:
        print("  stock link unavailable:", str(ex)[:120])
    if os.environ.get("MEDIA_REPO_TOKEN"):
        from kk import media_host
        return media_host.public_url({"id": "ks-" + e["id"], "title": e["title"]}, mp4)
    from kk import temp_host
    if os.environ.get("BUNDLE_SOCIAL_API_KEY"):   # upload-only (no post), gives a public CDN link; does not use post quota
        try:
            from kk import bundle
            up = bundle.upload(mp4, bundle.team_for("YOUTUBE", os.environ.get("KS_CHANNEL", "Kabhi")))
            url = up.get("url") or up.get("publicUrl")
            print("  bundle upload ->", {k: v for k, v in up.items() if k in ("id", "url", "publicUrl", "type")})
            if url and temp_host._ok(url): return url
        except Exception as ex:
            print("  bundle host failed:", str(ex)[:200])
    return temp_host.public_url(mp4)


def render(pub, prop_path, out_mp4, out_cover):
    env = dict(os.environ)
    base = ["npx", "remotion"]
    br = os.environ.get("KS_BROWSER")
    extra = [f"--browser-executable={br}"] if br else []
    subprocess.run(base + ["render", "src/index.ts", "Short", out_mp4, f"--props={prop_path}", "--concurrency=100%", "--crf=20", "--log=error"] + extra, cwd=REM, check=True, env=env)
    subprocess.run(base + ["still", "src/index.ts", "Cover", out_cover, f"--props={prop_path}", "--image-format=jpeg", "--jpeg-quality=92", "--log=error"] + extra, cwd=REM, check=True, env=env)


def make(e, work, mp4, cover):
    """Voice -> photos -> mix -> Remotion: the finished Short and its cover."""
    pub = os.path.join(REM, "public")
    words, bounds, dur = voice(e, work); print(f"  voice {dur:.1f}s, {len(words)} words")
    images(e, pub)
    p, cuts, punches = props(e, words, bounds, dur)
    mix(work, pub, dur, cuts, punches)
    pp = os.path.join(work, "props.json"); json.dump(p, open(pp, "w"), ensure_ascii=False)
    render(pub, pp, mp4, cover); print("  rendered", mp4)
    shutil.copytree(os.path.join(pub, "img"), os.path.join(work, "scenes"), dirs_exist_ok=True)


# ---------------------------------------------------------------- render ahead (stock in R2)
STOCK_CH = "ks"
STOCK_DAYS = float(os.environ.get("KS_STOCK_DAYS", "30"))
STOCK_VERSION = "1"   # bump when ks_run's voice/image/mix code changes the picture or sound, so stocked Shorts are made again


def stock_key(e):
    if e.get("film"): return "film:" + e["id"]   # the finished film in R2 is the only copy; a new render replaces it
    from studio import stock
    look = {k: e.get(k) for k in ("scenes", "cover", "cover_scene", "mood", "title")}
    return stock.key_of(look, STOCK_VERSION, KS_MODEL, stock.tree_key(REM, ["src"]))


def stock_run(max_new, budget_min):
    """Render upcoming Shorts that aren't stocked yet (soonest first) and keep them in R2; drop posted ones."""
    from studio import stock
    if not stock.can_write():
        print("R2 not configured: nothing to stock"); return
    st, now, t0 = state(), datetime.datetime.now(IST), time.time()
    have = {ep: m for (_, ep), m in stock.listing(STOCK_CH).items()}
    eps = episodes()
    for ep_id, m in have.items():   # posted (kept 2 days as a fallback copy) or retired: free the space
        posted = st.get(ep_id, {}).get("posted_at")
        old = posted and datetime.datetime.fromisoformat(posted) < datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)
        if old or (ep_id not in eps and not str(m.get("key", "")).startswith("film:")):   # a 3D film can arrive before its episode file
            stock.delete(STOCK_CH, ep_id)
    todo = [e for e in sorted((x for x in eps.values() if not x.get("film")), key=slot) if e["id"] not in st
            and now + LEAD + datetime.timedelta(hours=1) < slot(e) <= now + datetime.timedelta(days=STOCK_DAYS)]
    ready = [e for e in todo if have.get(e["id"], {}).get("key") == stock_key(e)
             and have[e["id"]].get("voice", "eleven") == "eleven"]   # one stocked with the old free voice is made again
    print(f"Kabhi Socha stock: {len(ready)}/{len(todo)} upcoming Shorts ready (window {STOCK_DAYS:g} days)")
    made = 0
    for e in todo:
        if e in ready: continue
        if made >= max_new or (time.time() - t0) / 60 > budget_min: break
        if voice_spent() >= VOICE_BUDGET and not any(f.endswith(".mp3") for f in (os.listdir(voice_dir(e)) if os.path.isdir(voice_dir(e)) else [])):
            print(f"::warning::Kabhi Socha has used its {VOICE_BUDGET:g} ElevenLabs credits for these 30 days: no new voices ahead of time"); break
        print(f"== stocking {e['id']}  ({e['date']} {e.get('time_ist')})  {e['title']}")
        work = os.path.join(REPO, "build", "ks_" + e["id"]); os.makedirs(work, exist_ok=True)
        mp4, cover = os.path.join(work, e["id"] + ".mp4"), os.path.join(work, "cover.jpg")
        from kk import scenes
        if scenes._CF_OUT[0]:   # today's free Cloudflare image allowance is used up: wait for tomorrow's, don't burn the fallbacks
            print("Cloudflare image allowance used up for today: stopping, the next runs continue"); break
        try:
            make(e, work, mp4, cover)
        except Exception as ex:
            # usually the free image/check quotas (Cloudflare, Gemini): stop here so the next runs (every 2 h) retry
            print(f"::warning::{e['id']}: could not stock it: {str(ex)[:300]}"); break
        stock.put(STOCK_CH, e["id"], stock_key(e), {"video.mp4": mp4, "cover.jpg": cover}, slot=slot(e).isoformat(), title=e["title"], voice="eleven")
        made += 1
    gh_out(made=made, ready=len(ready) + made, upcoming=len(todo))


def cancel(st, ep_id):
    """Take a scheduled Short back from Zernio before its slot, and forget it, so its slot is free again."""
    from kk import zernio
    v = st.get(ep_id) or sys.exit(f"{ep_id} is not in state.json")
    kind, _, pid = v["url"].partition(":")
    if kind != "zernio-scheduled": sys.exit(f"{ep_id}: only a Short still scheduled on Zernio can be taken back ({v['url'][:60]})")
    key = os.environ["ZERNIO_API_KEY"]; r = zernio._req("GET", f"/posts/{pid}", key=key); p = r.get("post", r)
    if str(p.get("status")).lower() != "scheduled": sys.exit(f"{ep_id}: Zernio says {p.get('status')}, nothing cancelled")
    zernio._req("DELETE", f"/posts/{pid}", key=key)
    del st[ep_id]; json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1); print("cancelled", ep_id, v["slot"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true"); ap.add_argument("--episode"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--stock", action="store_true", help="render upcoming Shorts ahead into R2")
    ap.add_argument("--stock-max", type=int, default=int(os.environ.get("KS_STOCK_PER_RUN", "1")))
    ap.add_argument("--stock-budget", type=float, default=float(os.environ.get("KS_STOCK_BUDGET_MIN", "70")))
    ap.add_argument("--cancel", help="take back a Short that Zernio has scheduled but not published yet")
    a = ap.parse_args()
    if a.stock:
        return stock_run(a.stock_max, a.stock_budget)
    st = state()
    if a.cancel: return cancel(st, a.cancel)
    if a.episode == "buffer-check":
        from kk import buffer
        for c in buffer.channels(): print("buffer channel:", c["service"], c.get("displayName") or c.get("name"), c["id"])
        print("media host token set:", bool(os.environ.get("MEDIA_REPO_TOKEN")))
        for k, v in st.items():   # status of every Short handed to Buffer
            if str(v.get("url", "")).startswith("buffer-scheduled:"):
                try:
                    print("buffer post", k, json.dumps(buffer.post_status(v["url"].split(":", 1)[1]), ensure_ascii=False)[:400])
                except Exception as ex:
                    print("buffer post", k, "status error:", str(ex)[:300])
        gh_out(due="false", label="buffer check"); return
    if a.episode == "stats":   # engagement via Buffer / bundle.social
        import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(ROOT) if os.path.basename(ROOT)=="kabhi-socha" else ROOT, "tools", "ks_stats.py")])
        gh_out(due="false", label="stats"); return
    if a.episode == "buffer-test":   # post the committed test clip as PRIVATE via Buffer, end to end
        from kk import buffer
        link = public_link({"id": "test", "title": "test"}, os.path.join(ROOT, "out", "01_biscuit.mp4")); print("hosted at", link)
        print("posted (private):", buffer.publish_youtube(link, "Buffer test (private)", "pipeline test", channel="Kabhi", privacy="private"))
        gh_out(due="false", label="buffer test"); return
    if a.episode == "refill":        # handled by the refill job
        gh_out(due="false", label="topic refill"); return
    reconcile(st)
    e = episodes()[a.episode] if a.episode else due(st)
    if e and a.episode and e.get("film"):   # by hand: posted now
        now = datetime.datetime.now(IST); e = {**e, "date": now.date().isoformat(), "time_ist": f"{now:%H:%M}"}
    if a.check:
        if e and a.episode and e["id"] in st and not a.dry_run:
            print(f"{e['id']} already posted: {st[e['id']].get('url')}"); e = None
        gh_out(due="true" if e else "false", episode=e["id"] if e else "", label=(e["title"].replace(" #shorts", "") if e else "nothing due"))
        print("due:", e["id"] if e else "nothing"); return
    if not e: print("nothing due"); return
    print(f"== {e['id']}  ({e['date']} {e.get('time_ist')})  {e['title']}")
    work = os.path.join(REPO, "build", "ks_" + e["id"])
    os.makedirs(work, exist_ok=True)
    mp4, cover = os.path.join(work, e["id"] + ".mp4"), os.path.join(work, "cover.jpg")
    stocked = False
    if not a.dry_run:
        from studio import stock   # rendered ahead by the stock workflow: just upload it
        stocked = stock.fetch(STOCK_CH, e["id"], stock_key(e), {"video.mp4": mp4, "cover.jpg": cover}, "eleven")
    if not stocked and e.get("film"):
        raise RuntimeError(f"{e['id']}: the 3D film is not in R2; render it with the workflow 'Kabhi Socha 3D · render'")
    if not stocked:
        make(e, work, mp4, cover)
    gh_out(video=mp4, cover=cover, episode=e["id"], scenes=os.path.join(work, "scenes"))
    if a.dry_run: print("  dry run: not posting"); return
    url, used, at, errs = None, None, None, []
    now = datetime.datetime.now(IST)
    for prov, t in (route(st, e, now) if not a.episode else [(p, now) for p in (["zernio"] if zernio_open() else []) + ["buffer", "bundle"]]):
        try:
            ahead = t - datetime.datetime.now(IST) > datetime.timedelta(minutes=10)
            if prov == "zernio":
                from kk import zernio
                res = zernio.publish({"yt_title": e["title"], "tags": e.get("tags", [])}, mp4, "youtube", e["description"], cover=cover,
                                     scheduled_for=t if ahead else None, account=os.environ.get("KS_CHANNEL", "Kabhi"), category="27", extra_tags=())
                url = f"zernio-scheduled:{res['_id']}" if ahead else next((x["platformPostUrl"] for x in res.get("platforms", []) if x.get("platformPostUrl")), f"zernio-scheduled:{res['_id']}")
            elif prov == "buffer" and os.environ.get("BUFFER_API_KEY"):
                from kk import buffer
                link = public_link(e, mp4)
                pub_args = dict(channel=os.environ.get("KS_CHANNEL", "Kabhi"), due_at=t if ahead else None)
                try:
                    url = buffer.publish_youtube(link, e["title"], e["description"], **pub_args)
                except Exception as ex:
                    if not buffer.transient(ex): raise
                    from kk import temp_host   # Buffer times out fetching the video: hand it a copy on another host
                    print("  buffer kept timing out, trying again with the video on another host:", str(ex)[:120])
                    url = buffer.publish_youtube(temp_host.public_url(mp4), e["title"], e["description"], **pub_args)
            elif prov == "bundle" and os.environ.get("BUNDLE_SOCIAL_API_KEY"):
                from kk import bundle
                url = bundle.publish_youtube(mp4, e["title"], e["description"], channel=os.environ.get("KS_CHANNEL", "Kabhi"), cover=cover,
                                             due_at=t if ahead else None)
            else:
                continue
            if ahead: print(f"  scheduled on {prov} for {t:%d %b %H:%M} IST")
            used, at = prov, t; break
        except Exception as ex:
            errs.append(f"{prov}: {ex}"); print("  !!", prov, "failed:", str(ex)[:300])
            if prov == "bundle" and any(h in str(ex).lower() for h in ("monthly", "quota", "limit of", "exceed", "upgrade", "remaining this period", "free plan")):
                st.setdefault("_blocked", {})[prov] = datetime.datetime.now(datetime.timezone.utc).isoformat(); json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)
    if not url and any("maximum number of posts" in x for x in errs):   # YouTube's cap via Buffer: not a pipeline failure
        print("::warning::Buffer: today's YouTube post is already scheduled; this Short waits for the next free slot"); return
    if not url and errs and not a.episode and slot(e) - datetime.datetime.now(IST) > RETRY_AHEAD and all(_transient(x) for x in errs):
        # Only network/timeouts, and hours to go: the next run (every 4 h at most) posts it in time. Not a failure yet.
        print(f"::warning::{e['id']}: publishing hit a temporary error, the next run will retry before {slot(e):%d %b %H:%M} IST: " + " | ".join(errs)[:300])
        return
    if not url:
        raise RuntimeError("all providers failed: " + " | ".join(errs))
    st[e["id"]] = {"url": url, "slot": slot(e).isoformat(), "at": at.isoformat(timespec="minutes"), "posted_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "provider": used}
    json.dump(st, open(STATE, "w"), ensure_ascii=False, indent=1)
    print("  POSTED", url)


RETRY_AHEAD = datetime.timedelta(hours=float(os.environ.get("KS_RETRY_AHEAD_HOURS", "5")))


def _transient(err):
    from kk.buffer import transient
    return transient(err) and not any(h in str(err).lower() for h in ("maximum number of posts", "quota", "free plan", "monthly"))


def _gem_models():
    try:
        from kk.gem import models
    except ImportError:
        import sys as _s; _s.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__)))); from kk.gem import models
    return models()


if __name__ == "__main__":
    main()

