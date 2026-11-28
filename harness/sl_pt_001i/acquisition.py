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

from sl_pt_001.exact import parse_rfc3339_ns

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


def bars_from_alpaca(page):
    """Alpaca v1beta3 bars page -> {"bars": {sym: [dict(t_ns, o, h, l, c, v)]}, "next_page_token": ..., "invalid": [...]}.
    The token key is passed through ONLY if present (absence is not completion). Unparseable bars are recorded."""
    out, invalid = {}, []
    for sym, bars in (page.get("bars") or {}).items():
        for b in bars if isinstance(bars, list) else []:
            try:
                out.setdefault(sym, []).append({"t_ns": parse_rfc3339_ns(b["t"]), "o": float(b["o"]), "h": float(b["h"]),
                                                "l": float(b["l"]), "c": float(b["c"]), "v": float(b["v"])})
            except (KeyError, TypeError, ValueError) as e:
                invalid.append({"symbol": sym, "error": type(e).__name__})
    res = {"bars": out, "invalid": invalid}
    if isinstance(page, dict) and "next_page_token" in page:
        res["next_page_token"] = page["next_page_token"]
    return res


def fetch_paginated(fetch_page, url, max_pages=50):
    """fetch_page(url) -> {"bars": {sym: [bar...]}, "next_page_token": str|None}; bar = dict(t_ns, o, h, l, c, v).
    COMPLETE only when a page carries next_page_token == null explicitly. A page WITHOUT the key is
    INCOMPLETE_TOKEN_MISSING (Strike I-3); the page cap is INCOMPLETE_PAGE_CAP. Identical duplicates are dropped;
    duplicates with DIFFERENT values are CONFLICTS (first kept, both recorded) and invalidate that symbol."""
    out, seen, dup, pages, token, conflicts, invalid = {}, {}, 0, 0, None, [], []
    while True:
        page = fetch_page(url if token is None else f"{url}&page_token={urlq(token, safe='')}")
        pages += 1
        invalid += page.get("invalid", []) if isinstance(page, dict) else []
        for sym, bars in (page.get("bars") or {}).items() if isinstance(page, dict) else []:
            for b in bars:
                k = (sym, b["t_ns"])
                if k in seen:
                    if seen[k] != b:
                        conflicts.append({"symbol": sym, "t_ns": str(b["t_ns"])})
                    else:
                        dup += 1
                    continue
                seen[k] = b; out.setdefault(sym, []).append(b)
        if not isinstance(page, dict) or "next_page_token" not in page:
            status = "INCOMPLETE_TOKEN_MISSING"; break
        token = page["next_page_token"]
        if token is None:
            status = "COMPLETE"; break
        if pages >= max_pages:
            status = "INCOMPLETE_PAGE_CAP"; break
    for sym in out:
        out[sym].sort(key=lambda b: b["t_ns"])
    return {"bars": out, "pages": pages, "duplicates_dropped": dup, "conflicts": conflicts, "invalid": invalid,
            "pagination": status}


def _bar_valid(b):
    try:
        o, h, l, c, v = (float(b[k]) for k in ("o", "h", "l", "c", "v"))
    except (KeyError, TypeError, ValueError):
        return False
    vals = (o, h, l, c, v)
    return all(x == x and abs(x) != float("inf") for x in vals) and min(o, h, l, c) > 0 and v >= 0 \
        and h >= max(o, c) and l <= min(o, c)


def completeness(bars_by_symbol, symbols, start_ns, end_ns, step_ns=60 * NS, conflicts=()):
    """Per-symbol coverage. COMPLETE requires: every grid minute present, no off-grid/out-of-interval bar, no
    invalid values and no conflicting duplicate. Any off-grid, invalid or conflicting observation -> INVALID
    (never silently COMPLETE). Otherwise PARTIAL (gaps) or EMPTY."""
    expected = (end_ns - start_ns) // step_ns
    conf = {}
    for c in conflicts:
        conf[c["symbol"]] = conf.get(c["symbol"], 0) + 1
    rep = {}
    for s in symbols:
        bars = bars_by_symbol.get(s, [])
        ts = [b["t_ns"] for b in bars]
        inside = sorted(t for t in ts if start_ns <= t < end_ns and (t - start_ns) % step_ns == 0)
        uniq = sorted(set(inside))
        missing = sorted(set(range(start_ns, end_ns, step_ns)) - set(uniq))
        off = len(ts) - len(inside)
        bad = sum(1 for b in bars if not _bar_valid(b))
        status = ("INVALID" if (off or bad or conf.get(s)) else
                  "EMPTY" if not uniq else ("COMPLETE" if not missing else "PARTIAL"))
        rep[s] = {"expected": expected, "received": len(uniq), "missing": len(missing),
                  "first_gaps": [str(m) for m in missing[:5]], "duplicates": len(inside) - len(uniq),
                  "out_of_interval_or_off_grid": off, "invalid_values": bad, "conflicting_duplicates": conf.get(s, 0),
                  "status": status}
    return rep
