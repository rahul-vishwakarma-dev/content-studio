"""API key pool with per-task assignment and automatic fallback.

Keys only ever come from environment variables (GitHub Secrets). Never log a key — only its env-var NAME.

  ELEVENLABS_API_KEY, ELEVENLABS_API_KEY_STORIES, ELEVENLABS_API_KEY_2, ...   -> pool "ELEVENLABS"
  KEYS_ELEVENLABS_<TASK>="ELEVENLABS_API_KEY_STORIES,ELEVENLABS_API_KEY"     -> explicit order for one task
  KEYS_ELEVENLABS_<TASK>="ELEVENLABS_API_KEY_2,*"                             -> these first, then the rest of the pool
  KEYS_ELEVENLABS="..."                                                       -> same, for every task without its own order

Without an explicit order a task uses its own key first (…_<TASK>), then every other key in the pool, in name order
(ELEVENLABS_API_KEY, _2, _3, ...). A key that ran out / was refused is skipped for the rest of the process.
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_env(path=os.path.join(ROOT, ".env")):
    """Load KEY=VALUE lines from the repo-root .env (if present) without overriding real env vars / GitHub Secrets."""
    if not os.path.exists(path): return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line: continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()


class KeyExhausted(Exception):
    """Raise from a call when this key is out of credits / rate-limited / revoked, so the next key is tried.
    key_wide=False: only this request is refused on this key (e.g. a free plan can't use a library voice), so the key
    stays usable for other requests."""
    def __init__(self, msg="", key_wide=True):
        super().__init__(msg); self.key_wide = key_wide


_DEAD = {}   # key name -> reason, for this process


def _natural(name):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def pool(service, task=None, skip_dead=False):
    service = service.upper()
    every = sorted((k for k in os.environ if k.startswith(f"{service}_API_KEY") and os.environ[k].strip()), key=_natural)
    explicit = (os.environ.get(f"KEYS_{service}_{task.upper()}") if task else None) or os.environ.get(f"KEYS_{service}")
    if explicit:
        names = []
        for n in (x.strip() for x in explicit.split(",")):
            if n == "*": names += [k for k in every if k not in names]
            elif n and n not in names: names.append(n)
    else:
        names = list(every)
        own = f"{service}_API_KEY_{task.upper()}" if task else None
        if own in names: names.remove(own); names.insert(0, own)
    return [(n, os.environ[n].strip()) for n in names if os.environ.get(n, "").strip() and not (skip_dead and n in _DEAD)]


def call(service, task, fn):
    """fn(key) -> result. Tries each key of the task's pool; returns (result, key_name)."""
    keys = pool(service, task)
    if not keys: raise RuntimeError(f"no {service} keys in env for task {task!r}")
    errors = []
    for name, key in keys:
        if name in _DEAD:
            errors.append(f"{name}: {_DEAD[name]} (earlier)"); continue
        try:
            return fn(key), name
        except KeyExhausted as e:
            if e.key_wide: _DEAD[name] = str(e)[:120]
            errors.append(f"{name}: {e}"); print(f"[keys] {name} unusable for {task}: {str(e)[:160]} -> next key")
    raise RuntimeError(f"all {service} keys failed for {task}: " + " | ".join(errors))
