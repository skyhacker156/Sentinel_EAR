"""MARKET-014-A founder-local SIP feasibility probe (read-only), corrected C1.

Fixed, predetermined requests against Alpaca's historical market data API
(data.alpaca.markets, GET only). Verifies entitlement, feed identity,
pagination, timestamp integrity, coverage and request/storage burden.

It never computes or prints prices, spreads or returns. Raw pages are kept
locally under <out>/raw/ and must never be committed. Credentials come only
from the environment variables APCA_API_KEY_ID / APCA_API_SECRET_KEY and are
never printed, logged or written.

C1 corrections (MARKET-014-A-V findings 1-4):
  1. HTTP redirects are rejected before any follow-up request is made.
  2. A page counts only if HTTP 200 and structurally valid; PASS needs a
     complete chain ending in a null token. Bars entitlement failure stops
     the probe before any quote request.
  3. Timestamps must match a strict RFC-3339 UTC pattern; regular-session
     coverage counts unique minute starts in [14:30, 21:00) UTC.
  4. The shareable summary holds only validated values and fixed categories.

Exit codes: 0 = probe completed (see verdicts), 2 = refused before any request,
3 = aborted during probing.
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "MARKET-014-A probe v1-C2"
HOST = "data.alpaca.markets"
BASE = "https://" + HOST + "/v2/stocks"
FEED = "sip"  # fixed; no IEX fallback exists in this script
SYMBOLS = ("SPY", "QQQ")
SESSION_DATE = "2026-12-15"  # Tuesday, regular session, EST (UTC-5)
REG_START, REG_END = "2026-12-15T14:30:00Z", "2026-12-15T21:00:00Z"  # half-open [start, end)
BARS = {"timeframe": "1Min", "start": "2026-12-15T14:30:00Z", "end": "2026-12-15T21:00:00Z",
        "limit": 500, "max_pages": 4}           # limit 500 forces pagination (~780 bars)
QUOTES = {"start": "2026-12-15T17:00:00Z", "end": "2026-12-15T17:01:00Z",
          "limit": 10000, "max_pages": 40}       # one midday minute, both symbols
SLEEP_S = 0.4                                    # well under the 200 req/min Basic limit
TIMEOUT_S = 60
MIN_COVERAGE = 380
ALLOWED_PARAMS = {"symbols", "timeframe", "start", "end", "limit", "feed", "page_token", "adjustment", "sort"}
BAR_FIELDS = {"t", "o", "h", "l", "c", "v", "n", "vw"}
TS_RE = re.compile(r"\A(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})(?:\.(\d{1,9}))?Z\Z")
CODE_RE = re.compile(r"\A[A-Z]\Z")
TAPES = {"A", "B", "C"}
CT_RE = re.compile(r"\Aapplication/json(; ?charset=utf-8)?\Z", re.I)
DIGITS_RE = re.compile(r"\A\d{1,7}\Z")
TOKEN_RE = re.compile(r"\A[A-Za-z0-9+/=_\-]{1,512}\Z")
NET_ERRORS = {"URLError", "TimeoutError", "socket.timeout", "ConnectionResetError", "ConnectionRefusedError",
              "SSLError", "RemoteDisconnected", "IncompleteRead", "OSError"}


class Refused(Exception):
    pass


class RedirectRejected(Exception):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Finding 1: never follow a redirect; no follow-up request is built."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RedirectRejected(code)


OPENER = urllib.request.build_opener(NoRedirect)


def _env_creds():
    kid = os.environ.get("APCA_API_KEY_ID", "")
    sec = os.environ.get("APCA_API_SECRET_KEY", "")
    if not kid or not sec:
        raise Refused("credentials not present in environment")
    return kid, sec


def build_url(kind, params):
    if kind not in ("bars", "quotes"):
        raise Refused("unknown endpoint")
    if params.get("feed") != FEED:
        raise Refused("feed must be sip")
    bad = set(params) - ALLOWED_PARAMS
    if bad:
        raise Refused("unexpected parameters")
    if "page_token" in params and not TOKEN_RE.match(str(params["page_token"])):
        raise Refused("invalid page token")
    url = BASE + "/" + kind + "?" + urllib.parse.urlencode(params)
    if urllib.parse.urlsplit(url).hostname != HOST:
        raise Refused("host check failed")
    return url


def status_category(status, body=b""):
    """Finding 4: fixed categories only; server text is never copied."""
    if status == 200:
        return "OK"
    if status == "REDIRECT_REJECTED":
        return "REDIRECT_REJECTED"
    if status is None:
        return "NETWORK_ERROR"
    if 300 <= status < 400:
        return "REDIRECT_REJECTED"
    if status == 401:
        return "UNAUTHORIZED"
    if status == 403:
        return "FORBIDDEN_RECENT_SIP" if b"subscription does not permit" in body else "FORBIDDEN"
    if status == 422:
        return "UNPROCESSABLE"
    if status == 429:
        return "RATE_LIMITED"
    if 500 <= status < 600:
        return "SERVER_ERROR"
    return "HTTP_OTHER"


def safe_headers(hdrs):
    out = {}
    ct = hdrs.get("Content-Type") if hdrs else None
    if ct is not None:
        out["Content-Type"] = "application/json" if CT_RE.match(ct) else "OTHER"
    for k in ("X-RateLimit-Limit", "X-RateLimit-Remaining"):
        v = hdrs.get(k) if hdrs else None
        if isinstance(v, str) and DIGITS_RE.match(v):
            out[k] = int(v)
    return out


def http_get(url, creds, opener=None):
    """Return (status, body_bytes, raw_selected_headers, elapsed_s). GET only, no redirects."""
    req = urllib.request.Request(url, method="GET", headers={
        "APCA-API-KEY-ID": creds[0], "APCA-API-SECRET-KEY": creds[1], "Accept": "application/json"})
    t0 = time.monotonic()
    try:
        with (opener or OPENER).open(req, timeout=TIMEOUT_S) as r:
            body, status, hdrs = r.read(), r.status, r.headers
    except RedirectRejected:
        return "REDIRECT_REJECTED", b"", {}, time.monotonic() - t0
    except urllib.error.HTTPError as e:
        body, status, hdrs = e.read(), e.code, e.headers
    except Exception:  # network failure: category only
        return None, b"", {}, time.monotonic() - t0
    # C2: return raw header strings only; fetch_paged sanitizes exactly once.
    raw = {k: hdrs.get(k) for k in ("Content-Type", "X-RateLimit-Limit", "X-RateLimit-Remaining")
           if hdrs is not None and hdrs.get(k) is not None}
    return status, body, raw, time.monotonic() - t0


def parse_ts(s):
    """Finding 3: strict RFC-3339 UTC with optional 1-9 fractional digits."""
    if not isinstance(s, str):
        raise ValueError("timestamp not a string")
    m = TS_RE.match(s)
    if not m:
        raise ValueError("invalid timestamp")
    base = dt.datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    frac = (m.group(2) or "") + "000000000"
    return int(base.timestamp()) * 10**9 + int(frac[:9])


def valid_page(kind, doc):
    """Finding 2: required page structure."""
    if not isinstance(doc, dict) or "next_page_token" not in doc:
        return False
    tok = doc["next_page_token"]
    if tok is not None and not (isinstance(tok, str) and TOKEN_RE.match(tok)):
        return False
    if kind not in doc:
        return False  # C2: requested payload key must be present (explicit null allowed)
    data = doc[kind]
    if data is None:
        return True  # explicit null: empty page
    if not isinstance(data, dict) or set(data) - set(SYMBOLS):
        return False
    return all(isinstance(v, list) and all(isinstance(x, dict) for x in v) for v in data.values())


def fetch_paged(kind, params, max_pages, creds, raw_dir, get=http_get, sleep=time.sleep):
    """Returns (pages, state); state in COMPLETE / TRUNCATED_AT_CAP / FAILED."""
    pages, token = [], None
    for i in range(max_pages):
        p = dict(params)
        if token:
            p["page_token"] = token
        status, body, hdrs, el = get(build_url(kind, p), creds)
        rec = {"page": i + 1, "category": status_category(status, body), "bytes": len(body),
               "elapsed_s": round(el, 3), "headers": safe_headers(hdrs) if hdrs else {},
               "sha256": hashlib.sha256(body).hexdigest(), "valid": False}
        if raw_dir:
            with open(os.path.join(raw_dir, "%s_p%03d.json" % (kind, i + 1)), "wb") as f:
                f.write(body)
        doc = None
        if status == 200:
            try:
                doc = json.loads(body)
            except ValueError:
                doc = None
            rec["valid"] = valid_page(kind, doc)
        pages.append((rec, doc if rec["valid"] else None))
        if not rec["valid"]:
            return pages, "FAILED"
        token = doc["next_page_token"]
        if not token:
            return pages, "COMPLETE"
        sleep(SLEEP_S)
    return pages, "TRUNCATED_AT_CAP"


def check_bars(pages):
    out = {"symbols": {}}
    lo, hi = parse_ts(BARS["start"]), parse_ts(BARS["end"])          # requested, inclusive
    rlo, rhi = parse_ts(REG_START), parse_ts(REG_END)                # regular session, half-open
    for sym in SYMBOLS:
        ts, bad_ts, unexpected, missing_t = [], 0, 0, 0
        for rec, doc in pages:
            for b in ((doc or {}).get("bars") or {}).get(sym, []) or []:
                unexpected += 1 if set(b) - BAR_FIELDS else 0
                try:
                    ts.append(parse_ts(b.get("t")))
                except ValueError:
                    bad_ts += 1
        reg = {t for t in ts if rlo <= t < rhi}
        out["symbols"][sym] = {
            "count": len(ts) + bad_ts,
            "invalid_timestamps": bad_ts,
            "monotonic": all(a < b for a, b in zip(ts, ts[1:])),
            "duplicates": len(ts) - len(set(ts)),
            "minute_aligned": all(t % (60 * 10**9) == 0 for t in ts),
            "within_requested_interval": all(lo <= t <= hi for t in ts),
            "regular_minute_starts": len(reg),
            "expected_regular_minutes": 390,
            "bars_with_unexpected_fields": unexpected,
        }
    return out


def check_quotes(pages):
    out = {"symbols": {}}
    lo, hi = parse_ts(QUOTES["start"]), parse_ts(QUOTES["end"])
    for sym in SYMBOLS:
        ts, bad_ts, codes, bad_codes, tapes, bad_tapes, conds = [], 0, set(), 0, set(), 0, 0
        for rec, doc in pages:
            for q in ((doc or {}).get("quotes") or {}).get(sym, []) or []:
                try:
                    ts.append(parse_ts(q.get("t")))
                except ValueError:
                    bad_ts += 1
                for k in ("ax", "bx"):
                    v = q.get(k)
                    if isinstance(v, str) and CODE_RE.match(v):
                        codes.add(v)
                    else:
                        bad_codes += 1
                z = q.get("z")
                if z in TAPES:
                    tapes.add(z)
                else:
                    bad_tapes += 1
                conds += 1 if q.get("c") else 0
        out["symbols"][sym] = {
            "count": len(ts) + bad_ts,
            "invalid_timestamps": bad_ts,
            "nondecreasing": all(a <= b for a, b in zip(ts, ts[1:])),
            "equal_timestamp_pairs": sum(1 for a, b in zip(ts, ts[1:]) if a == b),
            "within_requested_interval": all(lo <= t <= hi for t in ts),
            "distinct_exchange_codes": len(codes),
            "exchange_codes": sorted(codes),
            "invalid_exchange_codes": bad_codes,
            "tapes": sorted(tapes),
            "invalid_tapes": bad_tapes,
            "with_condition_codes": conds,
            "iex_only": codes == {"V"},
        }
    return out


def summarize(pages, state):
    return {"requests": len(pages), "state": state, "categories": [rec["category"] for rec, _ in pages],
            "bytes_total": sum(rec["bytes"] for rec, _ in pages),
            "elapsed_s_total": round(sum(rec["elapsed_s"] for rec, _ in pages), 3),
            "pages": [rec for rec, _ in pages]}


def verdicts(res):
    v = {}
    b, q = res["bars"], res["quotes"]
    v["ENTITLEMENT_BARS"] = "PASS" if (b["requests"] and b["state"] != "FAILED"
                                       and all(c == "OK" for c in b["categories"])) else "FAIL"
    if q.get("state") == "NOT_REQUESTED":
        for k in ("ENTITLEMENT_QUOTES", "FEED_IDENTITY_SIP", "QUOTES_COMPLETE_WITHIN_CAP"):
            v[k] = "NOT_RUN"
    else:
        v["ENTITLEMENT_QUOTES"] = "PASS" if q["state"] != "FAILED" and q["requests"] and \
            all(c == "OK" for c in q["categories"]) else "FAIL"
        qs = res.get("quote_checks", {}).get("symbols", {})
        v["FEED_IDENTITY_SIP"] = ("PASS" if q["state"] == "COMPLETE" and qs and all(
            s["count"] > 0 and not s["iex_only"] and s["distinct_exchange_codes"] >= 3 and s["invalid_exchange_codes"] == 0
            for s in qs.values()) else "FAIL")
        v["QUOTES_COMPLETE_WITHIN_CAP"] = "PASS" if q["state"] == "COMPLETE" else "FAIL"
    v["PAGINATION"] = ("PASS" if b["state"] == "COMPLETE" and b["requests"] >= 2 else
                       "PARTIAL" if b["state"] == "TRUNCATED_AT_CAP" and b["requests"] >= 2 else "FAIL")
    bs = res.get("bar_checks", {}).get("symbols", {})
    qs = res.get("quote_checks", {}).get("symbols", {})
    ok_b = bool(bs) and all(s["invalid_timestamps"] == 0 and s["monotonic"] and s["duplicates"] == 0 and s["minute_aligned"]
                            and s["within_requested_interval"] for s in bs.values())
    ok_q = q.get("state") == "NOT_REQUESTED" or (bool(qs) and all(
        s["invalid_timestamps"] == 0 and s["nondecreasing"] and s["within_requested_interval"] for s in qs.values()))
    v["TIMESTAMP_INTEGRITY"] = "PASS" if (b["state"] == "COMPLETE" and ok_b and ok_q) else "FAIL"
    v["COVERAGE_BARS"] = "PASS" if (b["state"] == "COMPLETE" and bs and
                                    all(s["regular_minute_starts"] >= MIN_COVERAGE and s["invalid_timestamps"] == 0
                                        for s in bs.values())) else "FAIL"
    return v


def run_probe(creds, raw, get=http_get, sleep=time.sleep):
    res = {}
    bp, bstate = fetch_paged("bars", {"symbols": ",".join(SYMBOLS), "timeframe": BARS["timeframe"],
                                      "start": BARS["start"], "end": BARS["end"], "limit": BARS["limit"],
                                      "feed": FEED, "adjustment": "raw"}, BARS["max_pages"], creds, raw, get, sleep)
    res["bars"] = summarize(bp, bstate)
    if bstate != "FAILED":
        res["bar_checks"] = check_bars(bp)
    # Finding 2: stop on bars entitlement failure; no quote request is made.
    if bstate == "FAILED" or any(rec["category"] != "OK" for rec, _ in bp):
        res["quotes"] = {"requests": 0, "state": "NOT_REQUESTED", "categories": [], "bytes_total": 0,
                         "elapsed_s_total": 0.0, "pages": []}
    else:
        sleep(SLEEP_S)
        qp, qstate = fetch_paged("quotes", {"symbols": ",".join(SYMBOLS), "start": QUOTES["start"],
                                            "end": QUOTES["end"], "limit": QUOTES["limit"], "feed": FEED},
                                 QUOTES["max_pages"], creds, raw, get, sleep)
        res["quotes"] = summarize(qp, qstate)
        if qstate != "FAILED":
            res["quote_checks"] = check_quotes(qp)
            if qstate == "COMPLETE":
                n = sum(s["count"] for s in res["quote_checks"]["symbols"].values())
                res["burden_estimate"] = {"quote_bytes_per_minute_both_symbols": res["quotes"]["bytes_total"],
                                          "quotes_per_minute_both_symbols": n,
                                          "naive_quote_bytes_per_390min_session": res["quotes"]["bytes_total"] * 390,
                                          "naive_requests_per_session_at_limit": -(-n * 390 // QUOTES["limit"]),
                                          "note": "midday minute only; open/close minutes are busier"}
    res["verdicts"] = verdicts(res)
    return res


def main(argv):
    if len(argv) != 2:
        print("usage: probe.py <new_output_dir>")
        return 2
    out = argv[1]
    try:
        if os.path.exists(out):
            raise Refused("output directory already exists (single use)")
        creds = _env_creds()
        raw = os.path.join(out, "raw")
        os.makedirs(raw)
    except Refused as e:
        print("REFUSED:", e)
        return 2
    head = {"version": VERSION, "feed_requested": FEED, "symbols": list(SYMBOLS), "session_date": SESSION_DATE,
            "bars_request": {k: BARS[k] for k in ("timeframe", "start", "end", "limit", "max_pages")},
            "quotes_request": dict(QUOTES), "regular_session_half_open": [REG_START, REG_END],
            "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "python": "%d.%d.%d" % sys.version_info[:3]}
    try:
        res = run_probe(creds, raw)
    except Refused as e:
        print("ABORTED:", e)
        return 3
    finally:
        creds = None
    head.update(res)
    with open(os.path.join(out, "SANITIZED_SUMMARY.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(head, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(head["verdicts"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
