"""Sentinel Crypto Radar v0.1: read-only cross-sectional scanner (offline fixtures in Strike I-1).

Analytic layer, NOT the execution path: metrics use binary floats, deterministic for identical inputs. Nothing
here proposes or authorises an order. The universe is discovered from the supplied asset metadata (the venue's
asset listing when live access is separately authorised); no asset list is hard-coded.

Inputs (per snapshot): assets (Alpaca /v2/assets?asset_class=crypto shape), completed 1-minute bars per symbol
[(t_ns, o, h, l, c, v)], latest quotes per symbol {bid, ask, bid_size, ask_size, t_ns}, now_ns.
A valid result may be NO_OPPORTUNITY.
"""
import math, statistics

RADAR_VERSION = "radar-0.1"
NS = 1_000_000_000
TAKER_BPS = 25.0                 # tier-1 taker [OBS, Alpaca docs]; per side
LIMITS = {"min_bars": 255, "max_quote_age_s": 15, "max_bar_age_s": 150, "max_spread_bps": 50.0,
          "min_top_liquidity_usd": 2000.0, "max_cost_burden": 1.0, "min_coverage": 0.5}   # burden = round-trip cost / 30-min realised vol [PROP]
WEIGHTS = {"rs_universe": 1.0, "momentum": 1.0, "acceleration": 0.5, "log_relvol": 0.5, "cost_burden": -1.0}


def discover_universe(assets):
    """Eligible = crypto, active, tradable, USD-quoted spot pair. Returns (eligible_symbols, exclusions)."""
    elig, excl = [], {}
    for a in assets:
        s = a.get("symbol", "")
        why = [w for w, bad in (("not crypto", a.get("class") != "crypto"), ("not active", a.get("status") != "active"),
                                ("not tradable", not a.get("tradable")), ("not USD-quoted", not s.endswith("/USD")))
               if bad]
        (excl.__setitem__(s, why) if why else elig.append(s))
    return sorted(elig), excl


# batched_requests() retired in Strike I-3: it ignored the acquisition interval. Use acquisition.plan().


def _ret(c, k):
    return c[-1] / c[-1 - k] - 1.0


def _sma(x, n):
    return sum(x[-n:]) / n


def _agg5(bars):
    """1-minute -> 5-minute closes on the 5-minute grid (completed buckets only)."""
    closes, bucket = [], None
    for t, o, h, l, c, v in bars:
        b = t // (300 * NS)
        if bucket is not None and b != bucket:
            closes.append(last)
        bucket, last = b, c
    return closes      # the final (possibly incomplete) bucket is excluded


def clean_observations(bars, quote, cutoff_ns):
    """I1-G08: the scanner enforces the information cutoff itself. A 1-minute bar is admissible only if COMPLETED by
    the cutoff (t + 60 s <= cutoff); a quote only if t <= cutoff. Later observations are REJECTED (counted), never used.
    Invalid observations (non-finite or non-positive prices, h < max(o,c), l > min(o,c), negative volume, duplicate or
    unordered timestamps) make the symbol's data INVALID. Returns (bars, quote, rejected_future, invalid_reason)."""
    kept, future = [], 0
    for b in bars:
        if b[0] + 60 * NS > cutoff_ns:
            future += 1; continue
        kept.append(b)
    for i, (t, o, h, l, c, v) in enumerate(kept):
        vals = (o, h, l, c, v)
        if any(not isinstance(x, (int, float)) or math.isnan(x) or math.isinf(x) for x in vals):
            return kept, None, future, "invalid observation: non-finite value"
        if min(o, h, l, c) <= 0 or v < 0:
            return kept, None, future, "invalid observation: non-positive price or negative volume"
        if h < max(o, c) or l > min(o, c):
            return kept, None, future, "invalid observation: high/low inconsistent with open/close"
        if i and t <= kept[i - 1][0]:
            return kept, None, future, "invalid observation: duplicate or unordered timestamp"
    q = quote if (quote is not None and quote.get("t_ns", cutoff_ns + 1) <= cutoff_ns) else None
    if quote is not None and q is None:
        future += 1
    return kept, q, future, None


def _vol_concentration(lr, bars):
    """I8-G03, DESCRIPTIVE ONLY (no score, weight, gate or threshold reads it): how much of the realised-volatility
    variance comes from single one-minute returns in the trailing window, with the bar that carries the largest."""
    mu = statistics.fmean(lr)
    d2 = [(x - mu) ** 2 for x in lr]
    tot = sum(d2)
    if tot <= 0:
        return None
    order = sorted(range(len(d2)), key=lambda j: -d2[j])
    j = order[0]
    b = bars[len(bars) - len(lr) + j]                       # the bar whose close ends return j
    return {"status": "DESCRIPTIVE - NO AUTHORITY", "window_returns": len(lr),
            "max_single_share": round(d2[j] / tot, 4), "top3_share": round(sum(d2[k] for k in order[:3]) / tot, 4),
            "max_return": round(lr[j], 6), "max_return_bar_t_ns": str(b[0]), "max_return_bar_volume": b[5]}


def metrics(bars, quote, now_ns):
    """Per-symbol metrics on CLEAN observations, or (None, reason)."""
    if len(bars) < LIMITS["min_bars"]:
        return None, "incomplete: fewer than %d one-minute bars" % LIMITS["min_bars"]
    ts = [b[0] for b in bars[-LIMITS["min_bars"]:]]
    if any(ts[i + 1] - ts[i] != 60 * NS for i in range(len(ts) - 1)):
        return None, "incomplete: gap in one-minute grid"
    bars = bars[-LIMITS["min_bars"]:]
    if now_ns - (ts[-1] + 60 * NS) > LIMITS["max_bar_age_s"] * NS:
        return None, "stale bars"
    if quote is None or now_ns - quote["t_ns"] > LIMITS["max_quote_age_s"] * NS:
        return None, "stale or missing quote"
    if not (0 < quote["bid"] < quote["ask"]):
        return None, "invalid quote"
    c = [b[4] for b in bars]; v = [b[5] for b in bars]; h = [b[2] for b in bars]
    lr = [math.log(c[i] / c[i - 1]) for i in range(len(c) - 60, len(c))]
    sd1 = statistics.pstdev(lr)
    if sd1 == 0:
        return None, "zero realised volatility (cost burden undefined)"
    rv15_bps = sd1 * math.sqrt(15) * 1e4
    rv30_bps = sd1 * math.sqrt(30) * 1e4
    mid = (quote["bid"] + quote["ask"]) / 2
    spread_bps = (quote["ask"] - quote["bid"]) / mid * 1e4
    cost_bps = spread_bps + 2 * TAKER_BPS
    vol15 = sum(v[-15:]); prev = [sum(v[-15 * (k + 1):-15 * k]) for k in (1, 2, 3)]
    c5 = _agg5(bars)
    m = {"r1": _ret(c, 1), "r5": _ret(c, 5), "r15": _ret(c, 15),
         "acceleration": _ret(c, 5) - (c[-6] / c[-11] - 1.0),
         "relvol": vol15 / (sum(prev) / 3) if sum(prev) > 0 else float("nan"),
         "rv15_bps": rv15_bps, "rv30_bps": rv30_bps, "spread_bps": spread_bps, "cost_bps_roundtrip": cost_bps,
         "cost_burden": cost_bps / rv30_bps,
         "top_liquidity_usd": min(quote["bid"] * quote["bid_size"], quote["ask"] * quote["ask_size"]),
         "quote_age_s": (now_ns - quote["t_ns"]) / NS, "bar_age_s": (now_ns - ts[-1] - 60 * NS) / NS,
         "close": c[-1], "prior60_high": max(h[-61:-1]), "last_bar_t_ns": str(ts[-1]),
         "vol_concentration": _vol_concentration(lr, bars)}
    if len(c5) >= 51:
        s20, s50 = _sma(c5, 20), _sma(c5, 50)
        s20p, s50p = sum(c5[-21:-1]) / 20, sum(c5[-51:-1]) / 50
        m.update(sma20_5m=s20, sma50_5m=s50, sma_cross_up=(s20p <= s50p and s20 > s50))
    else:
        m.update(sma20_5m=None, sma50_5m=None, sma_cross_up=False)
    return m, None


def setups(m, is_btc):
    out = []
    if m["r15"] > 0 and m["r5"] > 0 and m["acceleration"] > 0 and (is_btc or m["rs_btc"] > 0): out.append("MOMENTUM")
    if m["close"] > m["prior60_high"] and m["relvol"] > 1.5: out.append("BREAKOUT")
    if m["sma20_5m"] and m["sma20_5m"] > m["sma50_5m"] and m["r15"] < 0 and m["close"] > m["sma50_5m"]: out.append("PULLBACK")
    if m["sma_cross_up"]: out.append("SMA20_50_CROSS_UP")       # conventional baseline, not the sole trigger
    return out


def _z(vals):
    mu = statistics.fmean(vals); sd = statistics.pstdev(vals)
    return [0.0 if sd == 0 else (x - mu) / sd for x in vals]


def _r(m):
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in m.items()}


def scan(assets, bars_by_symbol, quotes, now_ns, shortlist=5, info_cutoff_ns=None):
    """Returns the COMPLETE population (I1-G10): every listed asset with a status
    INELIGIBLE | NO_VALID_DATA | EXCLUDED | RANKED, its reasons and any computed metrics. `shortlist` is display only.
    result: OPPORTUNITIES | NO_QUALIFYING_OPPORTUNITY (coverage adequate, nothing qualifies) |
            INSUFFICIENT_COVERAGE (BTC reference missing, or valid coverage below LIMITS['min_coverage'])."""
    cutoff = now_ns if info_cutoff_ns is None else info_cutoff_ns
    if cutoff > now_ns:
        raise ValueError("information cutoff cannot be after the observation time")
    elig, inelig = discover_universe(assets)
    pop = {s: {"symbol": s, "status": "INELIGIBLE", "reasons": w} for s, w in inelig.items()}
    ok, rejected_total = {}, 0
    for s in elig:
        bars, q, fut, bad = clean_observations(bars_by_symbol.get(s, []), quotes.get(s), cutoff)
        rejected_total += fut
        entry = {"symbol": s, "rejected_future_observations": fut}
        if bad:
            pop[s] = dict(entry, status="NO_VALID_DATA", reasons=[bad]); continue
        m, why = metrics(bars, q, cutoff)
        if why:
            pop[s] = dict(entry, status="NO_VALID_DATA", reasons=[why]); continue
        ok[s] = m; pop[s] = dict(entry, status="VALID")
    coverage = len(ok) / len(elig) if elig else 0.0
    base = {"version": RADAR_VERSION, "now_ns": str(now_ns), "information_cutoff_ns": str(cutoff), "universe": elig,
            "coverage": {"eligible": len(elig), "valid": len(ok), "fraction": round(coverage, 4),
                         "rejected_future_observations": rejected_total, "min_coverage": LIMITS["min_coverage"]},
            "weights": WEIGHTS, "limits": LIMITS, "note": "ranking is descriptive and exploratory; no profitability is asserted"}
    if "BTC/USD" not in ok or coverage < LIMITS["min_coverage"]:
        why = "BTC/USD reference unavailable" if "BTC/USD" not in ok else "valid coverage below minimum"
        for s, m in ok.items():
            pop[s].update(status="EXCLUDED", reasons=["scan not rankable: " + why], metrics=_r(m),
                          reference_close=m["close"])            # I7-G07: unrounded, never the display value
        return dict(base, result="INSUFFICIENT_COVERAGE", reason=why, shortlist=[], ranked=[],
                    population=[pop[k] for k in sorted(pop)])
    btc15 = ok["BTC/USD"]["r15"]; med15 = statistics.median(m["r15"] for m in ok.values())
    for s, m in ok.items():
        m["rs_btc"] = m["r15"] - btc15; m["rs_universe"] = m["r15"] - med15
        m["log_relvol"] = math.log(m["relvol"]) if m["relvol"] > 0 else 0.0
        m["momentum"] = m["r5"]
    syms = sorted(ok)
    z = {k: dict(zip(syms, _z([ok[s][k] for s in syms]))) for k in WEIGHTS}
    ranked = []
    for s in syms:
        m = ok[s]; hard = []
        if m["spread_bps"] > LIMITS["max_spread_bps"]: hard.append("spread above %g bps" % LIMITS["max_spread_bps"])
        if m["top_liquidity_usd"] < LIMITS["min_top_liquidity_usd"]: hard.append("top-of-book liquidity below $%g" % LIMITS["min_top_liquidity_usd"])
        if m["cost_burden"] > LIMITS["max_cost_burden"]: hard.append("cost burden %.2f above %.2f" % (m["cost_burden"], LIMITS["max_cost_burden"]))
        st = setups(m, s == "BTC/USD")
        if not st: hard.append("no setup")
        comps = {k: round(WEIGHTS[k] * z[k][s], 4) for k in WEIGHTS}
        rec = {"symbol": s, "score": round(sum(comps.values()), 4), "components": comps, "setups": st, "metrics": _r(m),
               "reference_close": m["close"]}                    # I7-G07: unrounded computational close
        if hard:
            pop[s].update(status="EXCLUDED", reasons=hard, **{k: rec[k] for k in ("score", "components", "setups", "metrics",
                                                                                 "reference_close")})
        else:
            ranked.append(rec)
    ranked.sort(key=lambda r: (-r["score"], r["symbol"]))
    for i, r in enumerate(ranked, 1):
        pop[r["symbol"]].update(status="RANKED", rank=i, reasons=[], **{k: r[k] for k in ("score", "components", "setups", "metrics",
                                                                                         "reference_close")})
    return dict(base, result="OPPORTUNITIES" if ranked else "NO_QUALIFYING_OPPORTUNITY",
                ranked=ranked, shortlist=ranked[:shortlist], population=[pop[k] for k in sorted(pop)])
