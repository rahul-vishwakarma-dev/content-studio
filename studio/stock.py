"""Ready-made videos kept in Cloudflare R2 ahead of their slot, so a scheduled post only has to upload.

Layout in the bucket (R2_BUCKET, default big-head-tales-videos):
  stock/<channel>/<episode>/video.mp4, cover*.jpg ...   the rendered files
  stock/<channel>/<episode>/meta.json                   written LAST, so its presence means the set is complete

meta.json carries a "key": a hash of everything that changes the picture or sound (episode text, render code version).
A post uses a stocked video only when the key still matches, otherwise it renders as before. Nothing here is required:
without the R2 settings every function returns "no stock" and the channels work exactly as they did.

Writing (stock jobs) needs R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY (+ boto3).
Reading (post jobs) only needs R2_PUBLIC_BASE: files are fetched from the public bucket URL.

  python -m studio.stock list [channel]      what is stocked
  python -m studio.stock delete <channel> <episode>
"""
import hashlib, json, os, sys

BUCKET = os.environ.get("R2_BUCKET", "big-head-tales-videos")
CTYPES = {".mp4": "video/mp4", ".jpg": "image/jpeg", ".png": "image/png", ".json": "application/json"}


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
    return f"stock/{channel}/{ep_id}/"


def url(channel, ep_id, name):
    return os.environ["R2_PUBLIC_BASE"].rstrip("/") + "/" + prefix(channel, ep_id) + name


def key_of(*parts):
    """Stable hash of JSON-able parts (episode dict, code version...)."""
    h = hashlib.sha256()
    for p in parts:
        h.update(json.dumps(p, sort_keys=True, ensure_ascii=False).encode()); h.update(b"\0")
    return h.hexdigest()[:16]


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
        r = requests.get(url(channel, ep_id, "meta.json"), timeout=30, headers={"Cache-Control": "no-cache"})
        return r.json() if r.ok else None
    except Exception as ex:
        print("   stock: meta check failed:", str(ex)[:120]); return None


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
            with requests.get(url(channel, ep_id, name), stream=True, timeout=120) as r:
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


def put(channel, ep_id, key, files, **extra):
    """Upload files ({name: local path}) then meta.json. Returns the meta written."""
    import datetime
    c = _client(); p = prefix(channel, ep_id); sizes = {}
    for name, path in files.items():
        c.upload_file(path, BUCKET, p + name, ExtraArgs={"ContentType": CTYPES.get(os.path.splitext(name)[1], "application/octet-stream")})
        sizes[name] = os.path.getsize(path)
    m = {"channel": channel, "id": ep_id, "key": key, "files": sizes,
         "rendered_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
         "run": os.environ.get("GITHUB_RUN_ID", ""), **extra}
    c.put_object(Bucket=BUCKET, Key=p + "meta.json", Body=json.dumps(m, ensure_ascii=False).encode(),
                 ContentType="application/json", CacheControl="no-cache")
    print(f"   stock: saved {channel}/{ep_id} ({sum(sizes.values()) / 1e6:.1f} MB)")
    return m


def listing(channel=None):
    """{(channel, id): meta} for every complete stocked set."""
    c = _client(); out = {}
    tok = None
    while True:
        kw = {"Bucket": BUCKET, "Prefix": f"stock/{channel}/" if channel else "stock/"}
        if tok: kw["ContinuationToken"] = tok
        r = c.list_objects_v2(**kw)
        for o in r.get("Contents", []):
            if o["Key"].endswith("/meta.json"):
                _, ch, ep, _ = o["Key"].split("/", 3)
                try:
                    out[(ch, ep)] = json.loads(c.get_object(Bucket=BUCKET, Key=o["Key"])["Body"].read())
                except Exception:
                    pass
        if not r.get("IsTruncated"): break
        tok = r["NextContinuationToken"]
    return out


def paid_voice_ready(task):
    """True when some ElevenLabs key in the pool is on a paid plan with credits (free plans can't use library voices).
    Stocked videos made with a stand-in voice are then made again with the real one. Free call, spends nothing."""
    try:
        from studio.voice import eleven
        return any(k.get("tier") not in (None, "free") and k.get("left", 0) > 1000 for k in eleven.credits(task))
    except Exception as ex:
        print("   stock: ElevenLabs plan check failed:", str(ex)[:120]); return False


def delete(channel, ep_id):
    c = _client(); p = prefix(channel, ep_id)
    objs = [{"Key": o["Key"]} for o in c.list_objects_v2(Bucket=BUCKET, Prefix=p).get("Contents", [])]
    # meta first, so a half-deleted set never looks complete
    objs.sort(key=lambda o: not o["Key"].endswith("meta.json"))
    for o in objs:
        c.delete_object(Bucket=BUCKET, Key=o["Key"])
    print("   stock: deleted", channel, ep_id)


if __name__ == "__main__":
    if sys.argv[1:2] == ["list"]:
        items = listing(sys.argv[2] if len(sys.argv) > 2 else None)
        for (ch, ep), m in sorted(items.items()):
            print(f"{ch:6} {ep:32} {m.get('slot', ''):26} key={m.get('key')} {m.get('rendered_at', '')}")
        print("total:", len(items))
    elif sys.argv[1:2] == ["delete"]:
        delete(sys.argv[2], sys.argv[3])
