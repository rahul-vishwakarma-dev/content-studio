"""API key pool with per-task assignment and automatic fallback.

Keys only ever come from environment variables (GitHub Secrets). Never log a key — only its env-var NAME.

  ELEVENLABS_API_KEY, ELEVENLABS_API_KEY_STORIES, ELEVENLABS_API_KEY_2, ...   -> pool "ELEVENLABS"
  KEYS_ELEVENLABS_<TASK>="ELEVENLABS_API_KEY_STORIES,ELEVENLABS_API_KEY"     -> explicit order for one task

Without an explicit order a task uses its own key first (…_<TASK>), then every other key in the pool.
"""
import os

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
    """Raise from a call when this key is out of credits / rate-limited / revoked, so the next key is tried."""


def pool(service, task=None):
    service = service.upper()
    explicit = os.environ.get(f"KEYS_{service}_{(task or '').upper()}") if task else None
    if explicit:
        names = [n.strip() for n in explicit.split(",") if n.strip()]
    else:
        names = sorted(k for k in os.environ if k.startswith(f"{service}_API_KEY"))
        own = f"{service}_API_KEY_{task.upper()}" if task else None
        if own in names: names.remove(own); names.insert(0, own)
    return [(n, os.environ[n]) for n in names if os.environ.get(n)]


def call(service, task, fn):
    """fn(key) -> result. Tries each key of the task's pool; returns (result, key_name)."""
    keys = pool(service, task)
    if not keys: raise RuntimeError(f"no {service} keys in env for task {task!r}")
    errors = []
    for name, key in keys:
        try:
            return fn(key), name
        except KeyExhausted as e:
            errors.append(f"{name}: {e}"); print(f"[keys] {name} exhausted for {task}: {e} -> next")
    raise RuntimeError(f"all {service} keys failed for {task}: " + " | ".join(errors))
