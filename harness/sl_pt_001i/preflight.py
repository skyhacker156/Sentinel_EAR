"""Strike I-3 Front A: read-only paper pre-flight and read-only full-universe scan. GET ONLY.

    python -B -m sl_pt_001i.preflight check --offline-fixture FIXTURE.json --out DIR
    python -B -m sl_pt_001i.preflight check --live-read-only --out DIR          (only after Founder authorization)
    python -B -m sl_pt_001i.preflight scan  --live-read-only --out DIR          (only after SEPARATE authorization)

This module imports no order-capable client: it uses transport.ReadOnlyTransport, whose only method is GET
(AST-tested). Keys are read from APCA_API_KEY_ID / APCA_API_SECRET_KEY, sent only to paper-api.alpaca.markets, and
never printed or written. Artifacts go to a new timestamped folder that must be OUTSIDE the repository; account
identifiers are hashed. Nothing here creates, changes or cancels an order; nothing adopts a policy: the frozen
policy is reported as PROPOSED for Founder adoption.
"""
import argparse, datetime as dt, hashlib, json, os, secrets, sys, time
from fractions import Fraction
from urllib.parse import quote as urlq

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001.exact import parse_rfc3339_ns

from .transport import ReadOnlyTransport, fixture_factory, DATA_HOST
from .broker import PAPER_HOST, btc_position
from .lifecycle import freeze_policy_from_account, smallest_exitable_q, reservation_for, NS, S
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
    summary["account_id_sha256_16"] = _h(b.get("id", "")); summary["account_number_sha256_16"] = _h(b.get("account_number", ""))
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
def run_check(t, now_ns, probe_coid=None, clock=None):
    probe_coid = probe_coid or "SL1I-PREFLIGHT-" + secrets.token_hex(8)
    checks, data = [], {}

    def chk(name, ok, detail, required=True):
        checks.append({"check": name, "result": "PASS" if ok else ("FAIL" if required else "INFO"), "detail": detail,
                       "required": "yes" if required else "no"})

    r = t.get(PAPER + "/v2/account")
    acct, f = validate_account(r.body) if r.cls == "OK" else ({}, [f"response {r.cls}"])
    chk("account", r.cls == "OK" and not f, f or "ok"); data["account"] = acct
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
    chk("quote age <= 15 s", age is not None and -2 <= age <= 15, {"age_s": age}, required=False)

    end = now_ns // (60 * NS) * 60 * NS; start = end - 15 * 60 * NS
    bars, pag = _fetch_bars(t, ["BTC/USD"], start, end)
    comp = AQ.completeness(bars["bars"], ["BTC/USD"], start, end, conflicts=bars["conflicts"])["BTC/USD"]
    chk("keyless BTC/USD 1-min bars, pagination explicit", pag == "COMPLETE", {"pagination": pag, "coverage": comp})

    proposed = None
    if acct and asset and not [c for c in checks if c["check"] in ("account", "asset BTC/USD metadata") and c["result"] != "PASS"]:
        pol = freeze_policy_from_account(acct["cash"], acct["equity"], asset)
        q = smallest_exitable_q(pol)
        L = Fraction(str(qt["ask"])) if qt else None
        R = reservation_for(q, L, pol) if L else None
        proposed = {"status": "PROPOSED - requires Founder adoption before any order", "digest": pol.digest(),
                    "fields": {k: (S(v) if isinstance(v, Fraction) else v) for k, v in pol.__dict__.items()},
                    "mode_a_q_btc": S(q), "mode_a_reservation_usd_at_ask": S(R) if R is not None else None}
        chk("Mode A size fits proposed R7/R8", R is not None and R <= pol.max_buy_reservation and q * L <= pol.max_btc_notional,
            {"reservation": S(R) if R is not None else None, "R7": S(pol.max_buy_reservation), "R8": S(pol.max_btc_notional)})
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


def run_scan(t, now_ns, minutes=300, batch=50, clock=None):
    """now_ns: acquisition START (defines the bar window). The information cutoff is taken when acquisition ENDS
    (clock()), so observations that arrived during acquisition are not mislabelled as future (first-scan defect,
    2026-11-29: 6 quotes 0.01-2.7 s after the start instant were rejected, including BTC/USD)."""
    wall0 = time.monotonic()
    r = t.get(PAPER + "/v2/assets?asset_class=crypto")
    if r.cls != "OK" or not isinstance(r.body, list):
        return {"kind": "READ_ONLY_SCAN", "result": "ACQUISITION_FAILED", "why": f"asset listing {r.cls}"}, None
    assets = [{k: a.get(k) for k in ("symbol", "class", "status", "tradable", "min_order_size", "min_trade_increment",
                                     "price_increment")} for a in r.body if isinstance(a, dict)]
    elig, _ = RD.discover_universe(assets)
    end = now_ns // (60 * NS) * 60 * NS; start = end - minutes * 60 * NS
    bars_by, quotes, acq = {}, {}, []
    for i in range(0, len(elig), batch):
        chunk = elig[i:i + batch]
        res, pag = _fetch_bars(t, chunk, start, end)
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
    lat = [r["elapsed_ms"] for r in t.responses if r.get("elapsed_ms") is not None]
    timing = {"scan_wall_s": round(time.monotonic() - wall0, 3), "requests": len(lat),
              "latency_ms": {"min": min(lat), "median": sorted(lat)[len(lat) // 2], "max": max(lat)} if lat else None}
    timing.update(acquisition_started_ns=str(now_ns), information_cutoff_ns=str(cutoff_ns),
                  acquisition_span_s=round((cutoff_ns - now_ns) / NS, 3))
    return {"version": VERSION, "kind": "READ_ONLY_SCAN", "observed_utc": _iso(cutoff_ns), "interval": [_iso(start), _iso(end)],
            "clock_skew": clock_skew(t.responses),
            "acquisition": acq, "assets_listed": len(assets), "eligible": len(elig), "scan": sc,
            "population_record": pop, "information_package_digest": pkg["package_digest"], "longitudinal_record": lrec,
            "market_data_timestamps": ts, "timing": timing,
            "b_c_status": "DEFERRED: comparator controls recorded; B/C attach only before the decision deadline",
            "requests": len(t.log), "responses": list(t.responses)}, sc


def run_outcomes(t, now_ns, scan_report, batch=50):
    """Forward outcomes at 5/15/30 min for EVERY member with a reference price (rejected members included), from bars
    fetched after the fact. Only bars completed by now are used; immature horizons stay PENDING."""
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
        acq.append({"symbols": chunk, "pagination": pag, "completeness": {s: comp[s]["status"] for s in chunk}})
    feed = ReplayFeed(bars); feed.advance(now_ns)
    return {"version": VERSION, "kind": "OUTCOME_OBSERVATION", "observed_utc": _iso(now_ns),
            "parent_record_id": pop["record_id"], "interval": [_iso(start), _iso(end)], "acquisition": acq,
            "outcome_record": observe_outcomes(pop, feed, obs),
            "comparison_outcome_record": comparison_outcomes(pop, feed, dl),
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


def build_transport(args):
    if args.offline_fixture:
        with open(args.offline_fixture, encoding="utf-8") as f:
            fx = json.load(f)
        seen = []
        t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                              connection_factory=fixture_factory(fx["fixtures"], seen))
        now = int(fx["outcomes_now_ns"]) if args.command == "outcomes" else int(fx["now_ns"])
        return t, now, "OFFLINE_FIXTURE", fx.get("probe_coid")
    if args.command == "outcomes":                          # keyless: data host only, no credentials loaded
        return ReadOnlyTransport(), time.time_ns(), "LIVE_READ_ONLY_DATA_KEYLESS", None
    key, sec = os.environ.get(ENV_KEY), os.environ.get(ENV_SECRET)
    if not key or not sec:
        raise SystemExit(f"refused: set {ENV_KEY} and {ENV_SECRET} in this shell (values are never printed)")
    return ReadOnlyTransport({"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}), time.time_ns(), "LIVE_READ_ONLY_PAPER", None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sl_pt_001i.preflight", description="read-only paper pre-flight (GET only)")
    ap.add_argument("command", choices=("check", "scan", "outcomes"))
    ap.add_argument("--scan-report", help="outcomes: the scan_report.json whose population is followed up")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--offline-fixture", metavar="FIXTURE.json")
    g.add_argument("--live-read-only", action="store_true", help="real GET requests (requires Founder authorization)")
    ap.add_argument("--out", required=True, help="artifact folder OUTSIDE the repository")
    args = ap.parse_args(argv)
    t, now_ns, source, probe = build_transport(args)
    d = _out_dir(args.out, args.command, now_ns)
    if args.command == "check":
        rep = run_check(t, now_ns, probe, clock=None if args.offline_fixture else time.time_ns)
        rep["clock_skew"] = clock_skew(t.responses)
        rep["source"] = source
        sums = write_artifacts(d, {"preflight_report.json": rep})
        print(f"{rep['verdict']}  source={source}  folder={d}")
        for c in rep["checks"]:
            print(f"  {c['result']:<4} {c['check']}")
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
