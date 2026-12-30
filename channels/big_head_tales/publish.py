"""Big Head Tales: give a finished film its evening slot.

Reads productions/<film>/publish.json ("due_at", optional) and writes the slot back: due_at if that evening is free, else the
next free one. It posts nothing: yt_direct.py takes the film from its publish branch and uploads it straight to YouTube
(until 30 Dec 2026 this script sent it to Buffer, which now refuses YouTube posts on its free plan).
"""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def other_dues(film):
    """The evening of every other Big Head Tales film (publish branches)."""
    from channels.big_head_tales import render_next as rn, slots
    rn.fetch("publish/big-head-tales/")
    read = lambda b: lambda name: rn.sh(f"git show origin/publish/big-head-tales/{b}:productions/{b}/{name}", check=False)
    return [d for d in (slots.due(read(b)) for b in rn.branches("publish/big-head-tales/") if b != film) if d]


def main(film):
    from channels.big_head_tales import slots
    p = os.path.join("productions", film, "publish.json"); spec = json.load(open(p))
    if spec.get("manual"): print("manual: this film is posted another way (see publish_cancelled.json)"); return
    if os.path.exists(os.path.join("productions", film, "publish_result.json")): print("already posted or scheduled"); return
    due = spec.get("due_at"); due = datetime.datetime.fromisoformat(due.replace("Z", "+00:00")) if due else None
    t = slots.accept(due, other_dues(film), datetime.datetime.now(datetime.timezone.utc))
    spec["due_at"] = t.strftime("%Y-%m-%dT%H:%M:%SZ"); json.dump(spec, open(p, "w"), indent=1, ensure_ascii=False)
    print(f"STOCKED: evening slot {spec['due_at']}")


if __name__ == "__main__":
    main(sys.argv[1])
