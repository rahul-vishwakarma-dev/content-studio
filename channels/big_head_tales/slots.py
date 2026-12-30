"""Big Head Tales evening slots: one Short a day at 7:00 PM IST (13:30 UTC, Rahul 17 Dec).

yt_direct.py uploads each film straight to YouTube for its slot (since 30 Dec 2026), so Buffer's rolling 24 h limit no
longer shifts the time. GAP only keeps two films off the same evening.
"""
import datetime as dt, json

UTC = dt.timezone.utc
SLOT_H, SLOT_M = 13, 30                      # 13:30 UTC = 7:00 PM IST
LATEST_H, LATEST_M = 15, 30                  # 15:30 UTC = 9:00 PM IST: no later than this
GAP = dt.timedelta(hours=20)                  # one film an evening


def due(read):
    """The evening a film is planned for, or None. read(name) = the text of that file on the film's publish branch ("" = none)."""
    for name, key in (("youtube_direct.json", "publish_at"), ("publish_result.json", "due_at"), ("publish.json", "due_at")):
        try: t = dt.datetime.fromisoformat(json.loads(read(name))[key].replace("Z", "+00:00"))
        except Exception: continue
        return t if t.hour >= 12 else None   # the 2 PM IST posts have their own slot


def clear(t, dues):
    """True if t is at least GAP away from every other post."""
    return all(abs(t - d) >= GAP for d in dues)


def _ceil10(t):
    t = t.replace(second=0, microsecond=0)
    return t + dt.timedelta(minutes=(-t.minute) % 10)


def next_slot(dues, earliest):
    """The first evening slot at or after `earliest` that is GAP clear of every time in `dues`."""
    day = earliest.astimezone(UTC).replace(hour=SLOT_H, minute=SLOT_M, second=0, microsecond=0)
    for _ in range(400):
        latest = day.replace(hour=LATEST_H, minute=LATEST_M)
        t = max(day, _ceil10(earliest)) if earliest > day else day
        while t <= latest:
            near = [d for d in dues if abs(t - d) < GAP]
            if not near:
                return t
            # only posts before t can be waited out today; one after t means this day is taken
            if any(d >= t for d in near):
                break
            t = _ceil10(max(near) + GAP)
        day += dt.timedelta(days=1)
    raise RuntimeError("no free slot in 400 days")


def accept(due_at, dues, now):
    """due_at as asked if it is ahead and GAP clear, else the next free slot."""
    if due_at and due_at >= now + dt.timedelta(minutes=5) and clear(due_at, dues):
        return due_at
    return next_slot(dues, now + dt.timedelta(minutes=5))
