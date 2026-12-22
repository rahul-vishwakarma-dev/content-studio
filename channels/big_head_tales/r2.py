"""Big Head Tales video storage on Cloudflare R2 (bucket big-head-tales-videos).

Finished Shorts are kept in R2 instead of the git repo, so the repo stays small and old videos can be deleted.
Folder and file names follow studio/stock.py (stock/big-head-tales/<film>/big-head-tales__<film>__made-...). Films stashed
before 22 Dec 2026 stay at bht/<film>/upload.mp4, because Buffer holds that address.
Needs GitHub secrets R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY and variable R2_PUBLIC_BASE
(the bucket's public URL, e.g. https://pub-xxxx.r2.dev). Without them nothing here runs and the old git path is used.

  python channels/big_head_tales/r2.py stash <film>    upload productions/<film>/upload.mp4 (+thumbnail.jpg),
                                                       set publish.json video_url, drop the mp4 from the branch
  python channels/big_head_tales/r2.py delete <film>   delete the film's objects (after it was posted)
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from studio import stock  # noqa: E402

BUCKET = os.environ.get("R2_BUCKET", "big-head-tales-videos")


def enabled():
    return all(os.environ.get(k) for k in ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_PUBLIC_BASE"))


def client():
    import boto3
    return boto3.client("s3", endpoint_url=f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
                        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"],
                        aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"], region_name="auto")


def stash(film):
    d = f"productions/{film}"; mp4 = f"{d}/upload.mp4"
    if not os.path.exists(mp4):
        print("no upload.mp4 on the branch (already stashed?)"); return
    spec = json.load(open(f"{d}/publish.json"))
    files = {"video.mp4": mp4}
    if os.path.exists(f"{d}/thumbnail.jpg"): files["thumbnail.jpg"] = f"{d}/thumbnail.jpg"
    # keep_old: a post already waiting in Buffer may point at an earlier version
    m = stock.put("bht", film, "", files, keep_old=True, slot=spec.get("due_at") or "", title=spec.get("title", ""))
    spec["video_url"] = stock.url("bht", film, "video.mp4", m)
    json.dump(spec, open(f"{d}/publish.json", "w"), indent=1, ensure_ascii=False)
    print("video_url:", spec["video_url"])
    os.remove(mp4)
    save_branch(film, mp4)


def save_branch(film, mp4):
    """Commit the R2 link and drop the mp4 from the branch. Never stops the run: the Buffer step comes next and
    already reads video_url from the working tree; a failed commit only means the next push uploads to R2 again."""
    d = f"productions/{film}"
    git = lambda *a: subprocess.run(["git", *a], check=True, text=True, capture_output=True).stdout.strip()
    branch = os.environ.get("GITHUB_REF_NAME") or git("rev-parse", "--abbrev-ref", "HEAD")
    try:
        # the branch's own film commit added the mp4 (fresh render): rewrite it so the video never stays in history.
        # Needs the parent commit, so the workflow checks out with fetch-depth 2.
        added = subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD~1"], capture_output=True).returncode == 0 \
            and mp4 in git("diff-tree", "--no-commit-id", "--name-only", "--diff-filter=A", "-r", "HEAD").split()
        if added:
            msg = git("log", "-1", "--format=%s")
            git("reset", "-q", "--soft", "HEAD~1"); git("rm", "-q", "--cached", "--ignore-unmatch", mp4)
            git("add", f"{d}/publish.json"); git("commit", "-qm", msg + " (video in R2)")
            git("push", "-q", "-f", "origin", f"HEAD:refs/heads/{branch}")
        else:  # older or hand-edited branch: a plain commit on top
            git("rm", "-q", "--cached", "--ignore-unmatch", mp4); git("add", f"{d}/publish.json")
            git("commit", "-qm", f"Big Head Tales: {film} video moved to R2")
            git("push", "-q", "origin", f"HEAD:refs/heads/{branch}")
        print("branch updated:", "film commit rewritten" if added else "new commit")
    except subprocess.CalledProcessError as e:
        print("!! could not update the branch (the post still goes out with the R2 link):", (e.stderr or "")[-400:])


def delete(film):
    stock.delete("bht", film)
    c = client()
    for name in ("upload.mp4", "thumbnail.jpg"):   # films stashed before the naming rule
        c.delete_object(Bucket=BUCKET, Key=f"bht/{film}/{name}")
    print("deleted", film, "from R2")


if __name__ == "__main__":
    if not enabled():
        print("R2 not configured, skipping"); sys.exit(0)
    {"stash": stash, "delete": delete}[sys.argv[1]](sys.argv[2])
