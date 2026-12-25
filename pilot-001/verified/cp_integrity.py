"""Acquisition-integrity checks I1 to I7. Computes no return and no event."""
import datetime as dt
import hashlib
import json
import math
import os
import re

import cp_calendar as K
import cp_const as C

TS = re.compile(r"\A[0-9]{4}-[0-9]{2}-[0-9]{2}T(?:[01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9](?:\.([0-9]{1,9}))?Z\Z")
FIELDS = {"t", "o", "h", "l", "c", "v"}


class CustodyBroken(Exception):
    """The log, a page or the integrity result is not the one the authorized summary stands for."""


def pages_match(raw, log):
    """True if every page on disk has the digest its log record gives. Reads digests only, no content."""
    got = {r["seq"]: r["sha256"] for r in log if r["e"] == "RECV"}
    try:
        for r in log:
            if r["e"] == "SEND":
                with open(page_path(raw, r["interval"], r["page"]), "rb") as f:
                    if hashlib.sha256(f.read()).hexdigest() != got.get(r["seq"]):
                        return False
    except OSError:
        return False
    return True


CHECKS = ("I1", "I2", "I3", "I4", "I5", "I6", "I7")


def parse_ts(s):
    """Strict RFC 3339 UTC -> (epoch seconds, True if it has no sub-second part). Raises ValueError."""
    m = TS.match(s) if isinstance(s, str) else None
    if not m:
        raise ValueError("timestamp")
    t = dt.datetime.fromisoformat(s[:19]).replace(tzinfo=dt.timezone.utc)
    return int(t.timestamp()), not int(m.group(1) or 0)


def _constant(name):
    raise ValueError("not JSON: " + name)


def _finite(text):
    v = float(text)
    if not math.isfinite(v):
        raise ValueError("number out of range")
    return v


def _no_duplicates(pairs):
    d = dict(pairs)
    if len(d) != len(pairs):
        raise ValueError("duplicate key")
    return d


def strict_json(body):
    """RFC 8259 only: UTF-8 without a mark, no NaN or Infinity, no number that decodes to one, no repeated key."""
    return json.loads(body.decode("utf-8"), object_pairs_hook=_no_duplicates, parse_constant=_constant, parse_float=_finite)


def valid_price(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return None
    try:
        v = float(x)
    except OverflowError:
        return None
    return v if math.isfinite(v) and v > 0 else None


def valid_bar(b):
    """(o, h, l, c) as floats, or None."""
    p = [valid_price(b.get(k)) for k in "ohlc"]
    if None in p:
        return None
    o, h, l, c = p
    return (o, h, l, c) if l <= min(o, c) and max(o, c) <= h else None


def read_page(path, sha):
    """Structurally valid SPY page whose bytes match the logged digest, or None."""
    try:
        with open(path, "rb") as f:
            body = f.read()
        if hashlib.sha256(body).hexdigest() != sha:
            return None
        doc = strict_json(body)
    except (OSError, ValueError, RecursionError):
        return None
    if not isinstance(doc, dict) or "bars" not in doc or "next_page_token" not in doc:
        return None
    token, bars = doc["next_page_token"], doc["bars"]
    if token is not None and not (isinstance(token, str) and token):
        return None
    if bars is None:
        bars = {}
    if not isinstance(bars, dict) or set(bars) - {C.SYMBOL}:
        return None
    rows = bars.get(C.SYMBOL, [])
    if not isinstance(rows, list) or not all(isinstance(b, dict) and FIELDS <= set(b) for b in rows):
        return None
    return rows, token


def page_path(raw, label, page):
    return os.path.join(raw, label, "bars_p%03d.json" % page)


def log_custody(path):
    """Digest and record count of the request log. The log holds each page's digest, so this binds every page too."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        return None
    return {"request_log_sha256": hashlib.sha256(data).hexdigest(), "request_log_records": data.count(b"\n")}


def read_log(path, sha=None):
    """Parses the log. If sha is given, the bytes parsed are the bytes that were hashed."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        raise CustodyBroken("request log")
    if sha is not None and hashlib.sha256(data).hexdigest() != sha:
        raise CustodyBroken("request log")
    return [json.loads(line) for line in data.decode("ascii").splitlines()]


def check(raw, log, sessions, clock):
    """Returns (summary, bars per session). The bars are None unless every check passes."""
    sent = [r for r in log if r["e"] == "SEND"]
    got = {r["seq"]: r for r in log if r["e"] == "RECV"}
    res = dict.fromkeys(CHECKS, "NOT_EVALUATED")
    n = {"requests": len(sent), "pages_ok": 0, "bars_total": 0, "bars_in_sessions": 0, "bars_outside_hours": 0,
         "bars_other_dates": 0, "bad_timestamps": 0, "bad_bars": 0, "sessions_required": len(sessions),
         "sessions_without_bars": 0}

    # I1: the requested intervals themselves tile the sample.
    chunks = []
    for r in sent:
        item = (r["interval"], r["params"].get("start"), r["params"].get("end"))
        if not chunks or chunks[-1] != item:
            chunks.append(item)
    try:
        edges = [(parse_ts(a)[0], parse_ts(b)[0]) for _, a, b in chunks]
        tiled = (bool(edges) and edges[0][0] == clock.epoch(C.FIRST_DATE, 0, 0)
                 and edges[-1][1] == clock.epoch(C.LAST_DATE, 23, 59)
                 and all(a <= b for a, b in edges)
                 and all(q[0] == p[1] + 60 for p, q in zip(edges, edges[1:])))
    except ValueError:
        tiled = False
    res["I1"] = "PASS" if tiled else "FAIL"

    # I3 and I4: read from the log written before each request went out.
    keys = [(r["interval"], r["params"].get("page_token")) for r in sent]
    res["I3"] = "PASS" if len(sent) <= C.MAX_REQUESTS and len(set(keys)) == len(keys) else "FAIL"
    want = {"symbols": C.SYMBOL, "feed": C.FEED, "adjustment": C.ADJUSTMENT, "timeframe": C.TIMEFRAME}
    res["I4"] = "PASS" if sent and all(all(r["params"].get(k) == v for k, v in want.items()) for r in sent) else "FAIL"

    # I2: every page 200 and valid; every interval's token chain intact and ended by null.
    days = {K.day_number(d): i for i, d in enumerate(sessions)}
    table = [[None] * C.MINUTES for _ in sessions]
    ok2 = bool(sent)
    prev, ordered, aligned, inside = None, True, True, True
    by_chunk = {}
    for r in sent:
        by_chunk.setdefault(r["interval"], []).append(r)
    for label, reqs in by_chunk.items():
        token = None
        for i, r in enumerate(reqs, 1):
            a = got.get(r["seq"])
            page = None
            if a and a["status"] == 200 and r["page"] == i and r["params"].get("page_token") == token:
                if i == 1 or token is not None:
                    page = read_page(page_path(raw, label, i), a["sha256"])
            if page is None:
                ok2 = False
                break
            n["pages_ok"] += 1
            rows, token = page
            try:
                lo, hi = parse_ts(r["params"]["start"])[0], parse_ts(r["params"]["end"])[0]
            except (KeyError, ValueError):
                ok2 = False
                break
            for b in rows:
                n["bars_total"] += 1
                try:
                    t, whole = parse_ts(b["t"])
                except ValueError:
                    n["bad_timestamps"] += 1
                    continue
                aligned = aligned and whole and t % 60 == 0
                inside = inside and lo <= t <= hi
                ordered = ordered and (prev is None or t > prev)
                prev = t
                day, m = clock.locate(t)
                if day not in days:
                    n["bars_other_dates"] += 1
                elif not 0 <= m < C.MINUTES:
                    n["bars_outside_hours"] += 1
                else:
                    n["bars_in_sessions"] += 1
                    v = valid_bar(b)
                    if v is None:
                        n["bad_bars"] += 1
                    # Recorded even when invalid, so I6 asks only whether a bar exists.
                    table[days[day]][m] = v or ()
        else:
            ok2 = ok2 and token is None
            continue
        break
    res["I2"] = "PASS" if ok2 else "FAIL"

    # I5 to I7 describe the data and mean something only if the whole response arrived.
    if res["I1"] == res["I2"] == "PASS":
        n["sessions_without_bars"] = sum(all(b is None for b in s) for s in table)
        res["I5"] = "PASS" if not n["bad_timestamps"] and ordered and aligned and inside else "FAIL"
        res["I6"] = "PASS" if n["sessions_without_bars"] == 0 else "FAIL"
        res["I7"] = "PASS" if n["bad_bars"] == 0 else "FAIL"
    ok = all(v == "PASS" for v in res.values())
    return {"checks": res, "counts": n, "overall": "PASS" if ok else "FAIL"}, (table if ok else None)
