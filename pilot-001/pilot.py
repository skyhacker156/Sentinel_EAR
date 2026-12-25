"""PILOT-001. EXPLORATORY. NOT VERSION D. NOT EVIDENCE ABOUT P.

Outcome-concealed snapshot of SPY on ten fixed sessions. Usage: pilot.py preflight | run
Exit codes: 0 finished; 2 refused, nothing spent; 10 stopped, the single attempt is spent.
Returns are never calculated: the one function that turns prices into returns is replaced before the scan runs.
"""
import hashlib
import json
import os
import re
import sys
import time
import urllib.parse

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "verified"))

import cp_core as X  # noqa: E402
import cp_integrity as I  # noqa: E402
import probe  # noqa: E402

LABEL = "EXPLORATORY. NOT VERSION D. NOT EVIDENCE ABOUT P. RETURNS NOT CALCULATED."
VERSION = "PILOT-001-B v1"
FOLDER = "PILOT_001_EXPLORATORY"
SESSIONS = tuple("2026-12-%02d" % d for d in (1, 2, 3, 4, 7, 8, 9, 10, 11, 14))
MAX_REQUESTS = 10
SLEEP_S = 0.4
MANIFEST = "FROZEN_CODE.sha256"


class Refused(Exception):
    """Nothing was spent."""


class Halt(Exception):
    """A request was refused before it left."""


def params(date):
    """Regular hours, 09:30 to 15:59 New York. December is UTC-5. Both ends are inclusive."""
    return {"symbols": "SPY", "timeframe": "1Min", "start": date + "T14:30:00Z", "end": date + "T20:59:00Z",
            "limit": "1000", "feed": "sip", "adjustment": "raw"}


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def code_identity(root=ROOT):
    """Hash of the manifest, once every listed file matches and no unlisted Python file is present."""
    path = os.path.join(root, MANIFEST)
    try:
        with open(path, encoding="ascii") as f:
            listed = dict(reversed(line.rstrip("\n").split("  ")) for line in f)
        for name, want in listed.items():
            if sha(os.path.join(root, *name.split("/"))) != want:
                raise Refused("checksum mismatch: " + name)
    except (OSError, ValueError):
        raise Refused("code manifest unreadable or a listed file is missing")
    present = ["verified/" + n for n in os.listdir(os.path.join(root, "verified"))]
    present += [n for n in os.listdir(root) if n.endswith((".py", ".pyc", ".pyd"))]
    if set(present) - set(listed):
        raise Refused("unlisted code file present")
    return sha(path)


def base_dir():
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME")
    if not home:
        raise Refused("no home folder")
    return os.path.join(home, "SentinelRuns", FOLDER)


def preflight(base):
    if sys.version_info[:2] != (3, 12) or sys.maxsize < 2**32:
        raise Refused("64-bit Python 3.12 required")
    if os.path.lexists(base):
        raise Refused("a pilot run already exists; there is no second one")


def credentials(env):
    pair = (env.pop("APCA_API_KEY_ID", ""), env.pop("APCA_API_SECRET_KEY", ""))
    if not all(re.fullmatch(r"[A-Za-z0-9/+=_-]{8,128}", x) for x in pair):
        raise Refused("credentials are missing or malformed; nothing was sent")
    return pair


class Guard:
    """Allows exactly the ten planned requests, once each and in order. Logs each before it leaves."""

    def __init__(self, get, log_path):
        self.get, self.log_path, self.count, self.tripped = get, log_path, 0, None

    def log(self, rec):
        with open(self.log_path, "a", encoding="ascii", newline="\n") as f:
            f.write(json.dumps(rec, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def __call__(self, url, creds):
        u = urllib.parse.urlsplit(url)
        q = dict(urllib.parse.parse_qsl(u.query))
        if self.tripped or self.count >= MAX_REQUESTS:
            raise Halt(self.tripped or "REQUEST_CEILING")
        if (u.scheme, u.netloc, u.path) != ("https", "data.alpaca.markets", "/v2/stocks/bars") or \
                q != params(SESSIONS[self.count]):
            self.tripped = "REQUEST_NOT_PLANNED"
            raise Halt(self.tripped)
        self.count += 1
        self.tripped = "TRANSPORT_ERROR"
        self.log({"e": "SEND", "seq": self.count, "session": SESSIONS[self.count - 1]})
        status, body, headers, elapsed = self.get(url, creds)
        self.log({"e": "RECV", "seq": self.count, "status": status, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
        self.tripped = None if status == 200 else "HTTP_403" if status == 403 else "NOT_HTTP_200"
        return status, body, headers, elapsed


def load(path, digest, date):
    """390 entries of (o, h, l, c) or None, or None if the page is not valid."""
    page = I.read_page(path, digest)
    if page is None or page[1] is not None or not page[0]:
        return None
    lo, prev, bars = I.parse_ts(date + "T14:30:00Z")[0], None, [None] * 390
    for b in page[0]:
        try:
            t, whole = I.parse_ts(b["t"])
        except ValueError:
            return None
        m, rest = divmod(t - lo, 60)
        v = I.valid_bar(b)
        if v is None or not whole or rest or not 0 <= m < 390 or (prev is not None and t <= prev):
            return None
        prev, bars[m] = t, v
    return bars


def count_events(bars):
    """The verified scan, with its return function removed for the duration."""
    real = X.rho
    X.rho = lambda *_: None
    try:
        usable = X.usable(bars)
        events, excluded = X.scan_session(0, bars) if usable else ([], 0)
    finally:
        X.rho = real
    fails = sum(e.F for e in events)
    return {"bars": sum(b is not None for b in bars), "missing_minutes": sum(b is None for b in bars), "usable": usable,
            "breakouts": len(events) + excluded, "excluded": excluded, "failures": fails, "holds": len(events) - fails}


KEYS = {"bars", "missing_minutes", "usable", "breakouts", "excluded", "failures", "holds"}


def conceal_check(out):
    """Refuses to publish anything but the fixed labels, whole-number counts and timings."""
    if set(out) != {"label", "version", "code_sha256", "ended", "requests", "bytes", "sessions", "totals", "log_sha256", "seconds"}:
        raise ValueError("fields")
    rows = [dict(r) for r in out["sessions"]]
    if [r.pop("date") for r in rows] != list(SESSIONS[:len(rows)]):
        raise ValueError("dates")
    for r in rows + ([out["totals"]] if out["totals"] else []):
        if set(r) - {"usable_sessions"} != KEYS - ({"usable"} if "usable_sessions" in r else set()) or \
                not all(type(v) in (int, bool) and v >= 0 for v in r.values()):
            raise ValueError("counts")
    if set(out["seconds"]) != {"acquisition", "processing"} or not all(type(v) is float for v in out["seconds"].values()):
        raise ValueError("seconds")


def run(base, code, creds, get=None, sleep=time.sleep, identity=code_identity):
    preflight(base)
    if identity() != code:
        raise Refused("code changed since it was checked")
    try:
        os.makedirs(os.path.dirname(base), exist_ok=True)
        os.mkdir(base)                         # atomic: this folder is the single-use lock
    except FileExistsError:
        raise Refused("a pilot run already exists; there is no second one")
    raw, log = os.path.join(base, "raw"), os.path.join(base, "REQUEST_LOG.jsonl")
    guard, ended, rows = Guard(get or probe.http_get, log), "INTERNAL_ERROR", []
    t0 = t1 = time.perf_counter()
    try:
        for i, date in enumerate(SESSIONS):
            if i:
                sleep(SLEEP_S)
            folder = os.path.join(raw, date)
            os.makedirs(folder)
            _, state = probe.fetch_paged("bars", params(date), 1, creds, folder, guard, sleep)
            if state != "COMPLETE" or guard.tripped:
                ended = guard.tripped or ("UNEXPECTED_SECOND_PAGE" if state == "TRUNCATED_AT_CAP" else "INVALID_PAGE")
                break
        else:
            ended = "COMPLETE"
        t1 = time.perf_counter()
        if ended == "COMPLETE":
            digests = {r["seq"]: r["sha256"] for r in I.read_log(log) if r["e"] == "RECV"}
            for i, date in enumerate(SESSIONS, 1):
                bars = load(os.path.join(raw, date, "bars_p001.json"), digests[i], date)
                if bars is None:
                    ended = "INVALID_DATA"
                    break
                rows.append(dict(count_events(bars), date=date))
        if identity() != code:
            ended = "CODE_CHANGED"
    except Halt as e:
        ended = str(e)
    except BaseException:                      # includes Ctrl+C: the attempt is spent
        ended = guard.tripped or "INTERNAL_ERROR"
    if ended != "COMPLETE":
        rows = []
    t2 = time.perf_counter()
    totals = None
    if rows:
        totals = {k: sum(r[k] for r in rows) for k in sorted(KEYS - {"usable"})}
        totals["usable_sessions"] = sum(r["usable"] for r in rows)
    received = [r["bytes"] for r in I.read_log(log) if r["e"] == "RECV"] if os.path.exists(log) else []
    out = {"label": LABEL, "version": VERSION, "code_sha256": code, "ended": ended, "requests": guard.count, "bytes": sum(received),
           "sessions": rows, "totals": totals, "log_sha256": sha(log) if os.path.exists(log) else None,
           "seconds": {"acquisition": round(max(t1 - t0, 0.0) if t1 > t0 else t2 - t0, 2), "processing": round(t2 - t1 if t1 > t0 else 0.0, 3)}}
    conceal_check(out)
    with open(os.path.join(base, "PILOT_SUMMARY.json"), "x", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(out, indent=1, sort_keys=True) + "\n")
    return (0 if ended == "COMPLETE" else 10), out


def show(out):
    print(LABEL)
    print("ENDED: %s | requests %d | bytes %d" % (out["ended"], out["requests"], out["bytes"]))
    for r in out["sessions"]:
        print("%(date)s  bars %(bars)3d  missing %(missing_minutes)3d  usable %(usable)-5s  breakouts %(breakouts)2d  "
              "excluded %(excluded)d  failures %(failures)2d  holds %(holds)2d" % r)
    if out["totals"]:
        print("TOTAL       " + "  ".join("%s %d" % kv for kv in sorted(out["totals"].items())))
    print("seconds: acquisition %(acquisition)s, processing %(processing)s" % out["seconds"])


def main(argv):
    try:
        if len(argv) != 2 or argv[1] not in ("preflight", "run"):
            raise Refused("unknown command")
        code, base = code_identity(), base_dir()
        if argv[1] == "preflight":
            preflight(base)
            print("CODE_SHA256=" + code)
            print("PREFLIGHT OK")
            return 0
        rc, out = run(base, code, credentials(os.environ))
        show(out)
        print("SUMMARY_SHA256=" + sha(os.path.join(base, "PILOT_SUMMARY.json")))
        return rc
    except Refused as e:
        print("REFUSED: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
