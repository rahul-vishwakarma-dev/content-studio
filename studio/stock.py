"""Ready-made videos kept in Cloudflare R2 ahead of their slot, so a scheduled post only has to upload.

Naming in the bucket (R2_BUCKET, default big-head-tales-videos), the same for every channel:
  stock/<channel>/<episode>/<channel>__<episode>__made-<YYYYMMDD-HHMM>ist.mp4           the video
  stock/<channel>/<episode>/<channel>__<episode>__made-<YYYYMMDD-HHMM>ist__thumb*.jpg   its thumbnails
  stock/<channel>/<episode>/meta.json    title, post slot, made time, voice; written LAST, so its presence means the set is complete
<channel> is katha-kosh, kabhi-socha, big-head-tales or oops-ahoy; <episode> is the episode id and names the topic (n09_agastya).
The post slot lives in meta.json, not in the name, because a post can be moved after the video was made.
Callers keep short names (video.mp4, cover.jpg ...); meta.json's "names" maps them to the files above.
Sets made before 22 Dec 2026 use stock/kk|ks/<episode>/video.mp4; they are still read, and `tidy` renames them.

meta.json carries a "key": a hash of everything that changes the picture or sound (episode text, render code version).
A post uses a stocked video only when the key still matches, otherwise it renders as before. Nothing here is required:
without the R2 settings every function returns "no stock" and the channels work exactly as they did.

The bucket stays under LIMIT: every upload is checked first (make_room), and films leave once they are live (studio/bucket_clean.py).

Writing (stock jobs) needs R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY (+ boto3).
Reading (post jobs) only needs R2_PUBLIC_BASE: files are fetched from the public bucket URL.

  python -m studio.stock list                everything in the bucket, by channel and post slot
  python -m studio.stock tidy                rename old-style sets that are not posted or scheduled yet
  python -m studio.stock delete <channel> <episode>
"""
import datetime, glob, hashlib, json, os, sys

BUCKET = os.environ.get("R2_BUCKET", "big-head-tales-videos")
LIMIT = float(os.environ.get("R2_LIMIT_GB", "9.5")) * 1e9   # Cloudflare is free up to 10 GB; the rest is for uploads running at the same time
CTYPES = {".mp4": "video/mp4", ".jpg": "image/jpeg", ".png": "image/png", ".json": "application/json"}

CHANNELS = {"kk": "katha-kosh", "ks": "kabhi-socha", "bht": "big-head-tales", "oa": "oops-ahoy"}
SUFFIX = {"video.mp4": ".mp4", "cover.jpg": "__thumb.jpg", "thumbnail.jpg": "__thumb.jpg",
          "cover_vertical.jpg": "__thumb-vertical.jpg", "cover_landscape.jpg": "__thumb-landscape.jpg"}
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def can_read():
    return bool(os.environ.get("R2_PUBLIC_BASE"))


def can_write():
    return all(os.environ.get(k) for k in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_PUBLIC_BASE"))


def _client():
    import boto3
    return boto3.client("s3", endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
                        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")


def prefix(channel, ep_id):
    return f"stock/{CHANNELS.get(channel, channel)}/{ep_id}/"


def old_prefix(channel, ep_id):
    return f"stock/{channel}/{ep_id}/"


def file_name(channel, ep_id, name, made):
    """The full name of a stocked file. made = aware datetime of the render."""
    stamp = made.astimezone(IST).strftime("%Y%m%d-%H%M")
    return f"{CHANNELS.get(channel, channel)}__{ep_id}__made-{stamp}ist{SUFFIX.get(name, '__' + name)}"


def url(channel, ep_id, name, m=None):
    """Public address of one file. m = the set's meta (looked up when not given)."""
    m = m or meta(channel, ep_id) or {}
    return os.environ["R2_PUBLIC_BASE"].rstrip("/") + "/" + m.get("_dir", prefix(channel, ep_id)) + m.get("names", {}).get(name, name)


def key_of(*parts):
    """Stable hash of JSON-able parts (episode dict, code version...)."""
    h = hashlib.sha256()
    for p in parts:
        h.update(json.dumps(p, sort_keys=True, ensure_ascii=False).encode()); h.update(b"\0")
    return h.hexdigest()[:16]


def film_key(ep_id):
    """Key of a film made by its own workflow and never rendered again at posting time (Katha Kosh episodes with "film": true)."""
    return key_of({"film": ep_id}, "1")


def tree_key(root, paths):
    """Hash of the files under `paths` (relative to root): changes when the render code changes."""
    h = hashlib.sha256()
    for p in paths:
        full = os.path.join(root, p)
        files = [full] if os.path.isfile(full) else sorted(
            os.path.join(d, f) for d, _, fs in os.walk(full) for f in fs if "node_modules" not in d)
        for f in files:
            h.update(os.path.relpath(f, root).encode()); h.update(open(f, "rb").read())
    return h.hexdigest()[:16]


def meta(channel, ep_id):
    """The stocked set's meta.json, or None (not stocked / R2 not set up / unreachable)."""
    if not can_read():
        return None
    import requests
    try:
        for d in (prefix(channel, ep_id), old_prefix(channel, ep_id)):
            r = requests.get(os.environ["R2_PUBLIC_BASE"].rstrip("/") + "/" + d + "meta.json", timeout=30, headers={"Cache-Control": "no-cache"})
            if r.ok:
                return {**r.json(), "_dir": d}
    except Exception as ex:
        print("   stock: meta check failed:", str(ex)[:120])
    return None


def ready(channel, ep_id, key):
    m = meta(channel, ep_id)
    return m if m and m.get("key") == key else None


def fetch(channel, ep_id, key, dest, voice=None):
    """Download a stocked set whose key matches. dest = {name: local path}. True when every file arrived.
    voice = the only voice engine to accept (None = any)."""
    m = ready(channel, ep_id, key)
    if not m:
        return False
    if voice and m.get("voice") != voice:
        print(f"   stock: {ep_id} was made with the voice {m.get('voice')}, not {voice}: not using it"); return False
    import requests
    try:
        for name, path in dest.items():
            if name not in m.get("files", {}):
                print("   stock: missing", name); return False
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            with requests.get(url(channel, ep_id, name, m), stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(path + ".part", "wb") as f:
                    for chunk in r.iter_content(1 << 20): f.write(chunk)
            if os.path.getsize(path + ".part") != m["files"][name]:
                print("   stock: size mismatch for", name); return False
            os.replace(path + ".part", path)
    except Exception as ex:
        print("   stock: download failed:", str(ex)[:160]); return False
    print(f"   stock: using the ready video for {ep_id} (rendered {m.get('rendered_at', '?')})")
    return True


def _write_meta(c, channel, ep_id, m):
    c.put_object(Bucket=BUCKET, Key=prefix(channel, ep_id) + "meta.json", Body=json.dumps(m, ensure_ascii=False).encode(),
                 ContentType="application/json", CacheControl="no-cache")


def _objects(c, pre):
    """[(key, size)] of everything under a prefix."""
    out, tok = [], None
    while True:
        r = c.list_objects_v2(Bucket=BUCKET, Prefix=pre, **({"ContinuationToken": tok} if tok else {}))
        out += [(o["Key"], o["Size"]) for o in r.get("Contents", [])]
        if not r.get("IsTruncated"): return out
        tok = r["NextContinuationToken"]


def make_room(c, channel, ep_id, need):
    """Before an upload of `need` bytes: when the bucket would pass LIMIT, the oldest published films go. Unpublished ones never do."""
    used = sum(n for _, n in _objects(c, "")); over = used + need - LIMIT
    if over <= 0: return
    from studio import bucket_clean
    print(f"   bucket: {used / 1e9:.2f} GB used, {need / 1e6:.0f} MB more would pass the {LIMIT / 1e9:g} GB limit")
    if bucket_clean.free(over, spare=(channel, ep_id)) < over:
        msg = f"R2 bucket is full: {ep_id} was not uploaded. Every film left is unpublished or could not be checked, so nothing more was removed."
        print("::error::" + msg); raise RuntimeError(msg)


def put(channel, ep_id, key, files, keep_old=False, **extra):
    """Upload files ({short name: local path}) under their full names, then meta.json. Returns the meta written.
    An earlier version of the same episode is removed, unless keep_old (a queued post may still point at it)."""
    c = _client(); p = prefix(channel, ep_id); sizes, names = {}, {}
    make_room(c, channel, ep_id, sum(os.path.getsize(f) for f in files.values()))
    made = datetime.datetime.now(datetime.timezone.utc)
    for name, path in files.items():
        names[name] = file_name(channel, ep_id, name, made)
        c.upload_file(path, BUCKET, p + names[name], ExtraArgs={"ContentType": CTYPES.get(os.path.splitext(name)[1], "application/octet-stream")})
        sizes[name] = os.path.getsize(path)
    m = {"channel": CHANNELS.get(channel, channel), "id": ep_id, "key": key, "files": sizes, "names": names,
         "rendered_at": made.isoformat(timespec="seconds"), "run": os.environ.get("GITHUB_RUN_ID", ""), **extra}
    _write_meta(c, channel, ep_id, m)
    if not keep_old:
        keep = {p + n for n in names.values()} | {p + "meta.json"}
        for k in [k for d in {p, old_prefix(channel, ep_id)} for k, _ in _objects(c, d)]:
            if k not in keep: c.delete_object(Bucket=BUCKET, Key=k)
    print(f"   stock: saved {p}{names.get('video.mp4', '')} ({sum(sizes.values()) / 1e6:.1f} MB)")
    return {**m, "_dir": p}


def listing(channel=None):
    """{(channel, id): meta} for every complete stocked set. channel is the short code (kk, ks, bht)."""
    c = _client(); out = {}; short = {v: k for k, v in CHANNELS.items()}
    for k, _ in _objects(c, "stock/"):
        if k.count("/") != 3 or not k.endswith("/meta.json"): continue
        _, folder, ep, _ = k.split("/")
        ch = short.get(folder, folder)
        if channel and ch != channel: continue
        if (ch, ep) in out and folder == ch: continue   # the renamed set wins over an old-style one
        try:
            out[(ch, ep)] = {**json.loads(c.get_object(Bucket=BUCKET, Key=k)["Body"].read()), "_dir": k[:-len("meta.json")]}
        except Exception as ex:
            print("   stock: could not read", k, str(ex)[:120])
    return out


def _queue(channel):
    """({episode id: post slot now planned}, {ids already posted or handed to a scheduler}) from the channel's own files."""
    d, st = {"kk": ("episodes", "state/posted.json"), "ks": ("kabhi-socha/episodes", "kabhi-socha/state.json")}.get(channel, (None, None))
    if not d: return {}, set()
    slots = {}
    for f in glob.glob(os.path.join(ROOT, d, "*.json")):
        e = json.load(open(f, encoding="utf-8"))
        if e.get("date"):
            slots[e["id"]] = f"{e['date']} {e.get('time_ist') or {'am': '09:00', 'pm': '19:00'}.get(e.get('slot', 'pm'), '')}"
    p = os.path.join(ROOT, st)
    return slots, set(json.load(open(p, encoding="utf-8"))) if os.path.exists(p) else set()


def show():
    """Print every video in the bucket, then any file that belongs to no complete set."""
    c = _client(); items = listing(); queue = {ch: _queue(ch) for ch in CHANNELS}
    objs = _objects(c, ""); rows = []
    for (ch, ep), m in items.items():
        slots, done = queue.get(ch, ({}, set()))
        slot = slots.get(ep) or m.get("slot", "")
        if "T" in slot:   # Big Head Tales keeps its slot in UTC
            slot = datetime.datetime.fromisoformat(slot.replace("Z", "+00:00")).astimezone(IST).strftime("%Y-%m-%d %H:%M")
        state = "posted/scheduled" if ep in done else "ready" if ep in slots or ch == "bht" else "not in the queue"
        rows.append((CHANNELS.get(ch, ch), slot, ep, state, m.get("voice", ""), m["_dir"] + m.get("names", {}).get("video.mp4", "video.mp4")))
    print("| Channel | Post slot (IST) | Episode | State | Voice | File |\n|---|---|---|---|---|---|")
    for x in sorted(rows): print("| " + " | ".join(x) + " |")
    dirs = tuple(m["_dir"] for m in items.values())
    loose = [(k, n) for k, n in objs if not (dirs and k.startswith(dirs))]
    print(f"\n{len(rows)} videos, {len(objs)} files, {sum(n for _, n in objs) / 1e6:.0f} MB")
    for k, n in loose: print(f"other file: {k} ({n / 1e6:.1f} MB)")


def tidy():
    """Give old-style sets their full names. Posted or scheduled ones keep their address (a scheduler may still fetch it)
    and are cleared by the normal clean-up once they are published."""
    c = _client()
    for (ch, ep), m in listing().items():
        old = m.pop("_dir")
        if ch not in CHANNELS or old != old_prefix(ch, ep) or ep in _queue(ch)[1]: continue
        made = datetime.datetime.fromisoformat(m["rendered_at"]); p = prefix(ch, ep)
        names = {n: file_name(ch, ep, n, made) for n in m["files"]}
        for n, full in names.items():
            c.copy_object(Bucket=BUCKET, Key=p + full, CopySource={"Bucket": BUCKET, "Key": old + n})
            if c.head_object(Bucket=BUCKET, Key=p + full)["ContentLength"] != m["files"][n]:
                raise SystemExit(f"{p + full}: size differs after the copy, old files kept")
        _write_meta(c, ch, ep, {**m, "channel": CHANNELS[ch], "names": names})
        for k in sorted((k for k, _ in _objects(c, old)), key=lambda k: not k.endswith("meta.json")):
            c.delete_object(Bucket=BUCKET, Key=k)
        print("renamed", old, "->", p + names["video.mp4"])


def paid_voice_ready(task):
    """True when some ElevenLabs key in the pool is on a paid plan with credits (free plans can't use library voices).
    Stocked videos made with a stand-in voice are then made again with the real one. Free call, spends nothing."""
    try:
        from studio.voice import eleven
        return any(k.get("tier") not in (None, "free") and k.get("left", 0) > 1000 for k in eleven.credits(task))
    except Exception as ex:
        print("   stock: ElevenLabs plan check failed:", str(ex)[:120]); return False


def delete(channel, ep_id):
    c = _client()
    keys = [k for d in {prefix(channel, ep_id), old_prefix(channel, ep_id)} for k, _ in _objects(c, d)]
    for k in sorted(keys, key=lambda k: not k.endswith("meta.json")):   # meta first, so a half-deleted set never looks complete
        c.delete_object(Bucket=BUCKET, Key=k)
    print("   stock: deleted", CHANNELS.get(channel, channel), ep_id)


if __name__ == "__main__":
    if sys.argv[1:2] == ["list"]: show()
    elif sys.argv[1:2] == ["tidy"]: tidy()
    elif sys.argv[1:2] == ["delete"]: delete(sys.argv[2], sys.argv[3])
