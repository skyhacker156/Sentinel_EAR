"""Independently reconstruct the Run 06 policy from a sanitized Tier 2 export."""
import argparse
from datetime import datetime
from decimal import Decimal, localcontext
from fractions import Fraction as F
import hashlib
import json
from math import ceil, floor
from pathlib import Path
import re

PROFILE = {
    "minimum_profile": "OFC-014-B", "buy_cost_floor": "10.03", "exit_cost_floor": "10.03",
    "adverse_bid_fraction": "0.01", "cost_basis": "submitted limit times quantity (unverified venue assumption)",
}
STATIC = {
    "reference_capital": "3000", "freshness_s": "15", "band": "0.01", "approval_window_s": "90",
    "delta_send_s": "10", "max_entries_per_day": "6", "max_entries_per_session": "3",
    "entry_cutoff_s": "1800", "not_found_queries": "3", "not_found_span_s": "60",
    "fill_verify_attempts": "6", "f_res": "0.0025", "symbol": "BTC/USD",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value):
    return F(str(value))


def decimal(value):
    with localcontext() as context:
        context.prec = len(str(abs(value.numerator))) + len(str(value.denominator)) + 2
        return format((Decimal(value.numerator) / value.denominator).normalize(), "f")


def reconstruct(raw, manifest, filename):
    sha = hashlib.sha256(raw).hexdigest()
    require(manifest.splitlines() == [f"{sha}  {filename}"], "export manifest mismatch")
    data = json.loads(raw)
    require(data["kind"] == "RUN03_D11_TIER2" and data["source"] == "LIVE_READ_ONLY_PAPER",
            "unexpected export schema or source")
    datetime.strptime(data["observed_utc"], "%Y-%m-%dT%H:%M:%SZ")
    require(data["flat_and_no_open_orders"] is True and data["private_report_manifest_verified"] is True,
            "required founder attestations missing")
    supplied = data["policy_fields"]
    match = re.fullmatch(r"verified account equity ([0-9]+(?:\.[0-9]+)?) and asset metadata",
                         supplied["frozen_from"])
    require(match is not None, "invalid equity provenance")
    equity = F(match[1])
    asset = data["asset"]
    minimum, qty_tick, price_tick = (number(asset[key]) for key in
                                    ("min_order_size", "min_trade_increment", "price_increment"))
    require(asset["symbol"] == "BTC/USD" and min(equity, minimum, qty_tick, price_tick) > 0,
            "invalid instrument or policy inputs")
    r7 = min(F(150), equity / 20)
    r8 = min(F(300), equity / 10)
    r12 = equity * F(".9")
    r20 = min(F(15), equity * F(".03"))
    fields = dict(STATIC, **PROFILE, proposal_bid_headroom_bps="20", min_order_size=decimal(minimum),
                  qty_increment=decimal(qty_tick), price_increment=decimal(price_tick),
                  max_buy_reservation=decimal(r7), max_btc_notional=decimal(r8), equity_buy_gate=decimal(r12),
                  daily_loss_stop=decimal(r20), frozen_from=f"verified account equity {decimal(equity)} and asset metadata")
    digest = hashlib.sha256(json.dumps(fields, sort_keys=True, separators=(",", ":"),
                                       ensure_ascii=False).encode("utf-8")).hexdigest()
    require(fields == supplied and digest == data["policy_digest"], "policy fields or digest mismatch")
    bid, ask = (number(data["broker_reference"][key]) for key in ("bid", "ask"))
    require(0 < bid < ask, "invalid quote")
    buy = ceil(ask / price_tick) * price_tick
    send_floor = bid * F(".998")
    exit_limit = floor(send_floor * F(".99") / price_tick) * price_tick
    require(exit_limit > 0, "nonpositive modeled EXIT limit")
    exit_qty = ceil(max(minimum, F("10.03") / exit_limit) / qty_tick) * qty_tick
    qty = ceil(max(minimum, F("10.03") / buy, exit_qty / F(".9975")) / qty_tick) * qty_tick
    reservation = F(ceil(qty * buy * F("1.0025") * 100), 100)
    require(reservation <= r7 and qty * buy <= r8 and equity >= r12, "exposure or equity limit failed")
    holding = floor(qty * F(".9975") / qty_tick) * qty_tick
    require(holding >= exit_qty and holding * exit_limit >= F("10.03"), "modeled EXIT infeasible")
    modeled = dict(buy_limit=buy, exit_limit_floor=exit_limit, quantity=qty, reservation=reservation)
    require(data["modeled"] == {key: decimal(value) for key, value in modeled.items()},
            "modeled sizing mismatch")
    return dict(export_sha256=sha, reconstructed_policy_digest=digest, observed_utc=data["observed_utc"],
                policy_fields=fields, modeled={key: decimal(value) for key, value in modeled.items()},
                minimum_send_bid=decimal(send_floor), modeled_post_fee_sellable_btc=decimal(holding),
                modeled_exit_notional_usd=decimal(holding * exit_limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        result = reconstruct(args.export.read_bytes(), args.manifest.read_text(encoding="utf-8"), args.export.name)
    except (OSError, ValueError, TypeError, KeyError, ArithmeticError) as exc:
        raise SystemExit(f"HOLD: Stage D reconstruction failed ({exc})") from None
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
