"""Radar data-adapter design, executable offline (I1-G11). No network here: `fetch_page` is injected.

- Explicit acquisition intervals: [start, end) in UTC, 1-minute bars, batched multi-symbol requests (no per-symbol
  polling). Request paths follow Alpaca v1beta3 crypto data (bars, latest quotes); exact limits are UNVERIFIED.
- Pagination: follow next_page_token until JSON null, merging bars per symbol across pages; a page cap marks the
  acquisition INCOMPLETE instead of silently truncating. Duplicate bars across pages are counted, first kept.
- Per-symbol completeness: expected vs received bars on the grid, missing count, first gaps, duplicates and
  out-of-interval bars. Crypto venues may omit bars for minutes with no trades [UNV for Alpaca], so PARTIAL is a
  coverage fact to record, not something to fill in. Nothing is forward-filled.
"""
from urllib.parse import quote as urlq

NS = 1_000_000_000
BASE = "https://data.alpaca.markets/v1beta3/crypto/us"


def iso(ns):
    import datetime as dt
    return dt.datetime.fromtimestamp(ns // NS, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def plan(symbols, start_ns, end_ns, batch=100, timeframe="1Min", limit=10000):
    if end_ns <= start_ns:
        raise ValueError("empty acquisition interval")
    reqs = []
    for i in range(0, len(symbols), batch):
        chunk = symbols[i:i + batch]
        sy = ",".join(urlq(s, safe="") for s in chunk)
        reqs.append({"kind": "bars", "symbols": chunk, "start_ns": start_ns, "end_ns": end_ns,
                     "url": f"{BASE}/bars?symbols={sy}&timeframe={timeframe}&start={iso(start_ns)}&end={iso(end_ns)}&limit={limit}"})
        reqs.append({"kind": "quotes", "symbols": chunk, "url": f"{BASE}/latest/quotes?symbols={sy}"})
    return reqs


def fetch_paginated(fetch_page, url, max_pages=50):
    """fetch_page(url) -> {"bars": {sym: [bar...]}, "next_page_token": str|None}; bar = dict(t_ns, o, h, l, c, v)."""
    out, seen, dup, pages, token = {}, set(), 0, 0, None
    while True:
        page = fetch_page(url if token is None else f"{url}&page_token={urlq(token, safe='')}")
        pages += 1
        for sym, bars in page.get("bars", {}).items():
            for b in bars:
                k = (sym, b["t_ns"])
                if k in seen:
                    dup += 1; continue
                seen.add(k); out.setdefault(sym, []).append(b)
        token = page.get("next_page_token")
        if token is None:
            status = "COMPLETE"; break
        if pages >= max_pages:
            status = "INCOMPLETE_PAGE_CAP"; break
    for sym in out:
        out[sym].sort(key=lambda b: b["t_ns"])
    return {"bars": out, "pages": pages, "duplicates_dropped": dup, "pagination": status}


def completeness(bars_by_symbol, symbols, start_ns, end_ns, step_ns=60 * NS):
    expected = (end_ns - start_ns) // step_ns
    rep = {}
    for s in symbols:
        ts = [b["t_ns"] for b in bars_by_symbol.get(s, [])]
        inside = sorted(t for t in ts if start_ns <= t < end_ns and (t - start_ns) % step_ns == 0)
        uniq = sorted(set(inside))
        grid = set(range(start_ns, end_ns, step_ns))
        missing = sorted(grid - set(uniq))
        rep[s] = {"expected": expected, "received": len(uniq), "missing": len(missing),
                  "first_gaps": [str(m) for m in missing[:5]], "duplicates": len(inside) - len(uniq),
                  "out_of_interval_or_off_grid": len(ts) - len(inside),
                  "status": "EMPTY" if not uniq else ("COMPLETE" if not missing else "PARTIAL")}
    return rep
