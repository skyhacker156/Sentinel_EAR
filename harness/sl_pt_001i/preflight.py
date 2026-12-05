"""Strike I-3 Front A: read-only paper pre-flight and read-only full-universe scan. GET ONLY.

    python -B -m sl_pt_001i.preflight check --offline-fixture FIXTURE.json --out DIR
    python -B -m sl_pt_001i.preflight check --live-read-only --out DIR          (only after Founder authorization)
    python -B -m sl_pt_001i.preflight scan  --live-read-only --out DIR          (only after SEPARATE authorization)

This module imports no order-capable client: it uses transport.ReadOnlyTransport, whose only method is GET
(AST-tested). Keys are read from APCA_API_KEY_ID / APCA_API_SECRET_KEY, sent only to paper-api.alpaca.markets, and
never printed or written. Artifacts go to a new timestamped folder that must be OUTSIDE the repository; account
identifiers are never recorded, not even hashed (EAR-0020), nor is the hash of the account response body (EAR-0021). Nothing here creates, changes or cancels an order; nothing adopts a policy: the frozen
policy is reported as PROPOSED for Founder adoption.
"""
import argparse, datetime as dt, hashlib, json, os, secrets, sys, time
from fractions import Fraction
from urllib.parse import quote as urlq

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001.exact import parse_rfc3339_ns

from .transport import ReadOnlyTransport, fixture_factory, DATA_HOST, PoliteTransport
from .broker import PAPER_HOST, btc_position
from .lifecycle import (CONSERVATIVE_PROFILE, PROPOSAL_BID_HEADROOM_BPS, Quote, first_contact_quantity, freeze_policy_from_account,
                        identity_failures, marketable_limit, reservation_for, smallest_exitable_q, NS, S)
from . import acquisition as AQ
from . import radar as RD
from .opportunity import population_record, observe_outcomes, ReplayFeed
from .longitudinal import longitudinal_record, conventional_assessment, information_package, comparison_outcomes

PAPER = "https://" + PAPER_HOST
DATA = "https://" + DATA_HOST + "/v1beta3/crypto/us"
ENV_KEY, ENV_SECRET = "APCA_API_KEY_ID", "APCA_API_SECRET_KEY"
REPO_ROOT = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
VERSION = "sl_pt_001i-preflight-1"
from .opportunity import HORIZONS_MIN as HORIZONS


def _h(x):
    return hashlib.sha256(str(x).encode()).hexdigest()[:16]


def _dec(x):
    try:
        v = Fraction(str(x))
        return v
    except (ValueError, ZeroDivisionError, TypeError):
        return None


# ------------------------------------------------------------------ validators
def validate_account(b):
    f = []
    if not isinstance(b, dict):
        return {}, ["account body not an object"]
    for k, want in (("status", "ACTIVE"), ("crypto_status", "ACTIVE"), ("currency", "USD")):
        if b.get(k) != want:
            f.append(f"account {k} is {b.get(k)!r}, expected {want!r}")
    for k in ("trading_blocked", "account_blocked"):
        if b.get(k) is not False:
            f.append(f"account {k} is {b.get(k)!r}, expected false")
    cash, eq = _dec(b.get("cash")), _dec(b.get("equity"))
    if cash is None or eq is None:
        f.append("account cash/equity not parseable decimals")
    elif eq <= 0:
        f.append("account equity not positive")
    keep = ("status", "crypto_status", "currency", "cash", "equity", "buying_power", "non_marginable_buying_power",
            "multiplier", "trading_blocked", "account_blocked", "transfers_blocked", "shorting_enabled",
            "pattern_day_trader", "crypto_tier")
    summary = {k: b.get(k) for k in keep if k in b}
    # EAR-0020: the account id and account number are never recorded, not even hashed
    return summary, f


def validate_asset(b):
    f = []
    if not isinstance(b, dict):
        return {}, ["asset body not an object"]
    if b.get("symbol") != "BTC/USD": f.append(f"asset symbol {b.get('symbol')!r}")
    if b.get("class") != "crypto": f.append(f"asset class {b.get('class')!r}")
    if b.get("status") != "active": f.append(f"asset status {b.get('status')!r}")
    if b.get("tradable") is not True: f.append("asset not tradable")
    for k in ("min_order_size", "min_trade_increment", "price_increment"):
        v = _dec(b.get(k))
        if v is None or v <= 0:
            f.append(f"asset {k} missing or not a positive decimal: {b.get(k)!r}")
    return {k: b.get(k) for k in ("symbol", "class", "status", "tradable", "fractionable", "min_order_size",
                                  "min_trade_increment", "price_increment", "exchange")}, f


def _order_row(o):
    return {k: o.get(k) for k in ("client_order_id", "symbol", "side", "type", "time_in_force", "status", "qty",
                                  "filled_qty", "created_at")}


# ------------------------------------------------------------------ check
def run_check(t, now_ns, probe_coid=None, clock=None, attested=None, account_sink=None, minimum_profile=None,
              proposal_bid_headroom_bps=None):
    probe_coid = probe_coid or "SL1I-PREFLIGHT-" + secrets.token_hex(8)
    checks, data = [], {}

    def chk(name, ok, detail, required=True):
        checks.append({"check": name, "result": "PASS" if ok else ("FAIL" if required else "INFO"), "detail": detail,
                       "required": "yes" if required else "no"})

    r = t.get(PAPER + "/v2/account")
    if t.responses and t.responses[-1].get("url", "").endswith("/v2/account"):   # EAR-0021 (F05): the account body
        t.responses[-1]["sha256"] = "OMITTED (account body carries identifiers)"   # holds id and number; its hash
    acct, f = validate_account(r.body) if r.cls == "OK" else ({}, [f"response {r.cls}"])   # is not recorded either
    r_acct_body = r.body if r.cls == "OK" else None
    chk("account", r.cls == "OK" and not f, f or "ok"); data["account"] = acct
    if attested is not None:                                       # EAR-0024 (CX-02): compared in memory only
        idf = identity_failures(attested, r_acct_body)
        chk("operator account attestation matches the broker account", not idf, idf or "ok")
    if account_sink is not None and isinstance(r_acct_body, dict):   # EAR-0025: the raw id goes to the caller in
        account_sink.append(r_acct_body.get("id"))                   # memory only (for the private D11 receipt)
    chk("account multiplier 1 and shorting off", acct.get("multiplier") in ("1", 1) and acct.get("shorting_enabled") is False,
        {"multiplier": acct.get("multiplier"), "shorting_enabled": acct.get("shorting_enabled")})

    r = t.get(PAPER + "/v2/assets/" + urlq("BTC/USD", safe=""))
    asset, f = validate_asset(r.body) if r.cls == "OK" else ({}, [f"response {r.cls}"])
    chk("asset BTC/USD metadata", r.cls == "OK" and not f, f or "ok"); data["asset"] = asset

    r = t.get(PAPER + "/v2/positions")
    if r.cls == "OK" and isinstance(r.body, list):
        try:
            q, foreign = btc_position(r.body)
            chk("positions identity", True, {"btc_qty": S(q), "other_instruments": foreign})
            data["positions"] = {"btc_qty": S(q), "other_instruments": foreign}
        except (ValueError, KeyError) as e:
            chk("positions identity", False, str(e))
    else:
        chk("positions identity", False, f"response {r.cls}")

    r = t.get(PAPER + "/v2/orders?status=open&limit=500")
    ok = r.cls == "OK" and isinstance(r.body, list)
    chk("no open orders", ok and not r.body, f"response {r.cls}" if not ok else f"{len(r.body)} open")
    data["open_orders"] = [_order_row(o) for o in r.body] if ok else None

    r = t.get(PAPER + "/v2/orders?status=all&limit=500&direction=desc")
    ok = r.cls == "OK" and isinstance(r.body, list)
    chk("order history listing", ok, f"response {r.cls}" if not ok else
        {"rows": len(r.body), "truncated": "yes" if len(r.body) >= 500 else "no"})
    data["order_history_rows"] = len(r.body) if ok else None

    r = t.get(PAPER + "/v2/orders:by_client_order_id?client_order_id=" + urlq(probe_coid, safe=""))
    chk("never-used COID returns NOT_FOUND", r.cls == "NOT_FOUND",
        {"class": r.cls, "http": r.status, "message": (r.body or {}).get("message") if isinstance(r.body, dict) else None})
    data["probe_coid"] = probe_coid

    r = t.get(PAPER + "/v2/account/activities/FILL?page_size=100")
    ok = r.cls == "OK" and isinstance(r.body, list)
    chk("FILL activities readable", ok, f"response {r.cls}" if not ok else f"{len(r.body)} rows (page 1)")

    r = t.get(DATA + "/latest/quotes?symbols=" + urlq("BTC/USD", safe=""))
    qt = _quotes(r.body).get("BTC/USD") if r.cls == "OK" else None
    t_q = clock() if clock else now_ns                     # age measured when the quote ARRIVED (not at start)
    age = (t_q - qt["t_ns"]) / NS if qt else None
    chk("keyless BTC/USD latest quote", qt is not None and 0 < qt["bid"] < qt["ask"],
        {"class": r.cls, "bid": qt and qt["bid"], "ask": qt and qt["ask"], "age_s": age})
    chk("quote age <= 15 s", age is not None and -2 <= age <= RD.LIMITS["max_quote_age_s"], {"age_s": age})   # I9-G03: required

    end = now_ns // (60 * NS) * 60 * NS; start = end - 15 * 60 * NS
    bars, pag = _fetch_bars(t, ["BTC/USD"], start, end)
    comp = AQ.completeness(bars["bars"], ["BTC/USD"], start, end, conflicts=bars["conflicts"])["BTC/USD"]
    chk("keyless BTC/USD 1-min bars, pagination explicit", pag == "COMPLETE", {"pagination": pag, "coverage": comp})
    chk("BTC/USD 1-min bars complete and valid", comp["status"] == "COMPLETE",      # I8-G09: pagination alone is not
        {"status": comp["status"], "missing": comp["missing"], "invalid_values": comp["invalid_values"],   # bar evidence
         "out_of_interval_or_off_grid": comp["out_of_interval_or_off_grid"],
         "boundary_bars_set_aside": bars.get("boundary_set_aside")})

    proposed = None
    if acct and asset and not [c for c in checks if c["check"] in ("account", "asset BTC/USD metadata") and c["result"] != "PASS"]:
        pol = freeze_policy_from_account(acct["cash"], acct["equity"], asset, minimum_profile=minimum_profile,
                                         proposal_bid_headroom_bps=proposal_bid_headroom_bps)
        q = smallest_exitable_q(pol)
        L = Fraction(str(qt["ask"])) if qt else None
        if minimum_profile is not None and qt and 0 < qt["bid"] < qt["ask"]:
            quote = Quote(Fraction(str(qt["bid"])), L, qt["t_ns"])
            L = marketable_limit(quote, "BUY", pol.price_increment)
            try:
                q = first_contact_quantity(quote, L, pol)
            except ValueError:
                L = None
        R = reservation_for(q, L, pol) if L else None
        proposed = {"status": "PROPOSED - requires Founder adoption before any order", "digest": pol.digest(),
                    "fields": {k: (S(v) if isinstance(v, Fraction) else v) for k, v in pol.__dict__.items()},
                    "mode_a_q_btc": S(q), "mode_a_reservation_usd_at_ask": S(R) if R is not None else None}
        chk("Mode A size fits proposed R7/R8", R is not None and R <= pol.max_buy_reservation and q * L <= pol.max_btc_notional
            and (minimum_profile is None or (R <= Fraction(acct["cash"]) and Fraction(acct["equity"]) >= pol.equity_buy_gate)),
            {"reservation": S(R) if R is not None else None, "R7": S(pol.max_buy_reservation), "R8": S(pol.max_btc_notional)})
    # I8-G09: a PASS must not conceal missing execution-readiness evidence. Each item is reported, and any that is
    # absent is a required failure. (Freshness at execution time is enforced again by LiveMarket in Mode A.)
    readiness = {"account_state": bool(acct) and acct.get("status") == "ACTIVE",
                 # the account id itself is never recorded (not even hashed): only that Mode A can bind to it
                 "account_binding_available": bool(r_acct_body.get("id")) if isinstance(r_acct_body, dict) else False,
                 "policy_digest": (proposed or {}).get("digest"),
                 "minimum_exitable_size_btc": (proposed or {}).get("mode_a_q_btc"),
                 "fresh_quote_age_s": age, "bars_complete": comp["status"] == "COMPLETE",
                 "operator_account_attested": (not identity_failures(attested, r_acct_body)) if attested is not None else None}
    missing = [k for k, v in readiness.items() if k not in ("fresh_quote_age_s", "operator_account_attested") and not v]
    if attested is not None and not readiness["operator_account_attested"]:
        missing.append("operator_account_attested")
    if age is None or not (-2 <= age <= RD.LIMITS["max_quote_age_s"]):
        missing.append("fresh_quote")                        # I9-G03: freshness is part of readiness evidence
    chk("execution-readiness evidence present", not missing, {"evidence": readiness, "missing": missing})
    data["execution_readiness"] = readiness
    required_fail = [c["check"] for c in checks if c["result"] == "FAIL"]
    return {"version": VERSION, "kind": "PREFLIGHT_CHECK", "observed_utc": _iso(now_ns),
            "verdict": "PREFLIGHT_PASS" if not required_fail else "PREFLIGHT_FAIL", "failed": required_fail,
            "checks": checks, "data": data, "proposed_policy": proposed,
            "requests": list(t.log), "responses": list(t.responses),
            "post_or_delete_capability": "none (GET-only transport)"}


def _iso(ns):
    return dt.datetime.fromtimestamp(ns // NS, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _quotes(body):
    out = {}
    for s, q in ((body or {}).get("quotes") or {}).items() if isinstance(body, dict) else []:
        try:
            out[s] = {"bid": float(q["bp"]), "ask": float(q["ap"]), "bid_size": float(q["bs"]), "ask_size": float(q["as"]),
                      "t_ns": parse_rfc3339_ns(q["t"])}
        except (KeyError, TypeError, ValueError):
            pass
    return out


def _fetch_bars(t, symbols, start, end):
    """One batch: returns (fetch_paginated result, pagination status). A transport failure is FETCH_FAILED."""
    req = AQ.plan(symbols, start, end, batch=len(symbols))[0]
    failure = {}

    def page(url):
        r = t.get(url)
        if r.cls != "OK" or not isinstance(r.body, dict):
            failure["cls"] = r.cls
            return {"bars": {}}                     # no token key -> INCOMPLETE_TOKEN_MISSING, never COMPLETE
        return AQ.bars_from_alpaca(r.body)
    res = AQ.fetch_paginated(page, req["url"])
    # Alpaca's `end` is INCLUSIVE, so it can return ONE bar stamped exactly at `end` (forming, or complete but
    # outside the half-open grid [start, end)). Only that exact bar is set aside, for scan, outcomes and check alike
    # (I7-G01). Anything else outside the grid (t > end, off-grid, duplicates) stays and voids the symbol.
    res["boundary_set_aside"] = 0
    for s in symbols:
        bs = res["bars"].get(s)
        if bs:
            keep = [b for b in bs if b["t_ns"] != end]
            res["boundary_set_aside"] += len(bs) - len(keep)
            res["bars"][s] = keep
    return res, ("FETCH_FAILED:" + failure["cls"]) if failure else res["pagination"]


# ------------------------------------------------------------------ scan (prepared; run only after authorization)
def clock_skew(responses):
    """Local receive time minus the server's HTTP Date (1 s resolution): evidence for local clock error."""
    from email.utils import parsedate_to_datetime
    sk = []
    for r in responses:
        d, rn = (r.get("headers") or {}).get("date"), r.get("received_ns")
        if d and rn:
            try:
                sk.append(int(rn) / 1e9 - parsedate_to_datetime(d).timestamp())
            except (TypeError, ValueError):
                pass
    if not sk:
        return {"status": "UNKNOWN"}
    lo, hi = min(sk), max(sk)
    # Date truncates to whole seconds, so a correct clock gives values in [0, 1 + latency)
    return {"status": "CLOCK_SKEW_SUSPECTED" if lo < -1.0 or hi > 3.0 else "OK",
            "local_minus_server_s": {"min": round(lo, 3), "max": round(hi, 3)}, "samples": len(sk)}


def _class_counts(responses):
    out = {}
    for r in responses:
        out[r["class"]] = out.get(r["class"], 0) + 1
    return out


def run_scan(t, now_ns, minutes=300, batch=50, clock=None):
    """now_ns: acquisition START (defines the bar window). The information cutoff is taken when acquisition ENDS
    (clock()), so observations that arrived during acquisition are not mislabelled as future (first-scan defect,
    2026-11-29: 6 quotes 0.01-2.7 s after the start instant were rejected, including BTC/USD)."""
    wall0 = time.monotonic(); r0 = len(t.responses)
    r = t.get(PAPER + "/v2/assets?asset_class=crypto")
    if r.cls != "OK" or not isinstance(r.body, list):
        return {"kind": "READ_ONLY_SCAN", "result": "ACQUISITION_FAILED", "why": f"asset listing {r.cls}",
                "response_classes": _class_counts(t.responses[r0:]), "responses": list(t.responses[r0:])}, None
    assets = [{k: a.get(k) for k in ("symbol", "class", "status", "tradable", "min_order_size", "min_trade_increment",
                                     "price_increment")} for a in r.body if isinstance(a, dict)]
    elig, _ = RD.discover_universe(assets)
    end = now_ns // (60 * NS) * 60 * NS; start = end - minutes * 60 * NS
    bars_by, quotes, acq, forming = {}, {}, [], 0
    for i in range(0, len(elig), batch):
        chunk = elig[i:i + batch]
        res, pag = _fetch_bars(t, chunk, start, end)        # a candle forming at acquisition (t >= end) is set aside
        forming += res["boundary_set_aside"]
        comp = AQ.completeness(res["bars"], chunk, start, end, conflicts=res["conflicts"])
        qr = t.get(DATA + "/latest/quotes?symbols=" + ",".join(urlq(s, safe="") for s in chunk))
        qs = _quotes(qr.body) if qr.cls == "OK" else {}
        for s in chunk:
            st = comp[s]["status"]
            usable = pag == "COMPLETE" and st in ("COMPLETE", "PARTIAL")      # INVALID / incomplete never enters
            bars_by[s] = [(b["t_ns"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in res["bars"].get(s, [])] if usable else []
            if s in qs:
                quotes[s] = qs[s]
        acq.append({"symbols": chunk, "pagination": pag, "pages": res["pages"], "conflicts": len(res["conflicts"]),
                    "invalid": len(res["invalid"]), "quotes": qr.cls,
                    "completeness": {s: comp[s]["status"] for s in chunk}})
    # Strike I-6 section 5: a dedicated BTC/USD (reference) quote refresh immediately before the cutoff. A refreshed
    # quote is used only if it is a valid quote with a timestamp not older than the batched one; nothing is invented.
    btc = {"batched_t_ns": str(quotes["BTC/USD"]["t_ns"]) if "BTC/USD" in quotes else None}
    if "BTC/USD" in elig:
        rb = t.get(DATA + "/latest/quotes?symbols=" + urlq("BTC/USD", safe=""))
        qb = _quotes(rb.body).get("BTC/USD") if rb.cls == "OK" else None
        btc.update(refresh_class=rb.cls, refreshed_t_ns=str(qb["t_ns"]) if qb else None)
        if qb and 0 < qb["bid"] < qb["ask"] and ("BTC/USD" not in quotes or qb["t_ns"] >= quotes["BTC/USD"]["t_ns"]):
            quotes["BTC/USD"] = qb; btc["used"] = "refreshed"
        else:
            btc["used"] = "batched" if "BTC/USD" in quotes else "none"
    cutoff_ns = clock() if clock else now_ns                 # information cutoff = end of acquisition
    sc = RD.scan(assets, bars_by, quotes, cutoff_ns)         # bars end at floor(acquisition start)
    pop = population_record(sc, "PROSPECTIVE_REALTIME", cutoff_ns,
                            limitations=["single observation instant", "thresholds exploratory", "paper data feed"])
    pkg = information_package(pop, sc)
    lrec = longitudinal_record(pop, [conventional_assessment(pop, pkg["package_digest"])], pkg["package_digest"])
    ts = {}
    for s_ in elig:
        b = bars_by.get(s_) or []
        q = quotes.get(s_)
        ts[s_] = {"last_bar_t": _iso(b[-1][0]) if b else None, "quote_t_ns": str(q["t_ns"]) if q else None}
    lat = [r["elapsed_ms"] for r in t.responses[r0:] if r.get("elapsed_ms") is not None]
    timing = {"scan_wall_s": round(time.monotonic() - wall0, 3), "requests": len(lat),
              "latency_ms": {"min": min(lat), "median": sorted(lat)[len(lat) // 2], "max": max(lat)} if lat else None}
    timing.update(acquisition_started_ns=str(now_ns), information_cutoff_ns=str(cutoff_ns),
                  acquisition_span_s=round((cutoff_ns - now_ns) / NS, 3))
    ages = sorted((cutoff_ns - q["t_ns"]) / NS for s_, q in quotes.items() if s_ in elig)
    qa = {"n": len(ages), "missing": len(elig) - len(ages),
          "over_limit": sum(1 for a in ages if a > RD.LIMITS["max_quote_age_s"]),
          "future": sum(1 for a in ages if a < 0),
          "min_s": round(ages[0], 3) if ages else None, "median_s": round(ages[len(ages) // 2], 3) if ages else None,
          "max_s": round(ages[-1], 3) if ages else None}
    # Layer A (PROPOSED, descriptive only): what was measurable for every eligible instrument, fresh or not. It has no
    # execution or ranking authority and does not alter the canonical (Layer B) scan above.
    layer_a = {}
    for s_ in elig:
        q = quotes.get(s_)
        b = bars_by.get(s_) or []
        mid = (q["bid"] + q["ask"]) / 2 if q and 0 < q["bid"] < q["ask"] else None
        layer_a[s_] = {"bars_completed": len(b), "zero_volume_bars": sum(1 for x in b if x[5] == 0),
                       "quote_age_s": round((cutoff_ns - q["t_ns"]) / NS, 3) if q else None,
                       "spread_bps": round((q["ask"] - q["bid"]) / mid * 1e4, 3) if mid else None,
                       "execution_grade": next((m["status"] for m in sc["population"] if m["symbol"] == s_), None)}
    return {"version": VERSION, "kind": "READ_ONLY_SCAN", "observed_utc": _iso(cutoff_ns), "interval": [_iso(start), _iso(end)],
            "clock_skew": clock_skew(t.responses[r0:]), "btc_reference": btc, "quote_age_distribution": qa,
            "forming_candles_dropped": forming,
            "layer_a_observation": {"status": "PROPOSED - DESCRIPTIVE ONLY, NO EXECUTION OR RANKING AUTHORITY",
                                    "instruments": layer_a},
            "acquisition": acq, "assets_listed": len(assets), "eligible": len(elig), "scan": sc,
            "population_record": pop, "information_package_digest": pkg["package_digest"], "longitudinal_record": lrec,
            "response_classes": _class_counts(t.responses[r0:]),
            "market_data_timestamps": ts, "timing": timing,
            "b_c_status": "DEFERRED: comparator controls recorded; B/C attach only before the decision deadline",
            "requests": len(t.responses) - r0, "responses": list(t.responses[r0:])}, sc


VALID = ("OPPORTUNITIES", "NO_QUALIFYING_OPPORTUNITY")


def attribute(rep):
    """Where did an attempt's failure originate? Evidence-based labels; the evidence is returned with the label."""
    sc = rep.get("scan") or {}
    res = sc.get("result", rep.get("result"))
    classes = rep.get("response_classes") or {}
    bad = {k: v for k, v in classes.items() if k != "OK"}
    qa = rep.get("quote_age_distribution") or {}
    acq = rep.get("acquisition") or []
    incomplete = [a["pagination"] for a in acq if a.get("pagination") != "COMPLETE"]
    held = {k: v for k, v in bad.items() if k.startswith("NOT_SENT")}
    if held:                                         # Sentinel's own deadline / required-wait rule held requests back
        return "ACQUISITION_BOUND_REACHED", {"not_sent": held, "other_non_ok": {k: v for k, v in bad.items() if k not in held}}
    if res == "ACQUISITION_FAILED" or incomplete or bad:
        return "ALPACA_CONNECTIVITY_OR_API", {"non_ok_responses": bad, "incomplete_pagination": incomplete}
    if qa.get("future") or (rep.get("clock_skew") or {}).get("status") == "CLOCK_SKEW_SUSPECTED":
        return "SENTINEL_OR_LOCAL_CLOCK", {"future_quotes": qa.get("future"), "clock_skew": rep.get("clock_skew")}
    if res in VALID:
        return ("NONE" if res == "OPPORTUNITIES" else "MARKET_CONDITIONS"), {"result": res}
    return "FEED_LIMITATION", {"quotes_over_age_limit": qa.get("over_limit"), "missing_quotes": qa.get("missing"),
                               "btc_reference": rep.get("btc_reference"), "reason": sc.get("reason")}


def attempt_line(n, maxn, rep):
    sc = rep.get("scan") or {}; cov = sc.get("coverage") or {}
    btc = rep.get("btc_reference") or {}; qa = rep.get("quote_age_distribution") or {}
    rb = next((m for m in sc.get("population", []) if m["symbol"] == "BTC/USD"), {})
    btc_state = "valid" if rb.get("metrics") else ("unavailable: " + "; ".join(rb.get("reasons", ["?"])))
    return (f"attempt {n}/{maxn}  {rep.get('observed_utc', '?')}  {sc.get('result', rep.get('result'))}  "
            f"valid {cov.get('valid', 0)}/{cov.get('eligible', 0)}  BTC/USD {btc_state} (quote used: {btc.get('used', '-')})  "
            f"quotes >15 s: {qa.get('over_limit', '-')}  median age {qa.get('median_s', '-')} s  "
            f"responses {rep.get('response_classes', {})}")


def run_session(inner, clock, sleeper, max_attempts=5, interval_s=60, max_duration_s=300, say=print, mono=None):
    """Strike I-6: bounded read-only acquisition session. Each attempt is a COMPLETE, independent scan with its own
    cutoff, population, coverage and result; nothing is merged across attempts. Stops at the first rankable scan
    (OPPORTUNITIES or NO_QUALIFYING_OPPORTUNITY) or when the attempt or duration limit is reached. Attempts start
    at most every `interval_s`; no attempt starts after the deadline."""
    mono = mono or clock                                     # I9-G02: elapsed time and spacing on MONOTONIC time
    t0 = clock(); m0 = mono(); deadline = t0 + max_duration_s * NS
    m_deadline = m0 + max_duration_s * NS
    pt = PoliteTransport(inner, clock, sleeper, deadline_ns=deadline, mono=mono)
    attempts, reports = [], []
    for n in range(1, max_attempts + 1):
        if mono() >= m_deadline:
            break
        a0 = clock(); am = mono()
        rep, sc = run_scan(pt, a0, clock=clock)
        origin, ev = attribute(rep)
        res = (rep.get("scan") or {}).get("result", rep.get("result"))
        attempts.append({"attempt": n, "started_ns": str(a0), "result": res, "origin": origin, "evidence": ev,
                         "coverage": (rep.get("scan") or {}).get("coverage"), "btc_reference": rep.get("btc_reference"),
                         "quote_age_distribution": rep.get("quote_age_distribution"),
                         "response_classes": rep.get("response_classes"), "timing": rep.get("timing"),
                         "population_record_id": (rep.get("population_record") or {}).get("record_id")})
        reports.append((rep, sc))
        say(attempt_line(n, max_attempts, rep))
        if res in VALID:
            break
        nxt = am + interval_s * NS
        if n == max_attempts or nxt >= m_deadline:
            break
        w = max(0.0, (nxt - mono()) / NS)
        say(f"  waiting {w:.0f} s before attempt {n + 1} (no requests during the wait)")
        sleeper(w)
    valid = next((a["attempt"] for a in attempts if a["result"] in VALID), None)
    last_rep = reports[-1][0]
    descriptive = None
    if valid is None and last_rep.get("scan"):
        from .economics import analyse
        members = [m["symbol"] for m in last_rep["scan"]["population"] if m.get("metrics")]
        if members:
            descriptive = dict(analyse(last_rep, symbols=members), label="DESCRIPTIVE ECONOMIC ASSESSMENT - NOT A RADAR "
                               "RANKING (canonical ranking not admissible in this session)")
    summary = {"kind": "ACQUISITION_SESSION", "version": VERSION, "started_utc": _iso(t0), "ended_utc": _iso(clock()),
               "limits": {"max_attempts": max_attempts, "interval_s": interval_s, "max_duration_s": max_duration_s},
               "attempts": attempts, "valid_snapshot": "yes" if valid else "no", "valid_attempt": valid,
               "rate_limit_and_retry_events": pt.events, "descriptive_assessment": descriptive,
               "note": "attempts are independent observations; none is merged into another"}
    return summary, reports


def retro_volatility(t, scan_report, symbol, now_ns):
    """Strike I-8R section 3A, DESCRIPTIVE ONLY. Re-fetch (keyless, read-only) the exact bar window a recorded scan
    used for one symbol, verify that it REPRODUCES the recorded rv30, and only then decompose the trailing 60
    one-minute returns: each return's share of the variance, the largest one's bar time and age at the scan's
    information cutoff, top-3 share, and the leave-one-out rv30 / cost burden. This is a RETROSPECTIVE RETRIEVAL,
    acquired now, distinct from the original evidence; nothing in the original artifacts is changed."""
    import math, statistics
    start, end = (parse_rfc3339_ns(x) for x in scan_report["interval"])
    cutoff = int(((scan_report.get("population_record") or {}).get("information_cutoff_ns"))
                 or scan_report["timing"]["information_cutoff_ns"])
    member = next((m for m in (scan_report.get("scan") or {}).get("population", []) if m["symbol"] == symbol), None)
    rec = (member or {}).get("metrics") or {}
    base = {"kind": "RETROSPECTIVE_VOLATILITY_DECOMPOSITION", "provenance": "RETROSPECTIVE_RETRIEVAL",
            "authority": "DESCRIPTIVE - NO AUTHORITY", "symbol": symbol, "retrieved_utc": _iso(now_ns),
            "scan_interval": scan_report["interval"], "scan_information_cutoff_utc": _iso(cutoff),
            "recorded": {k: rec.get(k) for k in ("rv15_bps", "rv30_bps", "cost_bps_roundtrip", "cost_burden")}}
    if not rec.get("rv30_bps"):
        return dict(base, result="NO_RECORDED_METRICS", why=f"{symbol} had no valid metrics in this scan")
    res, pag = _fetch_bars(t, [symbol], start, end)
    comp = AQ.completeness(res["bars"], [symbol], start, end, conflicts=res["conflicts"])[symbol]
    inwin = {b["t_ns"]: (b["t_ns"], b["c"], b["v"]) for b in res["bars"].get(symbol, []) if start <= b["t_ns"] < end}
    bars = sorted(inwin.values())[-RD.LIMITS["min_bars"]:]      # exactly the scan's half-open window, one per minute
    base.update(pagination=pag, completeness=comp["status"], bars_retrieved=len(bars),
                responses=_class_counts(t.responses))
    if comp["status"] == "INVALID" or res["conflicts"] or res["invalid"]:      # I9-G05: never decompose invalid data
        return dict(base, result="RETRIEVAL_INVALID",
                    why=f"completeness {comp['status']}, conflicts {len(res['conflicts'])}, invalid {len(res['invalid'])}")
    if pag != "COMPLETE" or len(bars) < 61 or any(bars[k + 1][0] - bars[k][0] != 60 * NS for k in range(len(bars) - 61, len(bars) - 1)):
        return dict(base, result="RETRIEVAL_INCOMPLETE")
    rec_last = rec.get("last_bar_t_ns")
    base["terminal_bar_utc"] = _iso(bars[-1][0])
    if rec_last is not None and int(rec_last) != bars[-1][0]:                # I9-G05: same terminal bar as the scan
        return dict(base, result="NOT_REPRODUCED", reproduced=False,
                    why=f"terminal bar {_iso(bars[-1][0])} differs from the scan's {_iso(int(rec_last))}")
    c = [b[1] for b in bars]
    idx = list(range(len(c) - 60, len(c)))
    lr = [math.log(c[i] / c[i - 1]) for i in idx]
    rv30 = statistics.pstdev(lr) * math.sqrt(30) * 1e4
    reproduced = abs(rv30 - rec["rv30_bps"]) <= max(1e-3, 1e-6 * rec["rv30_bps"])
    base.update(recomputed_rv30_bps=round(rv30, 6), reproduced=reproduced)
    if not reproduced:                                       # the retrieval is not the original basis: no claims
        return dict(base, result="NOT_REPRODUCED",
                    why="re-fetched bars do not reproduce the recorded rv30; no decomposition is reported")
    mu = statistics.fmean(lr); d2 = [(x - mu) ** 2 for x in lr]; tot = sum(d2)
    order = sorted(range(60), key=lambda j: -d2[j])
    j = order[0]; i = idx[j]
    loo = [x for k, x in enumerate(lr) if k != j]
    rv30_loo = statistics.pstdev(loo) * math.sqrt(30) * 1e4
    top = [{"bar_t_utc": _iso(bars[idx[k]][0]), "age_at_cutoff_min": round((cutoff - (bars[idx[k]][0] + 60 * NS)) / NS / 60, 1),
            "return_bps": round(lr[k] * 1e4, 2), "variance_share": round(d2[k] / tot, 4), "bar_volume": bars[idx[k]][2]}
           for k in order[:5]]
    seq = [{"bar_t_utc": _iso(bars[i_][0]), "close": bars[i_][1], "return_bps": round(lr[k] * 1e4, 4),
            "bar_volume": bars[i_][2]} for k, i_ in enumerate(idx)]               # I9-G05: retained sequence
    return dict(base, result="DECOMPOSED", window_returns=60, return_sequence=seq,
                max_single_share=round(d2[j] / tot, 4), top3_share=round(sum(d2[k] for k in order[:3]) / tot, 4),
                largest=top[0], top5=top,
                leave_one_out={"rv30_bps": round(rv30_loo, 4),
                               "cost_burden_hypothetical": round(rec["cost_bps_roundtrip"] / rv30_loo, 4) if rv30_loo else None,
                               "note": "COMPUTED here; not a Sentinel decision; thresholds unchanged"},
                zero_volume_returns=sum(1 for k in range(60) if bars[idx[k]][2] == 0),
                estimator_note="rv15 = sd x sqrt(15) and rv30 = sd x sqrt(30) of the SAME 60 one-minute returns: "
                               "deterministic rescalings, not independent evidence")


def outcome_status_summary(record):
    """I8 section 6: reference provenance and every non-observed outcome status, counted over members with a reference."""
    if not record:
        return None
    prov, missing = {}, {}
    for m in record["members"]:
        for h, o in m["outcomes"].items():
            if o["status"] == "NOT_APPLICABLE":
                continue
            if o["status"] == "OBSERVED":
                prov[o.get("reference_provenance", "UNKNOWN")] = prov.get(o.get("reference_provenance", "UNKNOWN"), 0) + 1
            else:
                missing[o["status"]] = missing.get(o["status"], 0) + 1
    return {"provenance": prov, "not_observed": missing}


def run_outcomes(t, now_ns, scan_report, batch=50):
    """Forward outcomes at 5/15/30 min for EVERY member with a reference price (rejected members included), from bars
    fetched after the fact. Only bars completed by now are used; immature horizons stay PENDING."""
    if not scan_report.get("population_record"):         # e.g. an observation slot whose acquisition failed
        return {"kind": "OUTCOME_OBSERVATION", "result": "NO_POPULATION_RECORD",
                "why": f"the scan report has no population record (result {scan_report.get('result')})"}
    pop = scan_report["population_record"]
    obs = int(pop["observed_ns"]); start = obs // (60 * NS) * 60 * NS
    dl = int(scan_report.get("longitudinal_record", {}).get("decision_deadline_ns", obs))
    span = (dl - start) // (60 * NS) + max(HORIZONS) + 2                     # through deadline + 30 min (+ margin)
    end = min(now_ns // (60 * NS) * 60 * NS, start + span * 60 * NS)
    if end <= start:
        return {"kind": "OUTCOME_OBSERVATION", "result": "NOT_MATURED", "parent_record_id": pop["record_id"]}
    syms = sorted(m["symbol"] for m in pop["members"] if m["reference_close"] is not None)
    bars, acq = {}, []
    for i in range(0, len(syms), batch):
        chunk = syms[i:i + batch]
        res, pag = _fetch_bars(t, chunk, start, end)
        comp = AQ.completeness(res["bars"], chunk, start, end, conflicts=res["conflicts"])
        for s in chunk:
            if pag == "COMPLETE" and comp[s]["status"] in ("COMPLETE", "PARTIAL"):
                bars[s] = [(b["t_ns"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in res["bars"].get(s, [])]
        acq.append({"symbols": chunk, "pagination": pag, "boundary_bars_set_aside": res["boundary_set_aside"],
                    "completeness": {s: comp[s]["status"] for s in chunk}})
    feed = ReplayFeed(bars); feed.advance(now_ns)
    return {"version": VERSION, "kind": "OUTCOME_OBSERVATION", "observed_utc": _iso(now_ns),
            "parent_record_id": pop["record_id"], "interval": [_iso(start), _iso(end)], "acquisition": acq,
            "outcome_record": (orec := observe_outcomes(pop, feed, obs)),
            "comparison_outcome_record": (crec := comparison_outcomes(pop, feed, dl)),
            "status_summary": {"scan_time": outcome_status_summary(orec), "from_deadline": outcome_status_summary(crec)},
            "outcome_kinds": {"gross_return": "HYPOTHETICAL: close at horizon / reference close - 1",
                              "net_of_estimated_cost": "HYPOTHETICAL: gross minus spread + 2 x 25 bps taker at the scan",
                              "executable_assumptions": "IOC taker at the reference price; no slippage, size or latency "
                                                        "modelled; top-of-book liquidity only at the scan instant",
                              "data_limitations": "1-minute bars; minutes without trades may be absent; a horizon "
                                                  "with a stale gap stays PENDING",
                              "paper_fills": "NONE (no orders in this experiment)"},
            "responses": list(t.responses)}


# ------------------------------------------------------------------ artifacts / CLI
def _out_dir(base, kind, now_ns):
    real = os.path.realpath(base)
    nr, root = os.path.normcase(real), os.path.normcase(REPO_ROOT)
    if nr == root or nr.startswith(root + os.sep):
        raise SystemExit("refused: --out must be OUTSIDE the repository (artifacts are not committed)")
    d = os.path.join(real, f"{kind}_{_iso(now_ns).replace(':', '')}_{secrets.token_hex(3)}")
    os.makedirs(d, exist_ok=False)
    return d


def write_artifacts(d, files):
    sums = []
    for name, obj in files.items():
        data = (obj if isinstance(obj, str) else json.dumps(obj, indent=2, sort_keys=True, default=str)).encode("utf-8")
        with open(os.path.join(d, name), "wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}")
    with open(os.path.join(d, "SHA256SUMS.txt"), "w", newline="\n") as f:
        f.write("\n".join(sums) + "\n")
    return sums


def _atomic_write(path, data):
    """Write to a temporary file in the same folder, fsync, then os.replace: a reader never sees a partial file."""
    tmp = path + ".partial"
    try:
        with open(tmp, "wb") as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:                                   # interruption mid-write: leave no partial file behind
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def _append_artifacts(d, files, sums):
    """I7-G08: write files as they are produced, each atomically, then atomically replace SHA256SUMS.txt over
    everything written so far. Limitation: a hard kill between a file's replace and the manifest's replace leaves
    that one file present but not yet listed; the manifest always describes complete, unmodified files."""
    for name, obj in files.items():
        data = (obj if isinstance(obj, str) else json.dumps(obj, indent=2, sort_keys=True, default=str)).encode("utf-8")
        _atomic_write(os.path.join(d, name), data)
        sums[name] = hashlib.sha256(data).hexdigest()
    _atomic_write(os.path.join(d, "SHA256SUMS.txt"), "".join(f"{h}  {n}\n" for n, h in sums.items()).encode("utf-8"))


def run_observe_cli(t, now_ns, source, d, args):
    from .observe import run_observation
    from .terminal import render_snapshot
    sums, committed = {}, []

    def keep(k, rep, sc, sn, txt):
        files = {f"observation_{k + 1:02d}_display.txt": txt + "\n"}
        if rep is not None:
            rep["source"] = source
            files[f"observation_{k + 1:02d}_scan_report.json"] = rep
            if sc is not None:
                files[f"observation_{k + 1:02d}_terminal_snapshot.txt"] = render_snapshot(
                    sc, int(rep["timing"]["information_cutoff_ns"]), source)
        _append_artifacts(d, files, sums)
        committed.append(k)                                 # I8-G10: files AND manifest committed for this slot

    if args.offline_fixture:                                    # synthetic clock: the grid runs instantly
        state = {"t": now_ns}
        clk = lambda: state["t"]
        slp = lambda s: state.__setitem__("t", state["t"] + int(s * NS))
        mono = None
    else:
        clk, slp, mono = time.time_ns, time.sleep, time.monotonic_ns
    summ, snaps = run_observation(t, clk, slp, duration_s=args.duration_s, interval_s=args.interval_s, on_snapshot=keep,
                                  source=source, mono=mono)
    summ["source"] = source
    summ["acquired_slots"] = [s_["slot"] for s_ in snaps if s_["status"] in ("COMPLETED", "REJECTED_OVERDUE",
                                                                                   "REJECTED_TEMPORALLY_AMBIGUOUS")]
    summ["artifact_committed_slots"] = list(committed)
    summ["uncommitted_slots"] = [k for k in (s_["slot"] for s_ in snaps) if k not in committed]
    _append_artifacts(d, {"observation_session_report.json": summ}, sums)
    print(f"OBSERVATION  completed {summ['completed_observations']}/{summ['scheduled_observations']}  "
          f"valid {summ['valid_snapshots']}  missed {len(summ['missed_observations'])}  "
          f"unique qualifying {len(summ['unique_qualifying_instruments'])}"
          + (f"  {summ['interrupted']}" if summ["interrupted"] else "") + f"  source={source}  folder={d}")
    return [f"{h}  {n}" for n, h in sums.items()]


def build_transport(args):
    if args.offline_fixture:
        with open(args.offline_fixture, encoding="utf-8") as f:
            fx = json.load(f)
        seen = []
        t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                              connection_factory=fixture_factory(fx["fixtures"], seen))
        now = int(fx["outcomes_now_ns"]) if args.command in ("outcomes", "volatility") else int(fx["now_ns"])
        return t, now, "OFFLINE_FIXTURE", fx.get("probe_coid")
    if args.command in ("outcomes", "volatility"):          # keyless: data host only, no credentials loaded
        return ReadOnlyTransport(), time.time_ns(), "LIVE_READ_ONLY_DATA_KEYLESS", None
    key, sec = os.environ.get(ENV_KEY), os.environ.get(ENV_SECRET)
    if not key or not sec:
        raise SystemExit(f"refused: set {ENV_KEY} and {ENV_SECRET} in this shell (values are never printed)")
    return ReadOnlyTransport({"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}), time.time_ns(), "LIVE_READ_ONLY_PAPER", None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sl_pt_001i.preflight", description="read-only paper pre-flight (GET only)")
    ap.add_argument("command", choices=("check", "scan", "outcomes", "session", "observe", "volatility"))
    ap.add_argument("--symbol", help="volatility: one USD pair recorded in --scan-report, e.g. TRUMP/USD")
    ap.add_argument("--duration-s", type=int, default=600, help="observe: window (<= 600 s); last slot at T+duration")
    ap.add_argument("--max-attempts", type=int, default=5)
    ap.add_argument("--interval-s", type=int, default=60)
    ap.add_argument("--max-duration-s", type=int, default=300)
    ap.add_argument("--scan-report", help="outcomes: the scan_report.json whose population is followed up")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--offline-fixture", metavar="FIXTURE.json")
    g.add_argument("--live-read-only", action="store_true", help="real GET requests (requires Founder authorization)")
    ap.add_argument("--out", required=True, help="artifact folder OUTSIDE the repository")
    ap.add_argument("--minimum-profile", choices=(CONSERVATIVE_PROFILE,), help="check only; conditional Paper sizing model")
    ap.add_argument("--proposal-bid-headroom-bps", type=int, choices=PROPOSAL_BID_HEADROOM_BPS,
                    help="check only; candidate proposal-to-send allowance, frozen in the proposed digest")
    ap.add_argument("--p21", action="store_true", help="F-3 D11R (check only); requires an FD-B-2 release")
    ap.add_argument("--release-record", help="--p21: FD-B-2 release record (JSON)")
    ap.add_argument("--release-sha256", help="--p21: SHA-256 of the release record, typed by the operator")
    ap.add_argument("--prior-report", help="--p21: previously accepted D11 report (renewal binding)")
    args = ap.parse_args(argv)
    if args.p21:                                     # FD-B-1: every refusal below precedes credential loading and I/O
        from . import d11r_f3 as B
        from . import binding as BD
        if args.command != "check" or not args.live_read_only or args.minimum_profile or args.proposal_bid_headroom_bps:
            B.refuse("--p21 is only 'check --live-read-only' without sizing options")
        harness = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        release = B.check_release(args.release_record, args.release_sha256, lambda: B.code_commit(harness))
        home = BD.default_home()
        B.consume_release(home, release)
    if args.proposal_bid_headroom_bps is not None and args.minimum_profile != CONSERVATIVE_PROFILE:
        ap.error("--proposal-bid-headroom-bps requires --minimum-profile " + CONSERVATIVE_PROFILE)
    if args.minimum_profile and args.command != "check":
        ap.error("--minimum-profile requires check")
    t, now_ns, source, probe = build_transport(args)
    d = _out_dir(args.out, args.command, now_ns)
    if args.command == "check":
        sink = []
        rep = run_check(t, now_ns, probe, clock=None if args.offline_fixture else time.time_ns, account_sink=sink,
                        minimum_profile=args.minimum_profile, proposal_bid_headroom_bps=args.proposal_bid_headroom_bps)
        if args.p21:                                                  # FD-B-1: the one sealed asset GET
            B.sealed_observation(rep, dict(t._cred), home, args.prior_report, sink[0] if sink else None)   # same loaded keys
        rep["clock_skew"] = clock_skew(t.responses)
        rep["source"] = source
        sums = write_artifacts(d, {"preflight_report.json": rep})
        print(f"{rep['verdict']}  source={source}  folder={d}")
        if source == "LIVE_READ_ONLY_PAPER" and rep["verdict"] == "PREFLIGHT_PASS":
            from . import binding as BD                               # EAR-0025 (CX-02, FD-2): private receipt
            try:
                BD.record_d11_receipt(BD.default_home(), os.path.join(d, "preflight_report.json"), sink[0] if sink else None)
                print("  account binding receipt: RECORDED (private domain; outcome only)")
            except BD.BindingRefused as e:
                print("  account binding receipt: REFUSED: " + "; ".join(e.failures))
                sink.clear(); return 3
        sink.clear()
        for c in rep["checks"]:
            print(f"  {c['result']:<4} {c['check']}")
    elif args.command == "session":
        if not (1 <= args.max_attempts <= 5 and 30 <= args.interval_s and args.max_duration_s <= 300):
            raise SystemExit("refused: session limits are at most 5 attempts, >= 30 s apart, within 300 s")
        clk = (lambda: now_ns) if args.offline_fixture else time.time_ns
        slp = (lambda s: None) if args.offline_fixture else time.sleep
        summ, reports = run_session(t, clk, slp, args.max_attempts, args.interval_s, args.max_duration_s,
                                    mono=None if args.offline_fixture else time.monotonic_ns)
        summ["source"] = source
        files = {"session_report.json": summ}
        from .terminal import render_snapshot
        for i, (r_, sc_) in enumerate(reports, 1):
            r_["source"] = source
            files[f"attempt_{i}_scan_report.json"] = r_
            if sc_ is not None:
                files[f"attempt_{i}_terminal_snapshot.txt"] = render_snapshot(sc_, int(r_["timing"]["information_cutoff_ns"]), source)
        sums = write_artifacts(d, files)
        last = reports[-1][1]
        if last is not None:
            print(files[f"attempt_{len(reports)}_terminal_snapshot.txt"])
        print(f"SESSION  valid snapshot: {summ['valid_snapshot']}" + (f" (attempt {summ['valid_attempt']})" if summ["valid_attempt"] else "")
              + f"  attempts {len(reports)}  source={source}  folder={d}")
        if summ["descriptive_assessment"]:
            print("  no admissible ranking: descriptive economic assessment written to session_report.json")
    elif args.command == "observe":
        if not (60 <= args.duration_s <= 600 and args.interval_s == 60):
            raise SystemExit("refused: observe is a 60-second grid over at most 600 s (at most 11 snapshots)")
        sums = run_observe_cli(t, now_ns, source, d, args)
    elif args.command == "volatility":
        if not (args.scan_report and args.symbol):
            raise SystemExit("refused: volatility needs --scan-report and --symbol")
        with open(args.scan_report, encoding="utf-8") as f:
            rep = retro_volatility(t, json.load(f), args.symbol, now_ns)
        rep["source"] = source
        sums = write_artifacts(d, {"volatility_report.json": rep})
        print(f"{rep['result']}  {rep['symbol']}  provenance={rep['provenance']}  source={source}  folder={d}")
        if rep["result"] == "DECOMPOSED":
            lg = rep["largest"]
            print(f"  recorded rv30 {rep['recorded']['rv30_bps']} bp; reproduced {rep['recomputed_rv30_bps']} bp")
            print(f"  largest return {lg['return_bps']} bp at {lg['bar_t_utc']} ({lg['age_at_cutoff_min']} min before cutoff), "
                  f"variance share {rep['max_single_share']}, top-3 {rep['top3_share']}, bar volume {lg['bar_volume']}")
            print(f"  leave-one-out rv30 {rep['leave_one_out']['rv30_bps']} bp; hypothetical cost burden "
                  f"{rep['leave_one_out']['cost_burden_hypothetical']} (computed, not a Sentinel decision)")
        elif rep.get("why"):
            print("  " + rep["why"])
    elif args.command == "outcomes":
        if not args.scan_report:
            raise SystemExit("refused: outcomes needs --scan-report")
        with open(args.scan_report, encoding="utf-8") as f:
            rep = run_outcomes(t, now_ns, json.load(f))
        rep["source"] = source
        sums = write_artifacts(d, {"outcome_report.json": rep})
        rec = rep.get("outcome_record")
        print(f"{rep.get('result', 'OBSERVED')}  source={source}  folder={d}")
        if rec:
            n = {h: sum(1 for m in rec["members"] if m["outcomes"][str(h)]["status"] == "OBSERVED") for h in HORIZONS}
            print("  observed members by horizon (min): " + ", ".join(f"{h}: {k}" for h, k in n.items()))
            for label, r_ in (("scan-time", rec), ("from decision deadline", rep.get("comparison_outcome_record"))):
                st = outcome_status_summary(r_)
                if st:
                    print(f"  {label}: reference provenance {st['provenance']}; not observed {st['not_observed']}")
            print("  costs: HYPOTHETICAL - spread at the scan + 2 x 25 bp taker; no slippage, size or latency modelled")
    else:
        rep, sc = run_scan(t, now_ns, clock=None if args.offline_fixture else time.time_ns)
        rep["source"] = source
        files = {"scan_report.json": rep}
        if sc is not None:
            from .terminal import render_snapshot
            files["terminal_snapshot.txt"] = render_snapshot(sc, now_ns, source)
        sums = write_artifacts(d, files)
        print(f"{rep.get('scan', {}).get('result', rep.get('result'))}  source={source}  folder={d}")
        if sc is not None:
            print(files["terminal_snapshot.txt"])
    for s in sums:
        print("  " + s)
    return 0


if __name__ == "__main__":
    sys.exit(main())
