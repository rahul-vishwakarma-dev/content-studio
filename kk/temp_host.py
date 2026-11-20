"""Short-lived public link for a rendered video, so Buffer (which only takes URLs) can fetch it.
No account needed: litterbox.catbox.moe (kept 24 h), falling back to tmpfiles.org (kept ~60 min).
The video goes public on YouTube minutes later anyway, so a temporary public copy is fine."""
import os, re, requests

UA = {"User-Agent": "kabhi-socha-bot/1.0"}


def _ok(url):
    try:
        r = requests.head(url, allow_redirects=True, timeout=60, headers=UA)
        return r.status_code == 200 and ("video" in r.headers.get("content-type", "") or url.endswith(".mp4"))
    except Exception:
        return False


def public_url(path):
    errs = []
    try:
        with open(path, "rb") as f:
            r = requests.post("https://litterbox.catbox.moe/resources/internals/api.php", headers=UA, timeout=600,
                              data={"reqtype": "fileupload", "time": "24h"}, files={"fileToUpload": (os.path.basename(path), f, "video/mp4")})
        url = r.text.strip()
        if url.startswith("https://") and _ok(url): return url
        errs.append(f"litterbox: {r.status_code} {url[:120]}")
    except Exception as e:
        errs.append(f"litterbox: {e}")
    try:
        with open(path, "rb") as f:
            r = requests.post("https://tmpfiles.org/api/v1/upload", headers=UA, timeout=600, files={"file": (os.path.basename(path), f, "video/mp4")})
        url = r.json()["data"]["url"]
        url = re.sub(r"^https?://tmpfiles\.org/", "https://tmpfiles.org/dl/", url)
        if _ok(url): return url
        errs.append(f"tmpfiles: not reachable {url}")
    except Exception as e:
        errs.append(f"tmpfiles: {e}")
    raise RuntimeError("no temporary host worked: " + " | ".join(errs))
