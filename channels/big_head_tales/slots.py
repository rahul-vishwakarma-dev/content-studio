"""Big Head Tales posting slots: one Short a day in the evening, spaced so Buffer never refuses it.

Buffer free plan allows 1 YouTube post per channel per rolling 24 h. On 19 Dec 2026 a post exactly 24 h after the
one before failed with "daily posting limit for this channel has been reached", so every post keeps GAP (24 h
10 min) from every other Big Head Tales post, sent or scheduled.

Slots start at 7:00 PM IST (13:30 UTC, Rahul 17 Dec). When yesterday's post was later than that, today's slot moves
to yesterday's time + 10 min (7:00, 7:10, 7:20 ...). Past 9:00 PM IST the drift stops: that day is skipped and the
next day starts again at 7:00 PM.
"""
import datetime as dt

UTC = dt.timezone.utc
SLOT_H, SLOT_M = 13, 30                      # 13:30 UTC = 7:00 PM IST
LATEST_H, LATEST_M = 15, 30                  # 15:30 UTC = 9:00 PM IST: no later than this
GAP = dt.timedelta(hours=24, minutes=10)     # Buffer's limit is a rolling 24 h; keep 10 min spare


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
