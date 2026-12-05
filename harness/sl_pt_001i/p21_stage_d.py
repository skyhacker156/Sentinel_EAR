"""P2.1 synthetic Tier 2 export and independent offline reconstruction."""
import argparse
from fractions import Fraction as F
import json
from math import ceil, floor
from pathlib import Path

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from .journal import Journal
from .p21_evidence import audit, require

FILENAME = "P21_D11_TIER2.json"
MANIFEST = "SHA256SUMS_P21_D11.txt"
KIND = "P21_D11_TIER2_FIXTURE_V1"
DECISION_FIELDS = ("stage", "side", "q", "L", "R", "quote", "bar_t_ns", "created_ns",
                   "policy_digest", "observation_digest", "account_cash", "account_equity")
OBS_FIELDS = ("schema", "source", "endpoint", "fields", "raw_sha256", "received_utc_ns", "journal_seq")
ASSET_FIELDS = {"symbol", "class", "status", "tradable", "fractionable", "min_order_size",
                "min_trade_increment", "price_increment"}

# Deliberately independent of freeze(), the policy dataclasses and order sizing.
FIXED = {
    "schema": "OFC-102-P2.1", "entry_minimum_upper": "0.00005",
    "metadata_age_s": "15", "metadata_timeout_s": "4", "exit_excursion": "yes",
    "strict_exit_grid_steps": "1", "lower_predicate": "positive",
    "entry_inventory": "reconciled_exact_zero", "proposal_bid_headroom_bps": "20",
    "adverse_bid_fraction": "0.01", "f_res": "0.0025", "buy_cost_floor": "10.03",
    "exit_cost_floor": "10.03", "minimum_profile": "OFC-014-B",
    "cost_basis": "submitted limit times quantity (unverified venue assumption)",
    "reference_capital": "3000", "freshness_s": "15", "band": "0.01",
    "approval_window_s": "90", "delta_send_s": "10", "max_entries_per_day": "6",
    "max_entries_per_session": "3", "entry_cutoff_s": "1800", "not_found_queries": "3",
    "not_found_span_s": "60", "fill_verify_attempts": "6", "symbol": "BTC/USD",
}


def export_stage_d(journal, raw_assets, out):
    audit(journal, raw_assets)
    preflights = [r["body"] for r in journal.of_type("P21_FEASIBILITY") if r["body"]["stage"] == "D11R"]
    require(len(preflights) == 1, "expected one synthetic D11R feasibility record")
    d = preflights[0]
    policies = [r["body"]["policy"] for r in journal.of_type("P21_POLICY")
                if r["body"]["policy_digest"] == d["policy_digest"]]
    inputs = [r["body"]["observation"] for r in journal.of_type("P21_METADATA")
              if r["body"]["observation_digest"] == d["observation_digest"]]
    require(len(policies) == len(inputs) == 1, "Tier 2 policy or observation not unique")
    # Use a public projection digest. The private observation binds fixture identity.
    public = {k: inputs[0][k] for k in OBS_FIELDS}
    payload = {"kind": KIND, "policy": policies[0], "decision": {k: d[k] for k in DECISION_FIELDS},
               "observation": public, "public_observation_digest": sha256_hex(jcs_bytes(public))}
    raw = jcs_bytes(payload) + b"\n"
    manifest = f"{sha256_hex(raw)}  {FILENAME}\n"
    verify_stage_d(raw, manifest)
    out.mkdir()
    (out / FILENAME).write_bytes(raw)
    (out / MANIFEST).write_text(manifest, encoding="ascii")
    return out / FILENAME


def verify_stage_d(raw, manifest):
    require(manifest == f"{sha256_hex(raw)}  {FILENAME}\n", "Tier 2 manifest mismatch")
    x = json.loads(raw)
    require(set(x) == {"kind", "policy", "decision", "observation", "public_observation_digest"}
            and x["kind"] == KIND and raw == jcs_bytes(x) + b"\n", "wrong Tier 2 format")
    p, d, o = x["policy"], x["decision"], x["observation"]
    require(set(o) == set(OBS_FIELDS) and set(d) == set(DECISION_FIELDS)
            and set(o["fields"]) == ASSET_FIELDS, "unexpected Tier 2 field")
    require(sha256_hex(jcs_bytes(o)) == x["public_observation_digest"]
            and sha256_hex(jcs_bytes(p)) == d["policy_digest"], "Tier 2 hash mismatch")
    for digest in (o["raw_sha256"], d["observation_digest"]):
        require(isinstance(digest, str) and len(digest) == 64
                and all(c in "0123456789abcdef" for c in digest), "invalid private hash reference")
    require(o["source"] == "STUB_BROKER" and o["schema"] == "OFC-102-P2.1/asset"
            and o["endpoint"] == "/v2/assets/BTC%2FUSD" and d["stage"] == "D11R"
            and d["side"] == "BUY", "wrong source or stage")
    a = o["fields"]
    require(all(a[k] == v for k, v in {"symbol": "BTC/USD", "class": "crypto", "status": "active",
                "tradable": "yes", "fractionable": "yes"}.items()), "asset eligibility mismatch")
    eq, cash = F(d["account_equity"]), F(d["account_cash"])
    require(eq > 0 and cash >= 0, "unusable account values")
    eq_text = p["frozen_from"].removeprefix("verified account equity ").removesuffix(" and asset metadata")
    require(F(eq_text) == eq and p["frozen_from"] == f"verified account equity {eq_text} and asset metadata",
            "frozen equity mismatch")
    derived = {"max_buy_reservation": min(F(150), eq / 20), "max_btc_notional": min(F(300), eq / 10),
               "equity_buy_gate": eq * F(".9"), "daily_loss_stop": min(F(15), eq * F(".03")),
               "qty_increment": F(a["min_trade_increment"]), "price_increment": F(a["price_increment"])}
    require(set(p) == {*FIXED, *derived, "frozen_from"} and all(p[k] == v for k, v in FIXED.items())
            and all(F(p[k]) == v for k, v in derived.items()), "canonical policy field mismatch")
    cap, dq, dp = F(p["entry_minimum_upper"]), derived["qty_increment"], derived["price_increment"]
    require(dq > 0 and dp > 0 and 0 < F(a["min_order_size"]) <= cap, "asset grid or envelope mismatch")
    now, qtime, receipt = int(d["created_ns"]), int(d["quote"]["t_ns"]), int(o["received_utc_ns"])
    require(0 <= now - receipt <= int(p["metadata_age_s"]) * 10**9
            and 0 <= now - qtime <= int(p["freshness_s"]) * 10**9, "Tier 2 freshness mismatch")
    bid, ask = F(d["quote"]["bid"]), F(d["quote"]["ask"])
    require(0 < bid < ask, "bad quote")
    buy = ceil(ask / dp) * dp
    stress = floor(bid * F(".998") * F(".99") / dp) * dp
    require(stress > 0, "invalid stress price")
    need = max((floor(cap / dq) + 1) * dq, ceil(F("10.03") / stress / dq) * dq)
    q = ceil(max(cap, F("10.03") / buy, need / F(".9975")) / dq) * dq
    reserve = F(ceil(q * buy * F("1.0025") * 100), 100)
    require((q, buy, reserve) == tuple(F(d[k]) for k in ("q", "L", "R")), "exact sizing mismatch")
    require(reserve <= min(cash, derived["max_buy_reservation"]) and eq >= derived["equity_buy_gate"]
            and q * buy <= derived["max_btc_notional"], "risk cap mismatch")
    return {"policy_digest": d["policy_digest"], "public_observation_digest": x["public_observation_digest"],
            "quantity": d["q"], "limit": d["L"], "reservation": d["R"]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="command", required=True)
    writer = commands.add_parser("export")
    writer.add_argument("journal", type=Path)
    writer.add_argument("raw_assets", type=Path)
    writer.add_argument("output", type=Path)
    reader = commands.add_parser("verify")
    reader.add_argument("folder", type=Path)
    a = p.parse_args()
    if a.command == "export":
        from .p21_evidence import load_raw_assets
        journal = Journal(str(a.journal))
        print(export_stage_d(journal, load_raw_assets(journal, a.raw_assets), a.output))
    else:
        print(json.dumps(verify_stage_d((a.folder / FILENAME).read_bytes(),
                                        (a.folder / MANIFEST).read_text(encoding="ascii")), sort_keys=True))


if __name__ == "__main__":
    main()
