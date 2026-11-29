"""Strike I-5 §5: the economic lens on a scan. Offline arithmetic on a recorded scan_report.json; no network.

For a long round trip bought at the ASK and sold at the BID, both as taker with fee rate f on each leg, the exit
bid B' needed for a net result of T dollars on a notional N is
    B' = A (N + T) / (N (1 - f)^2)            (exact; the buy fee is taken in the asset, the sell fee in USD)
so the required favourable move of the bid from the scan bid B is  r = B'/B - 1 = (A/B)(1 + T/N)/(1 - f)^2 - 1.
This assumes the spread at exit equals the spread at entry, no slippage beyond the touch, no partial fills, and the
published tier-1 taker fee (25 bps per leg) [OBS docs]. It ignores minimum-size and increment rounding.

Volatility is shown for scale only: observed volatility is NOT expected favourable movement, and a qualified scanner
candidate does NOT establish positive expectancy. Nothing here is a forecast.
"""
import argparse, json
from fractions import Fraction

FEE = Fraction(25, 10000)
TARGETS = (0, 1, 2, 3)                      # break-even, $1, $2, $3 net
SIZES = {f"scenario_{n}": Fraction(n) for n in (25, 50, 100, 150, 300, 500, 1000, 3000)}   # research scenarios only


def required_move(spread_bps, notional, target, fee=FEE):
    """r = (A/B)(1 + T/N)/(1 - f)^2 - 1, with A/B = (1 + s/2)/(1 - s/2) for the scan's relative spread s."""
    sp = Fraction(str(spread_bps)) / 10000
    ratio = (1 + sp / 2) / (1 - sp / 2)
    N, T = Fraction(notional), Fraction(target)
    return ratio * (1 + T / N) / (1 - fee) ** 2 - 1


def _bps(x):
    return round(float(x) * 10000, 1)


def analyse(scan_report, preflight_report=None, symbols=None):
    sc = scan_report["scan"]
    sizes = dict(SIZES)
    note_actual = "no pre-flight report supplied: actual paper limits not shown"
    if preflight_report:
        pp = (preflight_report.get("proposed_policy") or {}).get("fields", {})
        if pp.get("max_buy_reservation"):
            sizes["actual_paper_R7_" + pp["max_buy_reservation"]] = Fraction(pp["max_buy_reservation"])
            note_actual = (f"actual paper account (pre-flight): cash {preflight_report['data']['account'].get('cash')}, "
                           f"proposed R7 {pp['max_buy_reservation']} (PROPOSED until D2 adoption)")
    rows = []
    pop = {m["symbol"]: m for m in sc["population"]}
    chosen = symbols or [c["symbol"] for c in sc["shortlist"]] or \
        sorted((m for m in sc["population"] if m.get("metrics")), key=lambda m: m["metrics"]["cost_burden"])[:5]
    chosen = [c if isinstance(c, str) else c["symbol"] for c in chosen]
    for sym in chosen:
        m = pop[sym]; x = m.get("metrics") or {}
        if not x or x.get("spread_bps") is None:
            rows.append({"symbol": sym, "status": m["status"], "analysis": "NO_VALID_QUOTE"}); continue
        req = {name: {str(t): _bps(required_move(x["spread_bps"], n, t)) for t in TARGETS} for name, n in sizes.items()}
        rows.append({"symbol": sym, "status": m["status"], "rank": m.get("rank"), "spread_bps": x.get("spread_bps"),
                     "cost_bps_roundtrip_scan": x.get("cost_bps_roundtrip"), "rv30_bps_for_scale_only": x.get("rv30_bps"),
                     "required_bid_move_bps": req})
    return {"kind": "ECONOMIC_LENS", "fee_per_leg": str(FEE), "selection": "shortlist" if not symbols and sc["shortlist"]
            else ("requested" if symbols else "no shortlist: 5 lowest cost-burden valid members, for scale"), "targets_usd": list(TARGETS),
            "sizes_usd": {k: str(v) for k, v in sizes.items()}, "actual_limits": note_actual, "rows": rows,
            "caveats": ["required move = favourable change of the bid from the scan bid; spread assumed unchanged",
                        "volatility is not expected favourable movement",
                        "a qualified candidate does not establish positive expectancy",
                        "minimum order size and increments ignored for hypothetical sizes",
                        "research reference capital ($3,000) is not the paper account balance or the adopted limits"]}


def render(a):
    out = [f"ECONOMIC LENS  (taker {float(Fraction(a['fee_per_leg'])) * 1e4:.0f} bps/leg; {a['actual_limits']})"]
    for r in a["rows"]:
        if "required_bid_move_bps" not in r:
            out.append(f"  {r['symbol']:<10} {r['status']:<14} {r['analysis']}"); continue
        out.append(f"  {r['symbol']:<10} {r['status']:<9} spread {r['spread_bps']:.1f} bp  rv30 {r['rv30_bps_for_scale_only']:.1f} bp (scale only)")
        for name, req in r["required_bid_move_bps"].items():
            out.append(f"      {name:<28} " + "  ".join(f"${t}: {req[str(t)]:>7.1f} bp" for t in a["targets_usd"]))
    out += ["  caveats: " + c for c in a["caveats"]]
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sl_pt_001i.economics")
    ap.add_argument("--scan-report", required=True)
    ap.add_argument("--preflight-report")
    ap.add_argument("--symbols", nargs="*")
    ap.add_argument("--out", help="optional JSON output path (outside the repository)")
    args = ap.parse_args(argv)
    with open(args.scan_report, encoding="utf-8") as f:
        rep = json.load(f)
    pre = None
    if args.preflight_report:
        with open(args.preflight_report, encoding="utf-8") as f:
            pre = json.load(f)
    a = analyse(rep, pre, args.symbols)
    print(render(a))
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(a, f, indent=2, sort_keys=True)
        print(f"written: {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
