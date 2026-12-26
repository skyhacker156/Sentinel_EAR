"""Stage E3: one pass over the verified probe's download function. Strict stop on anything but HTTP 200."""
import json
import os
import time
import urllib.parse

import cp_calendar as K
import cp_const as C
import cp_integrity as I

SLEEP_S = 0.4


class Halt(Exception):
    """Raised before a request that must not be sent."""


class Guard:
    """Wraps the probe's http_get. Checks, counts and logs every request before it leaves."""

    def __init__(self, get, log_path):
        self.get, self.log_path = get, log_path
        self.count, self.tripped, self.sent = 0, None, set()
        self.interval = self.page = None

    def begin(self, label):
        self.interval, self.page = label, 0

    def _log(self, rec):
        with open(self.log_path, "a", encoding="ascii", newline="\n") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def __call__(self, url, creds):
        if self.tripped:
            raise Halt(self.tripped)
        if self.count >= C.MAX_REQUESTS:
            self.tripped = "REQUEST_CEILING"
            raise Halt(self.tripped)
        u = urllib.parse.urlsplit(url)
        p = dict(urllib.parse.parse_qsl(u.query))
        fixed = {"symbols": C.SYMBOL, "feed": C.FEED, "adjustment": C.ADJUSTMENT, "timeframe": C.TIMEFRAME}
        if (u.scheme, u.netloc, u.path) != ("https", "data.alpaca.markets", "/v2/stocks/bars") or \
                any(p.get(k) != v for k, v in fixed.items()) or \
                not C.WINDOW[0] <= p.get("start", "") <= p.get("end", "") <= C.WINDOW[1]:   # the sealed period
            self.tripped = "REQUEST_SHAPE"
            raise Halt(self.tripped)
        key = (p.get("start"), p.get("end"), p.get("page_token"))
        if key in self.sent:                   # a repeated token, consecutive or in a cycle, never leaves
            self.tripped = "DUPLICATE_REQUEST"
            raise Halt(self.tripped)
        self.sent.add(key)
        self.count += 1
        self.page += 1
        seq = self.count
        self._log({"e": "SEND", "seq": seq, "interval": self.interval, "page": self.page, "params": p})
        try:
            status, body, headers, elapsed = self.get(url, creds)
        except BaseException:
            self.tripped = "TRANSPORT_ERROR"
            raise
        self._log({"e": "RECV", "seq": seq, "status": status, "bytes": len(body), "sha256": I.hashlib.sha256(body).hexdigest()})
        if status != 200:
            self.tripped = "HTTP_403" if status == 403 else "NOT_HTTP_200"
        else:
            try:
                I.strict_json(body)
            except (ValueError, RecursionError):
                self.tripped = "INVALID_PAGE"  # the page is stored, and nothing more is requested
        return status, body, headers, elapsed


def acquire(probe, creds, raw, log_path, clock, get=None, sleep=time.sleep):
    """Fetches every interval once. Returns the reason it ended: COMPLETE or a stop category."""
    guard = Guard(get or probe.http_get, log_path)
    try:
        for i, (label, first, last) in enumerate(K.intervals(clock)):
            if i:
                sleep(SLEEP_S)
            folder = os.path.join(raw, label)
            os.makedirs(folder)
            guard.begin(label)
            params = {"symbols": C.SYMBOL, "timeframe": C.TIMEFRAME, "start": K.iso(first), "end": K.iso(last),
                      "limit": C.PAGE_LIMIT, "feed": C.FEED, "adjustment": C.ADJUSTMENT}
            # One page beyond the remaining allowance, so that Guard is what refuses request 325.
            _, state = probe.fetch_paged("bars", params, C.MAX_REQUESTS - guard.count + 1, creds, folder, guard, sleep)
            if state != "COMPLETE" or guard.tripped:
                return guard.tripped or "INVALID_PAGE"
    except Halt as e:
        return str(e)
    return "COMPLETE"
