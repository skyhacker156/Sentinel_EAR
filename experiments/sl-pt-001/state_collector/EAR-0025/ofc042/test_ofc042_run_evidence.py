"""Minimal synthetic fixtures. No Sentinel imports or network."""
import json
from pathlib import Path
import tempfile
import unittest

from ofc042_run_evidence import analyze, canonical, classifications, leg, sha


def event(kind, **body):
    return {"type": kind, "body": body}


P = dict(proposal_id="proposal", side="BUY", created_ns="2000000000", bar_t_ns="0",
         quote={"bid": "100", "ask": "101", "t_ns": "1000000000"}, q="1", L="101")


class Evidence(unittest.TestCase):
    def test_refusal_artifact_integrity_and_exact_metrics(self):
        fields = {"proposal_bid_headroom_bps": 20}
        digest = sha(canonical({"proposal_bid_headroom_bps": "20"}))
        rows = [event("ENGINE_START", policy_digest=digest), event("PROPOSAL", **P),
                event("AUTHORIZATION", proposal_id="proposal", approved_ns="3500000000", deadline_ns="90000000000"),
                event("AUTHORIZATION_KILLED", proposal_id="proposal", failures=["adverse bid movement"],
                      refreshed_quote={"bid": "99.7", "ask": "100", "t_ns": "4000000000"}, checked_ns="4000000000")]
        prev = "0" * 64
        for i, row in enumerate(rows):
            row.update(seq=i, prev=prev)
            prev = row["hash"] = sha(canonical(row))
        with tempfile.TemporaryDirectory() as directory:
            run = Path(directory)
            report = run / "preflight_report.json"
            report.write_bytes(json.dumps({"proposed_policy": {"fields": fields, "digest": digest}}).encode())
            result = {"milestone": "NO_ENTRY", "policy_digest": digest,
                      "preflight_report_sha256": sha(report.read_bytes()), "filled_buy_btc": "0",
                      "filled_exit_btc": "0", "closure": {"exposure_state": "FLAT", "ambiguous": []},
                      "journal_types": [r["type"] for r in rows], "journal_verified": True}
            raw = {"run_result.json": json.dumps(result).encode(), "run_terminal.txt": b"synthetic",
                   "journal_snapshot.jsonl": b"\n".join(map(canonical, rows)) + b"\n"}
            for name, value in raw.items():
                (run / name).write_bytes(value)
            (run / "SHA256SUMS.txt").write_text("".join(f"{sha(value)}  {name}\n" for name, value in raw.items()),
                                               encoding="utf-8")
            analysis = analyze(run, report, run)
            detail = analysis["legs"][0]
            self.assertEqual(analysis["analytical_classifications"], ["NO_ENTRY — pre-send refusal"])
            self.assertEqual(detail["proposal_to_approval_ms"], "1500")
            self.assertEqual(detail["observed_bid_deterioration_bps"], "30")
            self.assertEqual(detail["remaining_headroom_bps"], "-10")
            self.assertEqual(detail["refreshed_quote_age_at_check_ms"], "0")
            self.assertIsNone(detail["costs"]["observed_filled_notional_usd"])
            self.assertIsNone(detail["approval_to_actual_send_ms"])
            self.assertEqual(analysis["delta_send_intents"], 0)
            self.assertEqual(analysis["locks"]["authority"], "absent_at_inspection")
            (run / "authority.lock").touch()
            self.assertEqual(analyze(run, report, run)["locks"]["authority"], "present_at_inspection")
            (run / "run_terminal.txt").write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256 mismatch"):
                analyze(run, report)

    def test_partial_fill_costs_keep_missing_fee_and_send_unknown(self):
        rows = [event("AUTHORIZATION", proposal_id="proposal", approved_ns="3000000000"),
                event("SEND_INTENT", proposal_id="proposal", coid="c", t_intent_ns="3500000000", request={}),
                event("ORDER_ACK", coid="c", status="accepted"),
                event("FILL", coid="c", qty="0.5", price="101", fee_usd="0"),
                event("TERMINAL", coid="c", filled_qty="0.5", outcome="PARTIAL")]
        detail = leg(P, rows, {})
        self.assertEqual(detail["approval_to_send_intent_ms"], "500")
        self.assertEqual(detail["costs"]["observed_filled_notional_usd"], "101/2")
        self.assertEqual(detail["costs"]["observed_vwap_usd"], "101")
        self.assertEqual(detail["costs"]["recorded_fee_usd"], "0")
        self.assertIsNone(detail["costs"]["recorded_fee_btc"])
        self.assertIsNone(detail["observed_bid_deterioration_bps"])
        self.assertIsNone(detail["actual_send_utc"])

    def test_analytical_labels_and_normative_results(self):
        done = {"exposure_state": "FLAT", "operationally_closed": "yes", "reconciliation_failures": [],
                "ambiguity": [], "accounting_final": "no"}
        closed = dict(milestone="ROUND_TRIP_COMPLETED", filled_buy_btc="1", filled_exit_btc="1", closure=done)
        self.assertEqual(classifications(closed, [], []),
                         ["ROUND_TRIP — operationally closed", "ROUND_TRIP — accounting finality pending"])
        self.assertEqual(closed["milestone"], "ROUND_TRIP_COMPLETED")
        opened = dict(closed, milestone="ROUND_TRIP_INCOMPLETE", filled_exit_btc="0",
                      closure=dict(done, exposure_state="SELLABLE", operationally_closed="no"))
        self.assertEqual(classifications(opened, [], []), ["ENTRY — unresolved EXIT"])
        part = {"terminal": {"filled_qty": "0.5"}, "costs": {"proposal_qty_btc": "1"}}
        self.assertEqual(classifications(opened, [], [part]), ["PARTIAL_FILL — residual incident"])
        self.assertEqual(classifications(opened, [event("SEND_INTENT", coid="c")], []),
                         ["AMBIGUOUS — unresolved state"])
        no_entry = dict(closed, milestone="NO_ENTRY", filled_buy_btc="0", filled_exit_btc="0")
        self.assertEqual(classifications(no_entry, [event("SEND_INTENT", coid="c"), event("REJECTED", coid="c")],
                                         [{"rejection": {"http": 403}}]), ["NO_ENTRY — venue rejection"])
        self.assertEqual(classifications(no_entry, [], []), [])


if __name__ == "__main__":
    unittest.main()
