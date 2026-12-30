"""Big Head Tales: take a film out of the Buffer queue (it was remade, or posted another way, e.g. Upload-Post).

    python channels/big_head_tales/cancel_post.py <film> "<reason>"

Run on the film's publish/big-head-tales/<film> branch. Deletes its scheduled Buffer post (if any), moves
publish_result.json to publish_cancelled.json, marks publish.json "manual" and drops its due_at, so publish.py,
yt_direct.py and the slot guard all leave it alone and its 7 PM IST slot is free again.
"""
import datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from kk import buffer  # noqa: E402


def main(film, reason):
    d = os.path.join("productions", film)
    res_p, spec_p = os.path.join(d, "publish_result.json"), os.path.join(d, "publish.json")
    note = {"reason": reason, "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    if os.path.exists(res_p):
        res = json.load(open(res_p)); note["was"] = res
        r = res.get("result") or ""
        if r.startswith("buffer-scheduled:"):
            pid = r.split(":", 1)[1]
            try:
                st = buffer.post_status(pid); note["status_before"] = st.get("status")
                if st.get("status") == "sent":
                    raise SystemExit(f"{film}: Buffer post {pid} was already SENT ({st.get('externalLink')}); not cancelling")
                note["deleted"] = buffer.delete_post(pid)
            except SystemExit:
                raise
            except Exception as e:   # already deleted by hand in Buffer, etc.
                note["delete_error"] = str(e)[:300]
            print(f"{film}: Buffer post {pid}: {note.get('deleted') and 'deleted' or note.get('delete_error')}")
        os.remove(res_p)
    spec = json.load(open(spec_p)); note["due_at_was"] = spec.pop("due_at", None); spec["manual"] = True
    json.dump(spec, open(spec_p, "w"), indent=1, ensure_ascii=False)
    json.dump(note, open(os.path.join(d, "publish_cancelled.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(note, ensure_ascii=False)); return note


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "")
