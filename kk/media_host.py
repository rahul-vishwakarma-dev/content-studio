"""Give a rendered video a public HTTPS URL (Threads/Facebook fetch media by URL).
Uses a GitHub release in a PUBLIC repo (KK_MEDIA_REPO, e.g. optimus-node-js/katha-kosh-media)
with a fine-grained token MEDIA_REPO_TOKEN (Contents: read & write on that repo only)."""
import os, requests

API = "https://api.github.com"


def public_url(ep, video_path):
    repo = os.environ["KK_MEDIA_REPO"]; tok = os.environ["MEDIA_REPO_TOKEN"]
    h = {"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github+json"}
    tag = f"ep-{ep['id']}"
    r = requests.get(f"{API}/repos/{repo}/releases/tags/{tag}", headers=h, timeout=60)
    rel = r.json() if r.status_code == 200 else requests.post(
        f"{API}/repos/{repo}/releases", headers=h, timeout=60,
        json={"tag_name": tag, "name": ep["title"], "body": ep.get("summary", "")}).json()
    if "id" not in rel:
        raise RuntimeError(f"media release failed: {str(rel)[:300]}")
    name = os.path.basename(video_path)
    for a in rel.get("assets", []):
        if a["name"] == name:
            return a["browser_download_url"]
    up = rel["upload_url"].split("{")[0]
    with open(video_path, "rb") as f:
        a = requests.post(f"{up}?name={name}", data=f, timeout=600,
                          headers={**h, "Content-Type": "video/mp4"}).json()
    if "browser_download_url" not in a:
        raise RuntimeError(f"media upload failed: {str(a)[:300]}")
    return a["browser_download_url"]
