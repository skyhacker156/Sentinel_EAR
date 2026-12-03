"""SL-PT-001 OFC-010 - venue-minimum probe v2 (identical rules to OFC-005; the UTC day is a required argument)

Derived from ofc005_venue_minimum_probe.py (sha256 f49c42bd...ab12); only change: --utc-day-end replaces the hard-coded
2026-12-03 day end, and the cut-off line names D13.

Original header follows. SL-PT-001 OFC-005 - D15 venue-minimum probe (READ-ONLY; founder tooling, not part of the pinned harness).

Purpose: the dynamic venue-minimum risk (D2 disclosed limit 2). The smoke shows the proposal but never re-reads the
BTC/USD asset, so it cannot tell whether the venue minimum has moved since D11. This probe does that and nothing else.

Run from <repo>\\harness at the implementation pin, with APCA_API_KEY_ID / APCA_API_SECRET_KEY set in the process:
    py -3.12 -B <this file> --preflight-report <private report> --adopt-policy-digest <64 hex>

Network: exactly two GETs through the pinned GET-only ReadOnlyTransport:
    paper-api.alpaca.markets/v2/assets/BTC%2FUSD (keyed), data.alpaca.markets latest BTC/USD quote (keyless).
No POST/DELETE capability exists in this path. Prints asset metadata, the quote and computed values only: no account
data is requested or printed. Writes nothing.

Exit 0 = PROBE PASS, 2 = STOP (a rule failed), 1 = could not run.
"""
import argparse
import datetime as dt
import os
import sys
from fractions import Fraction as F

MIN_NOTIONAL = F(1)                  # Alpaca: $1 minimum notional on entry orders (DOCUMENTED, support article)
NOTIONAL_FLOOR = F("1.003")          # OFC-005 margin: 0.3% above the venue minimum, for drift between D15 and D13
UTC_DAY_END = None                   # set from --utc-day-end (the 00:00Z that ends the D11 UTC day)
D15_LATEST = None                    # UTC_DAY_END - 60 min: latest start, leaves >= 60 min for D13


def S(x):
    x = F(x)
    s = f"{x.numerator / x.denominator:.12f}".rstrip("0").rstrip(".")
    return s if F(s) == x else f"{float(x):.12g}"


def evaluate(pol, asset, quote, now_utc):
    """pure: returns (rules, info). rules = [(name, ok, detail)]."""
    from sl_pt_001i.lifecycle import marketable_limit, smallest_exitable_q, floor_to
    rules, info = [], []
    r = lambda n, ok, d: rules.append((n, bool(ok), d))
    r("asset active and tradable", asset.get("status") == "active" and asset.get("tradable") is True,
      f"status {asset.get('status')} tradable {asset.get('tradable')}")
    vmin = F(str(asset.get("min_order_size")))
    r("venue min_order_size equals the adopted (D11) minimum", vmin == pol.min_order_size,
      f"venue {S(vmin)} adopted {S(pol.min_order_size)}")
    r("venue increments equal the adopted increments",
      F(str(asset.get("min_trade_increment"))) == pol.qty_increment and F(str(asset.get("price_increment"))) == pol.price_increment,
      f"qty {asset.get('min_trade_increment')} price {asset.get('price_increment')}")
    q = smallest_exitable_q(pol)
    held = floor_to(q * (1 - pol.f_res), pol.qty_increment)
    r("post-fee holding >= venue minimum (exit sellable now)", held >= vmin, f"held {S(held)} venue min {S(vmin)}")
    L = marketable_limit(quote, "BUY", pol.price_increment)
    n = q * L
    r(f"entry notional q x L >= ${S(NOTIONAL_FLOOR)} (venue $1 + 0.3% margin)", n >= NOTIONAL_FLOOR,
      f"q {S(q)} x L {S(L)} = ${float(n):.6f}")
    r("before the start cut-off (60 min before the UTC day ends)", now_utc < D15_LATEST,
      f"now {now_utc:%Y-%m-%dT%H:%M:%SZ} cut-off {D15_LATEST:%Y-%m-%dT%H:%M:%SZ}")
    floor_price = MIN_NOTIONAL / q
    info.append(f"venue refuses the BUY below L = ${float(floor_price):,.2f} (1/q); margin now {float((L / floor_price - 1) * 100):.3f}%")
    info.append(f"this probe's floor: L >= ${float(NOTIONAL_FLOOR / q):,.2f} (${S(NOTIONAL_FLOOR)}/q); re-check the smoke's limit against it")
    implied = F(round(F(1) / F(quote.ask) * 10 ** 9), 10 ** 9)
    info.append(f"1/ask on the 9-dp grid = {S(implied)}; venue minimum {S(vmin)}")
    if implied != vmin and vmin == pol.min_order_size:
        info.append("cadence: the venue minimum does NOT follow the live price (consistent with a last-daily-close basis;"
                    " INFERRED). It may change at the next 00:00 UTC.")
    else:
        info.append("cadence: INCONCLUSIVE at this price (1/ask matches the minimum on the grid, or the minimum moved).")
    info.append(f"time left in the UTC day: {UTC_DAY_END - now_utc}")
    return rules, info


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ofc010_venue_probe")
    ap.add_argument("--preflight-report", required=True)
    ap.add_argument("--adopt-policy-digest", required=True)
    ap.add_argument("--utc-day-end", required=True, help="e.g. 2026-12-04T00:00:00Z: end of the D11 report's UTC day")
    a = ap.parse_args(argv)
    global UTC_DAY_END, D15_LATEST
    UTC_DAY_END = dt.datetime.strptime(a.utc_day_end, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    D15_LATEST = UTC_DAY_END - dt.timedelta(minutes=60)
    sys.path.insert(0, os.getcwd())
    from sl_pt_001i import mode_a as MA, preflight as PRE
    from sl_pt_001i.transport import ReadOnlyTransport
    from sl_pt_001i.live_market import LiveMarket
    from urllib.parse import quote as urlq
    pol, _rep = MA.load_policy(a.preflight_report, a.adopt_policy_digest)      # digest, 24 h age, rebuild check
    key, sec = os.environ.get(PRE.ENV_KEY), os.environ.get(PRE.ENV_SECRET)
    if not key or not sec:
        raise SystemExit(f"refused: set {PRE.ENV_KEY} and {PRE.ENV_SECRET} in this process (never printed)")
    t = ReadOnlyTransport({"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec})
    resp = t.get(PRE.PAPER + "/v2/assets/" + urlq("BTC/USD", safe=""))
    if resp.cls != "OK" or not isinstance(resp.body, dict):
        print(f"STOP  asset read failed: {resp.cls}"); return 2
    asset = {k: resp.body.get(k) for k in ("symbol", "status", "tradable", "min_order_size", "min_trade_increment",
                                           "price_increment")}
    quote = LiveMarket(ReadOnlyTransport()).quote()                            # keyless; validated Q1-Q5
    now = dt.datetime.now(dt.timezone.utc)
    rules, info = evaluate(pol, asset, quote, now)
    obs = dt.datetime.strptime(_rep["observed_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    want = dt.datetime(obs.year, obs.month, obs.day, tzinfo=dt.timezone.utc) + dt.timedelta(days=1)
    rules.append(("--utc-day-end is the end of the D11 report's UTC day", UTC_DAY_END == want,
                  f"report observed {_rep['observed_utc']} day end {want:%Y-%m-%dT%H:%M:%SZ}"))
    print(f"asset {asset['symbol']}  min_order_size {asset['min_order_size']}  min_trade_increment "
          f"{asset['min_trade_increment']}  price_increment {asset['price_increment']}")
    print(f"quote bid {S(quote.bid)}  ask {S(quote.ask)}")
    for n, ok, d in rules:
        print(f"{'PASS' if ok else 'STOP'}  {n}: {d}")
    for i in info:
        print(f"INFO  {i}")
    ok = all(x[1] for x in rules)
    print("PROBE PASS" if ok else "PROBE STOP - do not run the smoke; see OFC-005 section 6")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
