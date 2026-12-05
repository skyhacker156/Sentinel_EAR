"""FD-102 acceptance fixtures. No credential or network entry points."""
from dataclasses import replace
from fractions import Fraction
import json
import unittest

from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import GovernanceRefusal, NS
from sl_pt_001i.p21 import ASSET_FLAGS, CAP, OfflineEnvelopeEngine, freeze
from helpers import make

ASSET = dict(ASSET_FLAGS, min_order_size="0.000022733",
             min_trade_increment="0.000000001", price_increment="0.000000001")


def raw(**changes):
    return json.dumps(dict(ASSET, **changes), sort_keys=True).encode()


class P21(unittest.TestCase):
    def setUp(self):
        old, self.venue, self.clock, self.market, _ = make()
        self.samples = []
        self.same = raw()
        self.deadlines = []

        def fetch(deadline):
            self.deadlines.append(deadline)
            item = self.samples.pop(0) if self.samples else self.same
            if callable(item):
                return item()
            return item

        self.engine = OfflineEnvelopeEngine(Ledger(Fraction(0)), old.journal, self.venue,
                                            freeze("3000", "3000", self.same), self.market,
                                            fetch=fetch, monotonic=self.clock, binding="a" * 64)
        self.engine.resume_authority()

    def test_closure_freshness_boundaries_with_advancing_clocks(self):
        from itertools import count
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

        for boundary in ("quote", "metadata"):
            for offset in (-1, 0, 1):
                with self.subTest(boundary=boundary, offset=offset), TemporaryDirectory() as temp:
                    fixture = P21()
                    fixture.setUp()
                    engine = fixture.engine
                    engine.check_feasibility("D11R", "3000", "3000")
                    original = engine.closure

                    def closure():
                        obs = engine.latest_observation
                        utc = int(obs["received_utc_ns"])
                        mono = int(obs["received_mono_ns"])
                        if boundary == "quote":
                            utc = engine.classification_quote.t_ns + engine.policy.freshness_s * NS + offset
                        else:
                            mono += engine.policy.metadata_age_s * NS + offset
                        engine.clock = count(utc).__next__
                        engine.monotonic = count(mono).__next__
                        return original()

                    engine.closure = closure
                    outcome = engine.run(lambda p: p.approval_token if p.side == "BUY" else "NO")
                    folder = Path(temp) / "bundle"
                    write_fixture_bundle(engine, outcome, folder)
                    self.assertEqual(verify_fixture_bundle(folder)["disposition"], "ROUND_TRIP_INCOMPLETE")
                    expected = "ELIGIBLE_RESIDUAL" if offset <= 0 else (
                        "QUOTE_UNRESOLVED" if boundary == "quote" else "METADATA_UNRESOLVED")
                    self.assertEqual(engine.journal.of_type("P21_RESIDUAL")[-1]["body"]["state"], expected)

    def posts(self):
        return [x for x in self.venue.calls if x[0] == "submit"]

    def buy(self):
        p = self.engine._proposal("BUY")
        self.engine.record_proposal(p)
        return p, self.engine.approve(p, p.approval_token)

    def test_separate_hashes_and_exact_fields_in_feasibility(self):
        first = self.engine.check_feasibility("D11R", "3000", "3000")
        self.same = raw(min_order_size="0.000022737")
        second = self.engine.check_feasibility("STEP_F", "3000", "3000")
        self.assertEqual(first.policy_digest, second.policy_digest)
        self.assertEqual(first.q, second.q)
        observations = self.engine.journal.of_type("P21_METADATA")
        self.assertNotEqual(observations[0]["body"]["observation_digest"],
                            observations[1]["body"]["observation_digest"])
        with self.assertRaisesRegex(GovernanceRefusal, "exact adopted"):
            self.engine.check_feasibility("PRE_START", "3000", "3001")

    def test_venue_acceptable_buy_above_governance_bound_zero_post(self):
        p, a = self.buy()
        self.assertGreater(p.q, Fraction("0.000060"))
        self.same = raw(min_order_size="0.000060")
        with self.assertRaisesRegex(GovernanceRefusal, "outside founder"):
            self.engine.execute(p, a, self.market.quote)
        self.assertFalse(self.posts())
        self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))

    def test_upper_edge_and_positive_only_lower(self):
        for value in ("0.000050", "0.000000001"):
            self.same = raw(min_order_size=value)
            self.engine._proposal("BUY")
        for value in ("0", "-1", "0.000050001"):
            self.same = raw(min_order_size=value)
            with self.assertRaises(GovernanceRefusal):
                self.engine._proposal("BUY")

    def test_manual_exit_excursion_and_exact_reconciliation(self):
        self.samples = [raw(), raw(), raw(min_order_size="0.000060"), raw(min_order_size="0.000060")]
        shown = []

        def approval(p):
            shown.append(p.side)
            return p.approval_token

        result = self.engine.run(approval)
        self.assertEqual(shown, ["BUY", "EXIT"])
        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED")
        intents = self.engine.journal.of_type("SEND_INTENT")
        self.assertEqual([row["body"]["metadata_excursion"] for row in intents], ["no", "yes"])
        self.assertEqual(len(self.posts()), 2)
        self.assertEqual(self.engine.ledger.held_btc, 0)

    def test_metadata_request_budget_clipped_and_late_response_discarded(self):
        p, a = self.buy()
        self.clock.t = a.deadline_ns - NS

        def late():
            self.clock.sleep(1)
            return raw()

        self.same = raw()
        self.samples = [late]
        with self.assertRaisesRegex(GovernanceRefusal, "missed deadline"):
            self.engine.execute(p, a, self.market.quote)
        self.assertEqual(self.deadlines[-1], a.deadline_ns)
        self.assertFalse(self.posts())

    def test_change_increment_and_metadata_timeout_zero_post(self):
        for fault in (raw(price_increment="0.01"), lambda: (_ for _ in ()).throw(TimeoutError("fixture timeout"))):
            with self.subTest(fault=fault):
                p, a = self.buy()
                self.samples = [fault]
                with self.assertRaises(GovernanceRefusal):
                    self.engine.execute(p, a, self.market.quote)
                self.assertFalse(self.posts())
                self.setUp()

    def test_stale_metadata_before_intent_independent_of_quote(self):
        p, a = self.buy()
        quote = self.market.quote

        def delayed_refresh():
            self.clock.sleep(16)
            return quote()

        with self.assertRaisesRegex(GovernanceRefusal, "metadata stale"):
            self.engine.execute(p, a, delayed_refresh)
        self.assertFalse(self.posts())
        self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))

    def test_quote_stale_even_with_fresh_metadata(self):
        p, a = self.buy()
        with self.assertRaisesRegex(GovernanceRefusal, "quote stale"):
            self.engine.execute(p, a, lambda: replace(self.market.quote(), t_ns=self.clock() - 16 * NS))
        self.assertFalse(self.posts())

    def test_clock_aging_at_wire_keeps_consumed_not_sent(self):
        p, a = self.buy()
        submit = self.venue.submit_order

        def delayed(body, send_gate):
            self.clock.sleep(16)
            return submit(body, send_gate)

        self.venue.submit_order = delayed
        self.engine.execute(p, a, self.market.quote)
        self.assertFalse(self.posts())
        self.assertEqual(len(self.engine.journal.of_type("SEND_INTENT")), 1)
        self.assertEqual(len(self.engine.journal.of_type("NOT_SENT")), 1)
        self.assertFalse(self.engine.ambiguous)

    def test_partial_residual_never_flat_or_topup(self):
        self.venue.default = ("partial", Fraction(1, 100))
        result = self.engine.run(lambda p: p.approval_token)
        self.assertGreater(self.engine.ledger.held_btc, 0)
        self.assertEqual(result["closure"]["operationally_closed"], "no")
        self.assertIn(result["closure"]["p21_residual_state"], ("BELOW_QUANTITY_FLOOR", "METADATA_UNRESOLVED"))
        self.assertEqual(len(self.posts()), 1)
        with self.assertRaisesRegex(GovernanceRefusal, "flat"):
            self.engine.run(lambda p: p.approval_token)

    def test_exact_adopted_parameters(self):
        self.assertEqual(self.engine.policy.min_order_size, CAP)
        self.assertEqual(self.engine.policy.modeled_quantity_floor, CAP + Fraction("0.000000001"))
        self.assertEqual(self.engine.policy.metadata_timeout_s, 4)
        self.assertEqual(self.engine.policy.metadata_age_s, 15)

    def test_offline_auditor_rebuilds_policy_observations_and_intents(self):
        from sl_pt_001i.p21_evidence import audit

        self.engine.check_feasibility("D11R", "3000", "3000")
        self.engine.run(lambda p: p.approval_token)
        report = audit(self.engine.journal, self.engine.raw_assets)
        self.assertEqual(report, {"feasibility_records": 1, "session_intents": 2,
                                  "unresolved_gate_observations": 0})
        corrupt = {k: b"{}" for k in self.engine.raw_assets}
        with self.assertRaisesRegex(ValueError, "raw metadata hash"):
            audit(self.engine.journal, corrupt)

    def test_changed_bar_still_refuses_with_current_metadata(self):
        p, a = self.buy()
        self.market.bar += 60 * NS
        with self.assertRaisesRegex(GovernanceRefusal, "R21"):
            self.engine.execute(p, a, self.market.quote)
        self.assertFalse(self.posts())

    def test_auditor_reports_missing_wire_gate_as_unresolved(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from sl_pt_001i.journal import Journal
        from sl_pt_001i.p21_evidence import audit

        self.engine.run(lambda p: p.approval_token)
        with TemporaryDirectory() as d:
            partial = Journal(str(Path(d) / "journal.jsonl"))
            # Simulate lost tail immediately after the durable debit.
            for row in self.engine.journal.records:
                partial.append(row["type"], row["body"])
                if row["type"] == "SEND_INTENT":
                    break
            result = audit(partial, self.engine.raw_assets)
        self.assertEqual(result["unresolved_gate_observations"], 1)

    def test_monotonic_approval_budget_survives_fixed_wall_clock(self):
        p, a = self.buy()
        self.clock.t = a.deadline_ns - NS
        tick = [self.clock()]
        self.engine.monotonic = lambda: tick[0]
        submit = self.venue.submit_order

        def delayed(body, send_gate):
            tick[0] += 2 * NS
            return submit(body, send_gate)

        self.venue.submit_order = delayed
        self.engine.execute(p, a, self.market.quote)
        self.assertFalse(self.posts())
        gate = self.engine.journal.of_type("METADATA_TRANSPORT_GATE")[0]["body"]
        self.assertIn("monotonic authorization deadline elapsed", gate["failures"])

    def test_fee_residual_remains_subgrid_after_metadata_expires(self):
        self.venue.fee_rate = Fraction("0.0025")
        self.venue.fee_in_btc = True
        result = self.engine.run(lambda p: p.approval_token)
        self.assertEqual(result["milestone"], "ROUND_TRIP_EXECUTED_RESIDUAL_DUST")
        self.assertTrue(0 < self.engine.ledger.held_btc < self.engine.policy.qty_increment)
        posts = list(self.posts())
        self.clock.sleep(20)
        closure = self.engine.closure()
        self.assertEqual(closure["p21_residual_state"], "BELOW_QUANTITY_FLOOR")
        self.assertEqual(closure["operationally_closed"], "no")
        self.assertEqual(closure["entries_permitted"], "no")
        self.assertEqual(closure["position_state"], "DUST")
        self.assertFalse(self.engine.exit_candidate())
        self.assertEqual(self.posts(), posts)

    def test_unreconciled_subgrid_never_classified_as_dust(self):
        self.venue.fee_rate = Fraction("0.0025")
        self.venue.fee_in_btc = True
        self.engine.run(lambda p: p.approval_token)
        self.venue.btc += self.engine.policy.qty_increment
        self.clock.sleep(20)
        closure = self.engine.closure()
        self.assertTrue(closure["reconciliation_failures"])
        self.assertEqual(closure["p21_residual_state"], "INVENTORY_UNRESOLVED")
        self.assertEqual(closure["position_state"], "UNRESOLVED")

    def test_grid_sized_residual_still_requires_current_metadata(self):
        self.venue.default = ("partial", Fraction(1, 100))
        result = self.engine.run(lambda p: p.approval_token)
        self.assertEqual(len(self.posts()), 1)
        self.assertGreaterEqual(self.engine.ledger.held_btc, self.engine.policy.qty_increment)
        self.clock.sleep(20)
        self.assertEqual(self.engine.closure()["p21_residual_state"], "METADATA_UNRESOLVED")

    def test_auditor_rejects_rechained_false_subgrid_proof(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from sl_pt_001i.journal import Journal
        from sl_pt_001i.p21_evidence import audit

        self.venue.fee_rate = Fraction("0.0025")
        self.venue.fee_in_btc = True
        self.engine.run(lambda p: p.approval_token)
        self.clock.sleep(20)
        self.engine.closure()
        audit(self.engine.journal, self.engine.raw_assets)
        with TemporaryDirectory() as d:
            forged = Journal(str(Path(d) / "journal.jsonl"))
            for row in self.engine.journal.records:
                body = dict(row["body"])
                if row["type"] == "P21_RESIDUAL":
                    self.assertIn("grid_observation_digest", body)
                    body["quantity_increment"] = "0.001"
                forged.append(row["type"], body)
            with self.assertRaisesRegex(ValueError, "sub-grid residual proof"):
                audit(forged, self.engine.raw_assets)

    def test_persisted_stage_d_and_fee_residual_round_trip(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle
        from sl_pt_001i.p21_stage_d import FILENAME, MANIFEST, export_stage_d, verify_stage_d

        self.engine.check_feasibility("D11R", "3000", "3000")
        self.venue.fee_rate = Fraction("0.0025")
        self.venue.fee_in_btc = True
        outcome = self.engine.run(lambda p: p.approval_token)
        with TemporaryDirectory() as temp:
            stage, closure = Path(temp) / "stage", Path(temp) / "closure"
            export_stage_d(self.engine.journal, self.engine.raw_assets, stage)
            data = (stage / FILENAME).read_bytes()
            manifest = (stage / MANIFEST).read_text()
            self.assertNotIn(b"fixture_binding", data)
            self.assertEqual(verify_stage_d(data, manifest)["policy_digest"], self.engine.policy.digest())
            with self.assertRaisesRegex(ValueError, "manifest"):
                verify_stage_d(data + b"\n", manifest)

            write_fixture_bundle(self.engine, outcome, closure)
            result = verify_fixture_bundle(closure)
            self.assertEqual(result["disposition"], "ROUND_TRIP_EXECUTED_RESIDUAL_DUST")
            self.assertEqual(Fraction(result["exact_inventory_btc"]), self.engine.ledger.held_btc)

    def test_persisted_closure_rejects_rechained_fee_tamper(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from sl_pt_001i.journal import Journal
        from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

        true = self.engine.run(lambda p: p.approval_token)
        with TemporaryDirectory() as temp:
            original = self.engine.journal
            forged = Journal(str(Path(temp) / "forged.jsonl"))
            for row in original.records:
                b = dict(row["body"])
                if row["type"] == "FILL":
                    b["fee_btc"] = "0.000000001"
                forged.append(row["type"], b)
            self.engine.journal = forged
            folder = Path(temp) / "bundle"
            write_fixture_bundle(self.engine, true, folder)
            with self.assertRaisesRegex(ValueError, "balance"):
                verify_fixture_bundle(folder)

    def test_persisted_closure_does_not_pass_ambiguous_submission(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

        self.venue.default = "timeout_lost"
        outcome = self.engine.run(lambda p: p.approval_token)
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "bundle"
            write_fixture_bundle(self.engine, outcome, folder)
            self.assertEqual(verify_fixture_bundle(folder)["disposition"], "UNRESOLVED")

    def test_persisted_subgrid_requires_proof_even_after_rechaining(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory

        from sl_pt_001i.journal import Journal
        from sl_pt_001i.p21_closure import verify_fixture_bundle, write_fixture_bundle

        self.venue.fee_rate = Fraction(".0025")
        self.venue.fee_in_btc = True
        result = self.engine.run(lambda p: p.approval_token)
        original = self.engine.journal
        for label in ("BELOW_QUANTITY_FLOOR", "ELIGIBLE_RESIDUAL"):
            with self.subTest(label=label), TemporaryDirectory() as temp:
                forged = Journal(str(Path(temp) / "forged.jsonl"))
                for row in original.records:
                    b = dict(row["body"])
                    if row["type"] == "P21_RESIDUAL":
                        for field in ("grid_observation_digest", "reconcile_seq", "quantity_increment"):
                            b.pop(field)
                        b["state"] = label
                    forged.append(row["type"], b)
                self.engine.journal = forged
                report = dict(result, closure=dict(result["closure"], p21_residual_state=label))
                folder = Path(temp) / "bundle"
                write_fixture_bundle(self.engine, report, folder)
                with self.assertRaisesRegex(ValueError, "mandatory sub-grid proof"):
                    verify_fixture_bundle(folder)
        self.engine.journal = original
