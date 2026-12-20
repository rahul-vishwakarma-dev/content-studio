"""Big Head Tales on free GitHub runners: one film split into frame ranges, rendered in parallel, then assembled.

Used by .github/workflows/big_head_tales_render.yml (no Claude session, no laptop):

    python channels/big_head_tales/gh_render.py plan            # pick + claim a READY film, write the job matrix
    python channels/big_head_tales/gh_render.py render          # render this job's RANGES (env), retry on a crash
    python channels/big_head_tales/gh_render.py check           # after the artifacts are merged: every frame there?
    python channels/big_head_tales/gh_render.py finish          # render_next.finish(): assemble, slot, publish branch
    python channels/big_head_tales/gh_render.py heartbeat MSG   # keep the render/<id> claim fresh

The film itself is the same as with render_next.py: frames go to out/toon3d/<id>/frames/<shot>/NNNN.png, and
finishing (assemble, thumbnail, next free 7:00 PM IST slot, publish branch) is render_next.finish().
A job has at most 6 h on a free runner, so the plan cuts the film into chunks that each take well under that.
"""
import json, math, os, re, subprocess, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_next as rn  # noqa: E402

REPO = rn.REPO
PY = os.environ.get("PY", sys.executable)
MAX_JOBS = int(os.environ.get("MAX_JOBS", 16))          # free plan: 20 jobs at once for the whole account
MIN_FRAMES = int(os.environ.get("MIN_FRAMES", 60))      # don't make jobs smaller than this (setup ~3 min each)
GH_FILMS = int(os.environ.get("GH_FILMS", 1))           # films rendering on GitHub at the same time
MAX_TRIES = int(os.environ.get("MAX_TRIES", 2))         # GitHub renders of one film before it is put on HOLD


def out(**kv):
    """Write step outputs for the workflow (and print them)."""
    with open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a") as f:
        for k, v in kv.items():
            f.write(f"{k}={v}\n"); print(f"{k}={v}")


def shots(fid):
    """[(shot, frames)] in edit order, from `film.py list` (no Blender needed)."""
    txt = subprocess.run([PY, f"productions/{fid}/film.py", "list"], cwd=REPO, text=True, capture_output=True).stdout
    res = [(m.group(1), int(m.group(2))) for m in re.finditer(r"^(\S+)\s+\S+\s+[\d.]+s\s+(\d+)f", txt, re.M)]
    if not res:
        raise SystemExit(f"film.py list gave no shots for {fid}:\n{txt[-500:]}")
    return res


def chunks(sh, n):
    """Cut the whole film (all shots end to end) into n contiguous, equal-ish frame ranges."""
    total = sum(f for _, f in sh); size = math.ceil(total / n)
    jobs, cur, left = [], [], size
    for s, nf in sh:
        f0 = 0
        while f0 < nf:
            take = min(nf - f0, left)
            cur.append(f"{s}:{f0}:{f0 + take}"); f0 += take; left -= take
            if left == 0:
                jobs.append(" ".join(cur)); cur, left = [], size
    if cur: jobs.append(" ".join(cur))
    return jobs


def gh_live():
    """render/<id> claims made by GitHub runs that are still alive."""
    now = time.time(); live = []
    for r in rn.branches("render/"):
        t, subj = rn.commit_info(f"origin/render/{r}")
        if subj.startswith("gh:") and now - t < rn.STALE_S: live.append(r)
    return live


def last_try(f, renders):
    """Attempt number of a stale GitHub claim on render/<f> (a run that died or failed), else 0."""
    if f not in renders: return 0
    subj = rn.commit_info(f"origin/render/{f}")[1]
    if not subj.startswith("gh:"): return 0
    m = re.search(r"attempt (\d+)", subj)
    return int(m.group(1)) if m else 1


def plan():
    fid = os.environ.get("FILM", "").strip()
    force = os.environ.get("FORCE") == "true"
    rn.fetch("film/"); rn.fetch("render/"); rn.fetch("publish/big-head-tales/")
    published = set(rn.branches("publish/big-head-tales/"))
    renders = rn.branches("render/")
    now = time.time()

    def busy(f):  # someone (a Claude session or another run) rendered it in the last 2 h
        if f not in renders: return False
        t, subj = rn.commit_info(f"origin/render/{f}")
        return now - t < rn.STALE_S and not subj.startswith(("HOLD", "PUBLISHED"))

    if fid:
        if fid not in rn.branches("film/"): raise SystemExit(f"no branch film/{fid}")
        if fid in published and not force: return out(film="", reason=f"{fid}_already_published")
        if busy(fid) and not force: return out(film="", reason=f"{fid}_is_rendering_elsewhere")
    else:
        dues = rn.scheduled_dues()
        if sum(d > rn.dt.datetime.now(rn.UTC) for d in dues) >= rn.MAX_AHEAD:
            return out(film="", reason="60_days_stocked")
        if len(gh_live()) >= GH_FILMS:
            return out(film="", reason="github_render_running")
        ready = []
        for f in rn.branches("film/"):
            t, subj = rn.commit_info(f"origin/film/{f}")
            if not subj.startswith("READY") or f in published or busy(f): continue
            if f in renders and rn.commit_info(f"origin/render/{f}")[1].startswith("HOLD"): continue
            if last_try(f, renders) >= MAX_TRIES:   # keep the queue moving: park it, the next film goes
                if not os.environ.get("DRY"):
                    rn.heartbeat({"id": f, "sha": rn.sh(f"git rev-parse origin/film/{f}")},
                                 f"HOLD: {MAX_TRIES} GitHub renders failed, see the Actions runs")
                print(f"{f}: {MAX_TRIES} GitHub renders failed, put on HOLD"); continue
            ready.append((t, f))
        if not ready: return out(film="", reason="no_READY_film")
        fid = sorted(ready)[0][1]

    attempt = last_try(fid, renders) + 1
    sha = rn.sh(f"git rev-parse origin/film/{fid}")
    rn.sh(f"git checkout -q -B film/{fid} {sha}")
    sh = shots(fid)
    test = int(os.environ.get("TEST_FRAMES", 0) or 0)   # test runs: only the first N frames of each shot
    if test: sh = [(s, min(nf, test)) for s, nf in sh]
    total = sum(f for _, f in sh)
    n = max(1, min(MAX_JOBS, total // MIN_FRAMES))
    jobs = chunks(sh, n)
    if not os.environ.get("DRY") and not test:   # test runs leave the claim alone
        rn.heartbeat({"id": fid, "sha": sha}, f"gh: claimed by run {os.environ.get('GITHUB_RUN_ID', '?')} ({len(jobs)} jobs) attempt {attempt}")
    print(f"{fid}: {len(sh)} shots, {total} frames, {len(jobs)} jobs of ~{math.ceil(total / len(jobs))} frames")
    out(film=fid, sha=sha, frames=total, attempt=attempt, matrix=json.dumps({"include": [{"idx": i, "ranges": r} for i, r in enumerate(jobs)]}))


def render():
    fid, ranges = os.environ["FILM"], os.environ["RANGES"].split()
    t_start = time.time(); n = 0
    for rg in ranges:
        s, f0, f1 = rg.split(":"); f0, f1 = int(f0), int(f1)
        for attempt in range(3):   # film.py skips frames already on disk, so a retry resumes
            r = subprocess.run([PY, f"productions/{fid}/film.py", "shot", s, str(f0), str(f1)], cwd=REPO,
                               text=True, capture_output=True)
            log = r.stdout + r.stderr
            missing = [f for f in range(f0, f1) if not os.path.exists(f"{REPO}/out/toon3d/{fid}/frames/{s}/{f:04d}.png")]
            if not missing: break
            print(f"shot {s} {f0}-{f1}: try {attempt + 1} left {len(missing)} frames\n{log[-1500:]}", flush=True)
        else:
            raise SystemExit(f"shot {s} frames {f0}-{f1} failed 3 times")
        n += f1 - f0
        print(f"shot {s} frames {f0}-{f1} ok, {n} frames in {(time.time() - t_start) / 60:.1f} min "
              f"({(time.time() - t_start) / max(n, 1):.1f} s/frame)", flush=True)


def check():
    fid = os.environ["FILM"]; test = int(os.environ.get("TEST_FRAMES", 0) or 0); bad = []
    for s, nf in shots(fid):
        want = min(nf, test) if test else nf
        d = f"{REPO}/out/toon3d/{fid}/frames/{s}"
        have = sum(os.path.exists(f"{d}/{f:04d}.png") for f in range(want))
        if have < want: bad.append(f"{s}: {have}/{want}")
        elif not test: open(f"{d}/.done", "w").write("ok")
    if bad: raise SystemExit("missing frames: " + ", ".join(bad))
    print("all frames present")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "finish":   # assemble + thumbnail + next free slot + publish branch (exits with "STATUS: ...")
        rn.finish({"id": os.environ["FILM"], "sha": os.environ["SHA"], "started": int(os.environ.get("STARTED", time.time()))})
    elif cmd == "heartbeat":
        rn.heartbeat({"id": os.environ["FILM"], "sha": os.environ["SHA"]}, "gh: " + " ".join(sys.argv[2:]))
    else:
        {"plan": plan, "render": render, "check": check}[cmd]()
