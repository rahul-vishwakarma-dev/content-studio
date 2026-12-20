"""Big Head Tales: move stocked Shorts into Buffer when their slot is near (runs daily on GitHub Actions).

Finished films wait on branches publish/big-head-tales/<id> with publish.json due_at set to their 7:00 PM IST
slot. publish.py only sends a film to Buffer when its slot is within STOCK_DAYS (Buffer free plan holds max 10
queued posts), so films further out stay "stocked". This script checks every such branch once a day and runs
publish.py for the ones that are now due, committing publish_result.json back to each branch.
"""
import json, os, subprocess, sys, datetime as dt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from channels.big_head_tales import slots  # noqa: E402  (imported now: later checkouts of old branches lack it)

def git(*a, check=True):
    return subprocess.run(["git", *a], text=True, capture_output=True, check=check).stdout.strip()

def main():
    git("fetch", "-q", "origin", "+refs/heads/publish/big-head-tales/*:refs/remotes/origin/publish/big-head-tales/*")
    refs = git("for-each-ref", "--format=%(refname:short)", "refs/remotes/origin/publish/big-head-tales").split()
    now = dt.datetime.now(dt.timezone.utc); limit = now + dt.timedelta(days=6); failed = 0
    for ref in sorted(refs):
        film = ref.rsplit("/", 1)[1]; d = f"productions/{film}"
        if subprocess.run(["git", "cat-file", "-e", f"{ref}:{d}/publish_result.json"]).returncode == 0:
            try:
                res = json.loads(git("show", f"{ref}:{d}/publish_result.json"))
                if res.get("result"):
                    due = dt.datetime.fromisoformat(res["due_at"].replace("Z", "+00:00"))
                    # failed in Buffer (e.g. channel daily limit)? give it the next free slot so it still goes out
                    if now - dt.timedelta(days=2) < due < now and "buffer-scheduled:" in res["result"]:
                        sys.path.insert(0, "."); from kk import buffer
                        st = buffer.post_status(res["result"].split("buffer-scheduled:")[-1])
                        print(f"{film}: buffer status {st.get('status')} {st.get('externalLink') or ''}")
                        if st.get("status") == "error":
                            print(f"!! {film} failed in Buffer: {(st.get('error') or {}).get('message')}; rescheduling")
                            git("checkout", "-q", "-B", f"rel-{film}", ref)
                            os.remove(f"{d}/publish_result.json")
                            dues = []
                            for r2 in refs:
                                f2 = r2.rsplit("/", 1)[1]
                                if f2 == film: continue
                                for fn in ("publish_result.json", "publish.json"):
                                    try:
                                        dd = json.loads(git("show", f"{r2}:productions/{f2}/{fn}")).get("due_at")
                                    except Exception: dd = None
                                    if dd:
                                        dues.append(dt.datetime.fromisoformat(dd.replace("Z", "+00:00"))); break
                            slot = slots.next_slot(dues, now + dt.timedelta(hours=1))
                            spec = json.load(open(f"{d}/publish.json")); spec["due_at"] = slot.strftime("%Y-%m-%dT%H:%M:%SZ")
                            json.dump(spec, open(f"{d}/publish.json", "w"), indent=1, ensure_ascii=False)
                            git("add", "-A", d); git("commit", "-qm", f"Big Head Tales: {film} failed in Buffer, moved to {spec['due_at']}")
                            git("push", "-q", "origin", f"HEAD:refs/heads/publish/big-head-tales/{film}")
                            failed += 1  # makes the run red so the failure is visible in Actions
                        continue
                    # posted 3+ days ago: free the R2 copy (YouTube has it now)
                    due = dt.datetime.fromisoformat(res["due_at"].replace("Z", "+00:00"))
                    if due < now - dt.timedelta(days=3):
                        subprocess.run([sys.executable, "channels/big_head_tales/r2.py", "delete", film])
                    continue
            except Exception: pass
        try: due = json.loads(git("show", f"{ref}:{d}/publish.json")).get("due_at")
        except Exception: continue
        if not due or dt.datetime.fromisoformat(due.replace("Z", "+00:00")) > limit:
            print(f"{film}: stocked (due {due})"); continue
        print(f"== {film}: due {due}, sending to Buffer")
        git("checkout", "-q", "-B", f"rel-{film}", ref)
        r = subprocess.run([sys.executable, "channels/big_head_tales/publish.py", film], text=True, capture_output=True)
        print(r.stdout[-1500:], r.stderr[-1500:])
        open(f"{d}/last_upload_log.txt", "w").write(r.stdout + r.stderr)
        git("add", f"{d}/last_upload_log.txt", f"{d}/publish.json")  # due_at may be moved by publish.py's 24 h guard
        if os.path.exists(f"{d}/publish_result.json"): git("add", f"{d}/publish_result.json")
        if git("diff", "--cached", "--name-only"):
            git("commit", "-qm", f"Big Head Tales: upload result for {film}")
            git("push", "-q", "origin", f"HEAD:refs/heads/publish/big-head-tales/{film}")
        failed += r.returncode != 0
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main()
