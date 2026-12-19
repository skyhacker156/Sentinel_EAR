"""MARKET-014-A founder-local SIP feasibility probe (read-only).

Fixed, predetermined requests against Alpaca's historical market data API
(data.alpaca.markets, GET only). Verifies entitlement, feed identity,
pagination, timestamp integrity, coverage and request/storage burden.

It never computes or prints prices, spreads or returns. Raw pages are kept
locally under <out>/raw/ and must never be committed. Credentials come only
from the environment variables APCA_API_KEY_ID / APCA_API_SECRET_KEY and are
never printed, logged or written.

Exit codes: 0 = probe completed (see verdicts), 2 = refused before any request,
3 = aborted during probing.
"""
import datetime as dt
import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "MARKET-014-A probe v1"
HOST = "data.alpaca.markets"
BASE = "https://" + HOST + "/v2/stocks"
FEED = "sip"  # fixed; no IEX fallback exists in this script
SYMBOLS = ("SPY", "QQQ")
SESSION_DATE = "2026-12-15"  # Tuesday, regular session, EST (UTC-5)
BARS = {"timeframe": "1Min", "start": "2026-12-15T14:30:00Z", "end": "2026-12-15T21:00:00Z",
        "limit": 500, "max_pages": 4}           # limit 500 forces pagination (~780 bars)
QUOTES = {"start": "2026-12-15T17:00:00Z", "end": "2026-12-15T17:01:00Z",
          "limit": 10000, "max_pages": 40}       # one midday minute, both symbols
SLEEP_S = 0.4                                    # well under the 200 req/min Basic limit
TIMEOUT_S = 60
ALLOWED_PARAMS = {"symbols", "timeframe", "start", "end", "limit", "feed", "page_token", "adjustment", "sort"}


class Refused(Exception):
    pass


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
    url = BASE + "/" + kind + "?" + urllib.parse.urlencode(params)
    if urllib.parse.urlsplit(url).hostname != HOST:
        raise Refused("host check failed")
    return url


def http_get(url, creds):
    """Return (status, body_bytes, selected_headers, elapsed_s). GET only."""
    req = urllib.request.Request(url, method="GET", headers={
        "APCA-API-KEY-ID": creds[0], "APCA-API-SECRET-KEY": creds[1], "Accept": "application/json"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
            body, status, hdrs = r.read(), r.status, r.headers
    except urllib.error.HTTPError as e:
        body, status, hdrs = e.read(), e.code, e.headers
    except Exception as e:  # network failure: report type only
        return None, b"", {"error_type": type(e).__name__}, time.monotonic() - t0
    keep = {k: hdrs.get(k) for k in ("Content-Type", "X-RateLimit-Limit", "X-RateLimit-Remaining") if hdrs.get(k)}
    return status, body, keep, time.monotonic() - t0


def parse_ts(s):
    # RFC-3339 with up to nanoseconds; return integer nanoseconds since epoch
    if not s.endswith("Z"):
        raise ValueError("non-UTC timestamp")
    main, _, frac = s[:-1].partition(".")
    base = dt.datetime.strptime(main, "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc)
    frac = (frac + "000000000")[:9] if frac else "0"
    return int(base.timestamp()) * 10**9 + int(frac)


def fetch_paged(kind, params, max_pages, creds, raw_dir, get=http_get, sleep=time.sleep):
    pages, token = [], None
    for i in range(max_pages):
        p = dict(params)
        if token:
            p["page_token"] = token
        status, body, hdrs, el = get(build_url(kind, p), creds)
        rec = {"page": i + 1, "status": status, "bytes": len(body), "elapsed_s": round(el, 3), "headers": hdrs,
               "sha256": hashlib.sha256(body).hexdigest()}
        if raw_dir:
            with open(os.path.join(raw_dir, "%s_p%03d.json" % (kind, i + 1)), "wb") as f:
                f.write(body)
        doc = None
        if status == 200:
            try:
                doc = json.loads(body)
            except ValueError:
                rec["parse_error"] = True
        else:
            try:
                msg = json.loads(body).get("message", "")
            except Exception:
                msg = ""
            rec["message"] = str(msg)[:200]
        pages.append((rec, doc))
        token = doc.get("next_page_token") if isinstance(doc, dict) else None
        if not token:
            break
        sleep(SLEEP_S)
    truncated = bool(token)
    return pages, truncated


def check_bars(pages):
    out = {"symbols": {}}
    for sym in SYMBOLS:
        ts = []
        fields = set()
        for rec, doc in pages:
            if isinstance(doc, dict):
                for b in (doc.get("bars") or {}).get(sym, []) or []:
                    ts.append(parse_ts(b["t"]))
                    fields |= set(b)
        lo, hi = parse_ts(BARS["start"]), parse_ts(BARS["end"])
        out["symbols"][sym] = {
            "count": len(ts),
            "expected_regular_minutes": 390,
            "monotonic": all(a < b for a, b in zip(ts, ts[1:])),
            "duplicates": len(ts) - len(set(ts)),
            "minute_aligned": all(t % (60 * 10**9) == 0 for t in ts),
            "within_interval": all(lo <= t <= hi for t in ts),
            "fields": sorted(fields),
        }
    return out


def check_quotes(pages):
    out = {"symbols": {}}
    for sym in SYMBOLS:
        ts, ax, bx, tape, conds = [], set(), set(), set(), 0
        for rec, doc in pages:
            if isinstance(doc, dict):
                for q in (doc.get("quotes") or {}).get(sym, []) or []:
                    ts.append(parse_ts(q["t"]))
                    ax.add(q.get("ax")); bx.add(q.get("bx")); tape.add(q.get("z"))
                    conds += 1 if q.get("c") else 0
        lo, hi = parse_ts(QUOTES["start"]), parse_ts(QUOTES["end"])
        codes = (ax | bx) - {None, ""}
        out["symbols"][sym] = {
            "count": len(ts),
            "nondecreasing": all(a <= b for a, b in zip(ts, ts[1:])),
            "equal_timestamp_pairs": sum(1 for a, b in zip(ts, ts[1:]) if a == b),
            "within_interval": all(lo <= t <= hi for t in ts),
            "distinct_exchange_codes": len(codes),
            "exchange_codes": sorted(codes),
            "tapes": sorted(t for t in tape if t),
            "with_condition_codes": conds,
            "iex_only": codes == {"V"},
        }
    return out


def summarize(kind, pages, truncated):
    st = [rec["status"] for rec, _ in pages]
    return {"requests": len(pages), "statuses": st, "truncated_at_page_cap": truncated,
            "bytes_total": sum(rec["bytes"] for rec, _ in pages),
            "elapsed_s_total": round(sum(rec["elapsed_s"] for rec, _ in pages), 3),
            "pages": [rec for rec, _ in pages]}


def verdicts(res):
    v = {}
    b, q = res["bars"], res["quotes"]
    v["ENTITLEMENT_BARS"] = "PASS" if b["requests"] and all(s == 200 for s in b["statuses"]) else "FAIL"
    v["ENTITLEMENT_QUOTES"] = "PASS" if q["requests"] and all(s == 200 for s in q["statuses"]) else "FAIL"
    qs = res.get("quote_checks", {}).get("symbols", {})
    v["FEED_IDENTITY_SIP"] = ("PASS" if qs and all(s["count"] > 0 and not s["iex_only"] and s["distinct_exchange_codes"] >= 3
                                                   for s in qs.values()) else "FAIL")
    v["PAGINATION"] = ("PASS" if b["requests"] >= 2 and not b["truncated_at_page_cap"] else
                       "PARTIAL" if b["requests"] >= 2 else "FAIL")
    bs = res.get("bar_checks", {}).get("symbols", {})
    ok_ts = bs and qs and all(s["monotonic"] and s["duplicates"] == 0 and s["minute_aligned"] and s["within_interval"] for s in bs.values()) \
        and all(s["nondecreasing"] and s["within_interval"] for s in qs.values())
    v["TIMESTAMP_INTEGRITY"] = "PASS" if ok_ts else "FAIL"
    v["COVERAGE_BARS"] = "PASS" if bs and all(s["count"] >= 380 for s in bs.values()) else "FAIL"
    v["QUOTES_COMPLETE_WITHIN_CAP"] = "PASS" if q["requests"] and not q["truncated_at_page_cap"] else "FAIL"
    return v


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
    res = {"version": VERSION, "feed_requested": FEED, "symbols": list(SYMBOLS), "session_date": SESSION_DATE,
           "bars_request": {k: BARS[k] for k in ("timeframe", "start", "end", "limit", "max_pages")},
           "quotes_request": dict(QUOTES), "run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "python": sys.version.split()[0]}
    try:
        bp, btr = fetch_paged("bars", {"symbols": ",".join(SYMBOLS), "timeframe": BARS["timeframe"],
                                       "start": BARS["start"], "end": BARS["end"], "limit": BARS["limit"],
                                       "feed": FEED, "adjustment": "raw"}, BARS["max_pages"], creds, raw)
        time.sleep(SLEEP_S)
        qp, qtr = fetch_paged("quotes", {"symbols": ",".join(SYMBOLS), "start": QUOTES["start"], "end": QUOTES["end"],
                                         "limit": QUOTES["limit"], "feed": FEED}, QUOTES["max_pages"], creds, raw)
    except Refused as e:
        print("ABORTED:", e)
        return 3
    finally:
        creds = None
    res["bars"] = summarize("bars", bp, btr)
    res["quotes"] = summarize("quotes", qp, qtr)
    if all(r["status"] == 200 for r, _ in bp):
        res["bar_checks"] = check_bars(bp)
    if all(r["status"] == 200 for r, _ in qp):
        res["quote_checks"] = check_quotes(qp)
        n = sum(s["count"] for s in res["quote_checks"]["symbols"].values())
        res["burden_estimate"] = {"quote_bytes_per_minute_both_symbols": res["quotes"]["bytes_total"],
                                  "quotes_per_minute_both_symbols": n,
                                  "naive_quote_bytes_per_390min_session": res["quotes"]["bytes_total"] * 390,
                                  "naive_requests_per_session_at_limit": -(-n * 390 // QUOTES["limit"]),
                                  "note": "midday minute only; open/close minutes are busier"}
    res["verdicts"] = verdicts(res)
    with open(os.path.join(out, "SANITIZED_SUMMARY.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(res["verdicts"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
