"""Big Head Tales video storage on Cloudflare R2 (bucket big-head-tales-videos).

Finished Shorts are kept in R2 instead of the git repo, so the repo stays small and old videos can be deleted.
Needs GitHub secrets R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY and variable R2_PUBLIC_BASE
(the bucket's public URL, e.g. https://pub-xxxx.r2.dev). Without them nothing here runs and the old git path is used.

  python channels/big_head_tales/r2.py stash <film>    upload productions/<film>/upload.mp4 (+thumbnail.jpg),
                                                       set publish.json video_url, drop the mp4 from the branch
  python channels/big_head_tales/r2.py delete <film>   delete the film's objects (after it was posted)
"""
import json, os, subprocess, sys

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
    c = client()
    for name, ctype in (("upload.mp4", "video/mp4"), ("thumbnail.jpg", "image/jpeg")):
        if os.path.exists(f"{d}/{name}"):
            c.upload_file(f"{d}/{name}", BUCKET, f"bht/{film}/{name}", ExtraArgs={"ContentType": ctype})
            print("uploaded", f"bht/{film}/{name}")
    spec = json.load(open(f"{d}/publish.json"))
    spec["video_url"] = os.environ["R2_PUBLIC_BASE"].rstrip("/") + f"/bht/{film}/upload.mp4"
    json.dump(spec, open(f"{d}/publish.json", "w"), indent=1, ensure_ascii=False)
    # rewrite the branch's single film commit without the mp4, so the video never stays in git history
    git = lambda *a: subprocess.run(["git", *a], check=True, text=True, capture_output=True).stdout
    msg = git("log", "-1", "--format=%s")
    os.remove(mp4)
    git("reset", "-q", "--soft", "HEAD~1"); git("rm", "-q", "--cached", "--ignore-unmatch", mp4)
    git("add", f"{d}/publish.json"); git("commit", "-qm", msg.strip() + " (video in R2)")
    branch = os.environ["GITHUB_REF_NAME"]
    git("push", "-q", "-f", "origin", f"HEAD:refs/heads/{branch}")
    print("video_url:", spec["video_url"])


def delete(film):
    c = client()
    for name in ("upload.mp4", "thumbnail.jpg"):
        c.delete_object(Bucket=BUCKET, Key=f"bht/{film}/{name}")
    print("deleted", film, "from R2")


if __name__ == "__main__":
    if not enabled():
        print("R2 not configured, skipping"); sys.exit(0)
    {"stash": stash, "delete": delete}[sys.argv[1]](sys.argv[2])
