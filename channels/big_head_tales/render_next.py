"""Big Head Tales render worker: the token-light half of the daily pipeline.

A "prep" run (Claude doing the thinking work) leaves a film READY on branch film/<id>: script + facts, voice,
film.py / render_all.sh / assemble.py, checked stills, thumbnail.jpg and publish.json (no due_at), and a last
commit whose subject starts with "READY:". This script does the rest with no decisions needed:

    python channels/big_head_tales/render_next.py      # call again and again until the last line is DONE/IDLE/ERROR

Each call works for at most ~9 minutes (fits one shell call) and prints a last line "STATUS: <state> ...":
  IDLE       nothing to render (no READY film, 60 days of stock, or 5 renders already running)
  RENDERING  frames still to do: call again
  DONE       film assembled, thumbnail added, publish branch pushed with the next free 7:00 PM IST slot
  ERROR      something needs a human/Claude look (message says what); the claim is released with HOLD
Claims: branch render/<id> (heartbeat commit each call). A claim with no heartbeat for 2 h is free again.
"""
import datetime as dt, glob, json, os, re, subprocess, sys, time

REPO = os.environ.get("BHT_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEPTH = f" --depth={os.environ['BHT_FETCH_DEPTH']}" if os.environ.get("BHT_FETCH_DEPTH") else ""  # shallow CI clones
STATE = os.path.expanduser("~/.bht_render_state.json")
PY = os.path.expanduser("~/bpyenv/bin/python")
SLOT_H, SLOT_M = 13, 30         # 13:30 UTC = 7:00 PM IST (Rahul, 17 Dec)
MAX_AHEAD, MAX_RENDERS, STALE_S = 60, 5, 2 * 3600  # stock up to 60 days; 5 renders at once
UTC = dt.timezone.utc


def sh(cmd, check=True, **kw):
    r = subprocess.run(cmd, shell=True, cwd=REPO, text=True, capture_output=True, **kw)
    if check and r.returncode:
        raise RuntimeError(f"{cmd}\n{r.stdout[-800:]}\n{r.stderr[-800:]}")
    return r.stdout.strip()


def done(state, msg=""):
    print(f"STATUS: {state} {msg}".strip())
    sys.exit(0)


def branches(prefix):
    out = sh(f"git ls-remote origin 'refs/heads/{prefix}*'", check=False)
    return {l.split()[1].split(f"refs/heads/{prefix}", 1)[1]: l.split()[0] for l in out.splitlines() if l.strip()}


def fetch(prefix):
    sh(f"git fetch -q{DEPTH} origin '+refs/heads/{prefix}*:refs/remotes/origin/{prefix}*'", check=False)


def commit_info(ref):
    out = sh(f"git log -1 --format='%ct|%s' {ref}", check=False)
    if "|" not in out: return 0, ""
    t, s = out.split("|", 1)
    return int(t), s


def scheduled_dues():
    fetch("publish/big-head-tales/")
    dues = []
    for b in branches("publish/big-head-tales/"):
        for f in ("publish_result.json", "publish.json"):
            txt = sh(f"git show origin/publish/big-head-tales/{b}:productions/{b}/{f}", check=False)
            try:
                d = json.loads(txt).get("due_at")
            except Exception:
                d = None
            if d:
                dues.append(dt.datetime.fromisoformat(d.replace("Z", "+00:00")))
                break
    return dues


def next_slot(dues):
    now = dt.datetime.now(UTC)
    s = now.replace(hour=SLOT_H, minute=SLOT_M, second=0, microsecond=0)
    if s < now + dt.timedelta(hours=1): s += dt.timedelta(days=1)
    # Buffer allows 1 YouTube post a day and its day is not UTC: keep 24 h from every other post
    gap = dt.timedelta(hours=24) - dt.timedelta(minutes=1)
    while any(abs(s - d) < gap for d in dues): s += dt.timedelta(days=1)
    return s


def pick():
    now = time.time()
    dues = scheduled_dues()
    if sum(d > dt.datetime.now(UTC) for d in dues) >= MAX_AHEAD:
        done("IDLE", f"{MAX_AHEAD}+ Shorts already scheduled")
    fetch("film/"); fetch("render/")
    published = set(branches("publish/big-head-tales/"))
    renders = branches("render/")
    live = [r for r in renders if r not in published and now - commit_info(f"origin/render/{r}")[0] < STALE_S
            and not commit_info(f"origin/render/{r}")[1].startswith("HOLD")]
    if len(live) >= MAX_RENDERS:
        done("IDLE", f"{len(live)} renders already running: {', '.join(live)}")
    ready = []
    for f in branches("film/"):
        t, subj = commit_info(f"origin/film/{f}")
        if subj.startswith("READY") and f not in published and f not in live:
            if f in renders and commit_info(f"origin/render/{f}")[1].startswith("HOLD"): continue
            ready.append((t, f))
    if not ready:
        done("IDLE", "no READY film (a prep run must make one)")
    fid = sorted(ready)[0][1]
    sha = sh(f"git rev-parse origin/film/{fid}")
    sh(f"git push -q -f origin {sha}:refs/heads/render/{fid}")
    sh(f"git checkout -q -B film/{fid} origin/film/{fid}")
    st = {"id": fid, "sha": sha, "started": int(now)}
    json.dump(st, open(STATE, "w"))
    return st


def heartbeat(st, msg):
    try:
        sha = sh(f"git commit-tree {st['sha']}^{{tree}} -p {st['sha']} -m '{msg}'")
        sh(f"git push -q -f origin {sha}:refs/heads/render/{st['id']}")
    except Exception as e:
        print("heartbeat failed:", str(e)[:200])


def frames_left(fid):
    done_ = len(glob.glob(f"{REPO}/out/toon3d/{fid}/frames/*/.done"))
    return done_


def finish(st):
    fid = st["id"]; d = f"productions/{fid}"
    log = sh(f"python {d}/assemble.py 2>&1 | tail -5", check=False)
    print(log)
    mp4s = sorted(glob.glob(f"{REPO}/out/toon3d/{fid}/{fid}_1080x1920_30fps.mp4"))
    if not mp4s:
        heartbeat(st, "HOLD: assemble produced no final mp4"); done("ERROR", "assemble failed: " + log[-300:])
    thumb = f"{REPO}/{d}/thumbnail.jpg"
    up = f"{REPO}/{d}/upload.mp4"
    if os.path.exists(thumb):
        sh(f"ffmpeg -y -loglevel error -i {mp4s[-1]} -i {thumb} -filter_complex "
           f"\"[1:v]scale=1080:1920[t];[0:v][t]overlay=0:0:enable='lt(t,0.5)'\" -c:v libx264 -crf 18 -preset medium "
           f"-pix_fmt yuv420p -c:a copy -movflags +faststart {up}")
    else:
        sh(f"cp {mp4s[-1]} {up}")
    dur = float(sh(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {up}"))
    if not 10 <= dur < 180:  # no fixed story length; only the YouTube Shorts limit (under 3 min)
        heartbeat(st, f"HOLD: final length {dur:.1f}s out of range"); done("ERROR", f"length {dur:.1f}s")
    if os.environ.get("BHT_NO_PUBLISH"):   # test runs (GitHub workflow): stop before anything is scheduled
        done("DONE", f"{fid}: {up} ready, {dur:.1f}s (test run, not published)")
    spec = json.load(open(f"{REPO}/{d}/publish.json"))
    slot = next_slot(scheduled_dues())
    spec.update(video=f"{d}/upload.mp4", due_at=slot.strftime("%Y-%m-%dT%H:%M:%SZ"))
    # publish branch: base = the branch that has the upload workflow, plus this film's publish files only
    sh(f"git fetch -q{DEPTH} origin '+refs/heads/main:refs/remotes/origin/main' "
       "'+refs/heads/claude/project-thread-q5zqm3:refs/remotes/origin/claude/project-thread-q5zqm3'", check=False)
    base = "origin/main" if sh("git cat-file -e origin/main:channels/big_head_tales/publish.py && echo y", check=False) == "y" \
        else "origin/claude/project-thread-q5zqm3"
    tmp = f"/tmp/bht_pub_{fid}"
    sh(f"rm -rf {tmp} && git worktree add -q -f {tmp} {base} --detach")
    os.makedirs(f"{tmp}/{d}", exist_ok=True)
    for f in ("upload.mp4", "thumbnail.jpg", "episode.json"):
        if os.path.exists(f"{REPO}/{d}/{f}"): sh(f"cp {REPO}/{d}/{f} {tmp}/{d}/")
    json.dump(spec, open(f"{tmp}/{d}/publish.json", "w"), indent=1, ensure_ascii=False)
    sh(f"cd {tmp} && git add -f {d} && git commit -qm 'Big Head Tales: publish {fid} at {spec['due_at']}' "
       f"&& git push -q origin HEAD:refs/heads/publish/big-head-tales/{fid}")
    sh(f"git worktree remove -f {tmp}", check=False)
    os.makedirs(f"/mnt/project-files/big-head-tales/{fid}", exist_ok=True) if os.path.isdir("/mnt/project-files") else None
    if os.path.isdir(f"/mnt/project-files/big-head-tales/{fid}"):
        sh(f"cp {up} /mnt/project-files/big-head-tales/{fid}/", check=False)
    heartbeat(st, f"PUBLISHED: due {spec['due_at']}")
    if os.path.exists(STATE): os.remove(STATE)
    mins = (time.time() - st["started"]) / 60
    done("DONE", f"{fid} '{spec['title']}' scheduled {spec['due_at']} (7:00 PM IST), {dur:.1f}s, render {mins:.0f} min. "
                 "The upload workflow schedules it in Buffer: check publish_result.json on that branch in ~5 min.")


def main():
    st = json.load(open(STATE)) if os.path.exists(STATE) else pick()
    fid = st["id"]
    if not os.path.exists(PY):
        print("installing bpy venv (one time, ~3-5 min)")
        sh("python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -q -r studio/toon3d/requirements.txt", timeout=560)
        heartbeat(st, "progress: bpy installed"); done("RENDERING", "bpy installed, call again")
    r = subprocess.run(f"SPP=${{SPP:-4}} BUDGET=480 PY={PY} bash productions/{fid}/render_all.sh", shell=True,
                       cwd=REPO, text=True, capture_output=True, timeout=590)
    out = (r.stdout + r.stderr)[-600:]
    print(out)
    if "Traceback" in out or "Error" in out:
        heartbeat(st, "HOLD: render error"); os.remove(STATE); done("ERROR", "render error, see log above")
    if "all done" in out:
        finish(st)
    heartbeat(st, f"progress: {frames_left(fid)} shots done")
    done("RENDERING", f"{fid}: {frames_left(fid)} shots done, call again")


if __name__ == "__main__":
    main()
