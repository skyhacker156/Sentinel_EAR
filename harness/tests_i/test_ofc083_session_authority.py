"""P3 paired offline evidence and session authority boundary tests."""
from dataclasses import replace
import unittest

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sl_pt_001.evidence import jcs_bytes
from sl_pt_001i.journal import Journal
from sl_pt_001i.lifecycle import Engine, GovernanceRefusal, NS
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.operational import run_mode_a
from sl_pt_001i.session_authority import Binding, DOMAIN, reconstruct_intents, reconstruct_transport, run_offline_session
from helpers import make
from test_ofc017_first_contact import policy


class SessionAuthority(unittest.TestCase):
    def setUp(self):
        self.engine, self.venue, self.clock, self.market, _ = make(policy=policy())
        self.key = Ed25519PrivateKey.generate()
        self.public = self.key.public_key().public_bytes_raw()
        self.binding = Binding("a" * 40, "b" * 40, "c" * 64, self.engine.policy.digest(), "d" * 64)
        now = self.clock()
        self.base = dict(vars(self.binding), session_id="e" * 32, symbol="BTC/USD", venue="ALPACA_PAPER",
                         entry_start_ns=str(now - NS), entry_until_ns=str(now + 10 * NS),
                         exit_until_ns=str(now + 360 * NS), entry_elapsed_s="30", exit_elapsed_s="300",
                         max_qty="0.001", max_reservation="12")

    def run_session(self, revoked=lambda _: False, binding=None, signature=None, monotonic=None, **changes):
        payload = jcs_bytes(dict(self.base, **changes))
        signature = self.key.sign(DOMAIN + payload) if signature is None else signature
        return run_offline_session(self.engine, self.market, binding or self.binding, payload,
                                   signature, self.public, revoked, monotonic=monotonic or self.clock)

    def submits(self):
        return [x for x in self.venue.calls if x[0] == "submit"]

    def test_pair_and_reconstruction_exit_survives_entry_expiry(self):
        manual, _, _, market, _ = make(policy=policy())
        pair = run_mode_a(manual, market, lambda p: p.approval_token)
        result = self.run_session()
        self.assertEqual(pair["milestone"], "ROUND_TRIP_COMPLETED")
        self.assertEqual(result["milestone"], pair["milestone"])
        intents = reconstruct_intents(self.engine.journal, self.base["session_id"], self.public)
        self.assertEqual([i["request"]["side"] for i in intents], ["buy", "sell"])
        self.assertGreater(int(intents[1]["session_checked_utc_ns"]), int(self.base["entry_until_ns"]))
        self.assertEqual(len(self.submits()), 2)

    def test_signature_and_exact_bindings(self):
        with self.assertRaisesRegex(GovernanceRefusal, "unauthenticated"):
            self.run_session(signature=b"x" * 64)
        for field in vars(self.binding):
            with self.subTest(field=field), self.assertRaisesRegex(GovernanceRefusal, "binding mismatch"):
                self.run_session(binding=replace(self.binding, **{field: "f" * len(getattr(self.binding, field))}))
        self.assertEqual(self.submits(), [])
        self.assertFalse(self.engine.journal.of_type("SESSION_CLAIM"))

    def test_revocation_blocks_exit_after_entry(self):
        result = self.run_session(revoked=lambda _: bool(self.submits()))
        self.assertEqual(result["milestone"], "ROUND_TRIP_INCOMPLETE")
        self.assertEqual(len(self.submits()), 1)
        self.assertEqual(len(self.engine.journal.of_type("SESSION_STOP")), 1)

    def test_independent_exit_and_elapsed_deadlines(self):
        for field, value, reason in (("exit_elapsed_s", "60", "monotonic"),
                                     ("exit_until_ns", str(self.clock() + 60 * NS), "UTC leg")):
            with self.subTest(field=field):
                result = self.run_session(**{field: value})
                self.assertIn(reason, str(result["log"]))
                self.assertEqual(len(self.submits()), 1)
                self.setUp()

    def test_revocation_at_send_retains_durable_consumption(self):
        def revoked(_):
            return bool(self.engine.journal.of_type("SEND_INTENT"))

        self.run_session(revoked=revoked)
        self.assertFalse(self.submits())
        self.assertEqual(len(self.engine.journal.of_type("SEND_INTENT")), 1)
        self.assertEqual(len(self.engine.journal.of_type("NOT_SENT")), 1)
        old = self.engine
        self.engine = Engine(Ledger(0), Journal(old.journal.path), self.venue, old.policy,
                             self.clock, self.market.bar_t)
        with self.assertRaisesRegex(GovernanceRefusal, "already consumed"):
            self.run_session()
        self.assertFalse(self.submits())

    def test_lost_ack_never_resends_and_replay_is_refused(self):
        self.venue.default = "timeout_lost"
        result = self.run_session()
        self.assertEqual(result["milestone"], "ENTRY_UNRESOLVED")
        self.assertEqual(len(self.submits()), 1)
        old = self.engine
        self.engine = Engine(Ledger(0), Journal(old.journal.path), self.venue, old.policy,
                             self.clock, self.market.bar_t)
        with self.assertRaisesRegex(GovernanceRefusal, "already consumed"):
            self.run_session()
        self.assertEqual(len(self.submits()), 1)

    def test_cap_or_entry_expiry_refuses_before_intent(self):
        result = self.run_session(max_reservation="1")
        self.assertIn("reservation cap", str(result["log"]))
        self.assertFalse(self.submits())
        self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))
        self.setUp()
        with self.assertRaisesRegex(GovernanceRefusal, "entry window"):
            self.run_session(entry_until_ns=str(self.clock()))
        self.assertFalse(self.submits())


    def test_r21_and_r4_remain_authoritative_under_delegation(self):
        for cause in ("R21", "R4"):
            with self.subTest(cause=cause):
                quote = self.market.quote
                def refreshed_quote():
                    value = quote()
                    if not self.engine.journal.of_type("AUTHORIZATION"):
                        return value
                    if cause == "R21":
                        self.market.bar += 60 * NS
                        return value
                    return replace(value, t_ns=self.clock() - 16 * NS)

                self.market.quote = refreshed_quote
                result = self.run_session()
                self.assertIn(cause, str(result["log"]))
                self.assertFalse(self.submits())
                self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))
                self.setUp()

    def test_revocation_unavailable_fails_closed(self):
        def unavailable(_):
            raise OSError("synthetic")

        result = self.run_session(revoked=unavailable)
        self.assertEqual(result["milestone"], "NO_ENTRY")
        self.assertFalse(self.submits())
        self.assertEqual(self.engine.journal.of_type("SESSION_STOP")[0]["body"]["reason"],
                         "revocation unavailable")

    def test_entry_only_revocation_leaves_inventory_reducing_exit(self):
        result = self.run_session(revoked=lambda _: "ENTRY" if self.submits() else False)
        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED")
        self.assertEqual(len(self.submits()), 2)
        reconstructed = reconstruct_transport(self.engine.journal, self.base["session_id"],
                                              self.public, self.engine.policy)
        self.assertEqual([entry["status"] for entry in reconstructed], ["PASSED", "PASSED"])

    def test_utc_moves_independently_of_monotonic(self):
        result = self.run_session(monotonic=lambda: 0, exit_until_ns=str(self.clock() + 60 * NS))
        self.assertIn("UTC leg", str(result["log"]))
        self.assertEqual(len(self.submits()), 1)

    def test_monotonic_moves_independently_of_utc(self):
        initial = self.clock()

        def elapsed():
            return 400 * NS if self.engine.journal.of_type("SEND_INTENT") else 0

        self.run_session(monotonic=elapsed)
        self.assertEqual(self.clock(), initial)
        self.assertFalse(self.submits())
        reconstructed = reconstruct_transport(self.engine.journal, self.base["session_id"],
                                              self.public, self.engine.policy)
        self.assertEqual(reconstructed[0]["status"], "REFUSED")
        self.assertIn("monotonic", str(reconstructed[0]["failures"]))

    def test_entry_monotonic_budget_does_not_expire_exit(self):
        result = self.run_session(entry_elapsed_s="1", exit_elapsed_s="300")
        self.assertEqual(result["milestone"], "ROUND_TRIP_COMPLETED")
        self.assertEqual(len(self.submits()), 2)

    def test_reconstruction_refuses_forged_gate_samples(self):
        self.run_session()
        from tempfile import TemporaryDirectory
        from pathlib import Path
        for change in ("quote_ns", "gate_utc_ns", "request_sha256", "missing"):
            with self.subTest(change=change), TemporaryDirectory() as root:
                forged = Journal(str(Path(root) / "forged.jsonl"))
                for row in self.engine.journal.records:
                    body = dict(row["body"])
                    if row["type"] == "SESSION_TRANSPORT_CHECK":
                        if change == "missing":
                            continue
                        body[change] = "0"
                    forged.append(row["type"], body)
                if change == "missing":
                    results = reconstruct_transport(forged, self.base["session_id"], self.public, self.engine.policy)
                    self.assertEqual([r["status"] for r in results], ["NOT_OBSERVED"] * 2)
                else:
                    with self.assertRaises(GovernanceRefusal):
                        reconstruct_transport(forged, self.base["session_id"], self.public, self.engine.policy)

    def test_missing_gate_with_venue_outcome_is_unresolved(self):
        self.run_session()
        result = self.reconstruct_variant(lambda rows: [r for r in rows if r["type"] != "SESSION_TRANSPORT_CHECK"])
        self.assertEqual([r["outcome"] for r in result], ["UNRESOLVED_MISSING_GATE"] * 2)

    def test_refused_gate_cannot_coexist_with_venue_outcome(self):
        self.run_session(revoked=lambda _: bool(self.engine.journal.of_type("SEND_INTENT")))
        coid = self.engine.journal.of_type("SEND_INTENT")[0]["body"]["coid"]
        for outcome in ("ORDER_ACK", "FILL"):
            with self.subTest(outcome=outcome), self.assertRaisesRegex(GovernanceRefusal, "contradicts"):
                self.reconstruct_variant(lambda rows: rows + [{"type": outcome, "body": {"coid": coid}}])

    def test_venue_evidence_ordering(self):
        self.run_session()
        def move_before(rows, moving, anchor):
            first = next(r for r in rows if r["type"] == moving)
            rows.remove(first)
            rows.insert(next(i for i, r in enumerate(rows) if r["type"] == anchor), first)
            return rows
        for moving, anchor in (("ORDER_ACK", "SESSION_TRANSPORT_CHECK"), ("FILL", "ORDER_ACK")):
            with self.subTest(moving=moving), self.assertRaisesRegex(GovernanceRefusal, "precedes"):
                self.reconstruct_variant(lambda rows: move_before(rows, moving, anchor))

    def test_real_fixture_outcome_distinctions(self):
        for broker, expected in (("conn_refused", "NOT_SENT"), ("timeout_lost", "AMBIGUOUS"),
                                 ("timeout_accepted", "FILLED"), ("reject_422", "REJECTED")):
            with self.subTest(broker=broker):
                self.venue.default = broker
                self.run_session()
                results = reconstruct_transport(self.engine.journal, self.base["session_id"],
                                                self.public, self.engine.policy)
                self.assertEqual(results[0]["outcome"], expected)
                self.setUp()

    def reconstruct_variant(self, transform):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as root:
            variant = Journal(str(Path(root) / "journal.jsonl"))
            for row in transform(list(self.engine.journal.records)):
                variant.append(row["type"], row["body"])
            return reconstruct_transport(variant, self.base["session_id"], self.public, self.engine.policy)
