"""Offline validation and sanitized export of an authorized Run 03 preflight report."""
import argparse
from datetime import datetime, timedelta, timezone
from decimal import Decimal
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
    return format((Decimal(value.numerator) / value.denominator).normalize(), "f")


def validate(path, now, adopted=None):
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    manifest = path.with_name("SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    require(path.name == "preflight_report.json" and manifest == [f"{digest}  preflight_report.json"],
            "private report manifest mismatch")
    report = json.loads(raw)
    require(report["source"] == "LIVE_READ_ONLY_PAPER" and report["verdict"] == "PREFLIGHT_PASS"
            and not report["failed"], "paper D11 did not pass")
    observed = datetime.strptime(report["observed_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    require(observed.date() == now.date() and timedelta(0) <= now - observed <= timedelta(hours=24),
            "report outside same UTC day")
    if adopted is not None:
        require(now.hour < 23, "fresh feasibility window or cutoff failed")
    data = report["data"]
    require(number(data["positions"]["btc_qty"]) == 0 and not data["positions"]["other_instruments"]
            and data["open_orders"] == [], "position or open order present")
    asset = data["asset"]
    require(asset["symbol"] == "BTC/USD" and asset["status"] == "active" and asset["tradable"] is True,
            "BTC/USD asset unavailable")
    equity, cash = (number(data["account"][key]) for key in ("equity", "cash"))
    minimum, quantity_tick, price_tick = (number(asset[key]) for key in
                                         ("min_order_size", "min_trade_increment", "price_increment"))
    require(min(equity, minimum, quantity_tick, price_tick) > 0 and cash >= 0, "invalid policy inputs")
    r7, r8, r12, r20 = min(F(150), equity / 20), min(F(300), equity / 10), equity * F(".9"), min(F(15), equity * F(".03"))
    fields = dict(STATIC, **PROFILE, min_order_size=decimal(minimum), qty_increment=decimal(quantity_tick),
                  price_increment=decimal(price_tick), max_buy_reservation=decimal(r7), max_btc_notional=decimal(r8),
                  equity_buy_gate=decimal(r12), daily_loss_stop=decimal(r20),
                  frozen_from=f"verified account equity {decimal(equity)} and asset metadata")
    policy = report["proposed_policy"]
    headroom_bps = policy["fields"].get("proposal_bid_headroom_bps")
    if "proposal_bid_headroom_bps" in policy["fields"]:
        require(type(headroom_bps) is int and headroom_bps in (5, 10, 20), "invalid bid headroom")
        fields["proposal_bid_headroom_bps"] = str(headroom_bps)
    headroom = F(headroom_bps or 0, 10_000)
    canon = json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    policy_digest = hashlib.sha256(canon.encode()).hexdigest()
    require({k: str(v) for k, v in policy["fields"].items()} == fields and policy["digest"] == policy_digest,
            "rebuilt policy or digest mismatch")
    require(adopted is None or adopted == policy_digest, "fresh report differs from signed D2 digest")
    checks = {row["check"]: row for row in report["checks"]}
    require(len(checks) == len(report["checks"]) == 14 and all(c["result"] == "PASS" for c in checks.values()),
            "required D11 checks did not pass")
    quote = checks["keyless BTC/USD latest quote"]["detail"]
    bid, ask, age = (number(quote[k]) for k in ("bid", "ask", "age_s"))
    require(0 < bid < ask and -2 <= age <= 15, "quote invalid at collection")
    if adopted is not None:
        require(F((now - observed).total_seconds()) + max(F(0), age) <= 15, "report too old for final feasibility check")
    buy_limit = ceil(ask / price_tick) * price_tick
    exit_limit = floor(bid * (1 - headroom) * F(".99") / price_tick) * price_tick
    require(exit_limit > 0, "stressed EXIT limit is not positive")
    exit_qty = ceil(max(minimum, F("10.03") / exit_limit) / quantity_tick) * quantity_tick
    qty = ceil(max(minimum, F("10.03") / buy_limit, exit_qty / F(".9975")) / quantity_tick) * quantity_tick
    reservation = F(ceil(qty * buy_limit * F("1.0025") * 100), 100)
    require(qty * buy_limit <= r8 and reservation <= min(cash, r7) and equity >= r12,
            "quantity cannot fit exposure, cash or equity guards")
    require(qty == number(policy["mode_a_q_btc"]) and reservation == number(policy["mode_a_reservation_usd_at_ask"]),
            "preflight sizing mismatch")
    return {"kind": "RUN03_D11_TIER2", "policy_digest": policy_digest, "policy_fields": fields,
            "observed_utc": report["observed_utc"], "source": "LIVE_READ_ONLY_PAPER",
            "asset": {"symbol": "BTC/USD", "min_order_size": decimal(minimum),
                      "min_trade_increment": decimal(quantity_tick), "price_increment": decimal(price_tick)},
            "broker_reference": {"bid": decimal(bid), "ask": decimal(ask)},
            "modeled": {"buy_limit": decimal(buy_limit), "exit_limit_floor": decimal(exit_limit),
                        "quantity": decimal(qty), "reservation": decimal(reservation)},
            "flat_and_no_open_orders": True, "private_report_manifest_verified": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", type=Path, help="new folder; explicitly approves publishing model fields including equity")
    mode.add_argument("--adopted-digest", help="check fresh report against signed D2, without writing files")
    args = parser.parse_args()
    try:
        require(args.adopted_digest is None or re.fullmatch("[a-f0-9]{64}", args.adopted_digest), "invalid adopted digest")
        result = validate(args.report, datetime.now(timezone.utc), args.adopted_digest)
        if args.export is not None:
            args.export.mkdir()
            raw = (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()
            name = "RUN03_D11_TIER2.json"
            (args.export / name).write_bytes(raw)
            (args.export / "SHA256SUMS_RUN03_D11.txt").write_bytes(
                f"{hashlib.sha256(raw).hexdigest()}  {name}\n".encode())
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError):
        raise SystemExit("STOP: Run 03 report integrity, profile, eligibility or output check failed") from None
    print("RUN03 STAGE D EXPORT PASS" if args.export is not None else "RUN03 FEASIBILITY PASS")
    print(result["policy_digest"])


if __name__ == "__main__":
    main()
