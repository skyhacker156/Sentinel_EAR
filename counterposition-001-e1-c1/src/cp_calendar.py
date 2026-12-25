"""Session universe S, clock conversion and request intervals. No data needed."""
import datetime as dt
import json
import os
import zoneinfo

import cp_const as C

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
UTC = dt.timezone.utc


def ny():
    """America/New_York from the pinned tzdata package only, never from the operating system."""
    zoneinfo.reset_tzpath(to=[])
    return zoneinfo.ZoneInfo.no_cache("America/New_York")


def derive(cal):
    """Weekdays in the sample, minus full closures, minus early closes."""
    skip = set(cal["full_closures"]) | set(cal["early_closes"])
    d, end, out = dt.date.fromisoformat(C.FIRST_DATE), dt.date.fromisoformat(C.LAST_DATE), []
    while d <= end:
        if d.weekday() < 5 and d.isoformat() not in skip:
            out.append(d.isoformat())
        d += dt.timedelta(days=1)
    return out


def load_sessions():
    """The pinned list of S. It must equal the list derived from the pinned closures."""
    with open(os.path.join(DATA, "CALENDAR.json"), encoding="ascii") as f:
        cal = json.load(f)
    with open(os.path.join(DATA, "SESSIONS.txt"), encoding="ascii") as f:
        listed = f.read().split()
    if listed != derive(cal) or len(listed) != C.SESSIONS_COUNT:
        raise ValueError("session list does not match the pinned calendar")
    return listed


class Clock:
    """UTC epoch seconds -> (New York date, minutes after 09:30). Offsets change only on whole UTC hours."""

    def __init__(self):
        self.tz, self.cache = ny(), {}

    def offset(self, epoch):
        h = epoch // 3600
        if h not in self.cache:
            self.cache[h] = int(dt.datetime.fromtimestamp(h * 3600, UTC).astimezone(self.tz).utcoffset().total_seconds())
        return self.cache[h]

    def locate(self, epoch):
        local = epoch + self.offset(epoch)
        day, sec = divmod(local, 86400)
        return day, sec // 60 - 570

    def epoch(self, date, hour, minute):
        y, m, d = map(int, date.split("-"))
        return int(dt.datetime(y, m, d, hour, minute, tzinfo=self.tz).timestamp())


def day_number(date):
    return (dt.date.fromisoformat(date) - dt.date(1970, 1, 1)).days


def iso(epoch):
    return dt.datetime.fromtimestamp(epoch, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def intervals(clock):
    """Monthly chunks of whole New York days, as (label, first minute, last minute), both inclusive."""
    y, m = map(int, C.FIRST_DATE.split("-")[:2])
    out = []
    while "%04d-%02d" % (y, m) <= C.LAST_DATE[:7]:
        first = max("%04d-%02d-01" % (y, m), C.FIRST_DATE)
        ny_, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        last = min((dt.date(ny_, nm, 1) - dt.timedelta(days=1)).isoformat(), C.LAST_DATE)
        out.append(("%04d-%02d" % (y, m), clock.epoch(first, 0, 0), clock.epoch(last, 23, 59)))
        y, m = ny_, nm
    return out
