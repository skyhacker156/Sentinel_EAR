"""Claude OFC-103 adversarial cases against Codex candidate 499e97b. Offline, synthetic only."""
from dataclasses import replace
from fractions import Fraction as F
import json, os, sys, unittest

sys.path.insert(0, os.environ["ORACLE_DIR"])
import ofc103_p21_oracle as O
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.lifecycle import GovernanceRefusal, NS, Quote, propose_entry
from sl_pt_001i.p21 import ASSET_FLAGS, OfflineEnvelopeEngine, freeze
from helpers import make

G = F("0.000000001")
ASSET = dict(ASSET_FLAGS, min_order_size="0.000022733", min_trade_increment="0.000000001", price_increment="0.000000001")
def raw(**c): return json.dumps(dict(ASSET, **c), sort_keys=True).encode()


class Base(unittest.TestCase):
    def build(self, fetch_items=None, bid=None, ask=None, **broker_kw):
        old, self.venue, self.clock, self.market, _ = make(**broker_kw)
        if bid: self.market.bid, self.market.ask = F(bid), F(ask)
        self.items = list(fetch_items or []); self.same = raw()
        def fetch(deadline):
            it = self.items.pop(0) if self.items else self.same
            return it(deadline) if callable(it) else it
        self.engine = OfflineEnvelopeEngine(Ledger(F(0)), old.journal, self.venue, freeze("3000", "3000", self.same),
                                            self.market, fetch=fetch, monotonic=self.clock, binding="b" * 64)
        self.engine.resume_authority()
    def posts(self): return [x for x in self.venue.calls if x[0] == "submit"]


class Adv(Base):
    def test_A1_sizing_matches_independent_oracle(self):
        pol = freeze("3000", "3000", raw())
        for ask in ("30000", "44093", "100000", "50010", "71234.5"):
            a = F(ask); b = a - 1
            p = propose_entry("OPERATIONAL_TEST", Quote(b, a, 0), 0, 0, F(3000), pol)
            t = O.size_buy(a, b, G, G)
            self.assertEqual((p.q, p.L, p.R), (t.q_buy, t.l_buy, t.reservation), ask)

    def test_A2_sizing_ignores_live_m(self):
        self.build()
        qs = set()
        for m in ("0.000000001", "0.000016867", "0.000050"):
            self.same = raw(min_order_size=m); qs.add(self.engine._proposal("BUY").q)
        self.assertEqual(len(qs), 1)

    def test_A3_malformed_or_wrong_asset_refused_zero_post(self):
        self.build()
        bad = [raw(symbol="ETH/USD"), raw(min_order_size="5e-5"), raw(min_order_size=" 0.00002"),
               raw(min_order_size=0.00002), raw(tradable="true"), raw(status="inactive"),
               raw(min_trade_increment="0.00000001"), b'{"symbol":"BTC/USD","symbol":"BTC/USD"}', b"not json"]
        for r in bad:
            self.same = r
            with self.assertRaises(GovernanceRefusal, msg=r[:60]): self.engine._proposal("BUY")
        self.same = raw(min_order_size="0.000050000")   # equal to Q_hi with trailing zeros: inclusive
        self.engine._proposal("BUY")
        self.assertFalse(self.posts())

    def test_A4_metadata_completing_exactly_at_deadline_discarded(self):
        def at(dl):
            self.clock.t = dl; return raw()
        def before(dl):
            self.clock.t = dl - 1; return raw()
        self.build([at])
        with self.assertRaises(GovernanceRefusal): self.engine._proposal("BUY")
        self.build([before]); self.engine._proposal("BUY")

    def test_A5_authorization_replay_single_post(self):
        self.build()
        p = self.engine._proposal("BUY"); self.engine.record_proposal(p); a = self.engine.approve(p, p.approval_token)
        self.engine.execute(p, a, self.market.quote)
        with self.assertRaises(GovernanceRefusal): self.engine.execute(p, a, self.market.quote)
        self.assertEqual(len(self.posts()), 1)

    def test_A6_tampered_observation_binding_zero_post(self):
        self.build()
        p = self.engine._proposal("BUY"); self.engine.record_proposal(p); a = self.engine.approve(p, p.approval_token)
        with self.assertRaises(GovernanceRefusal):
            self.engine.execute(replace(p, observation_digest="0" * 64), a, self.market.quote)
        self.assertFalse(self.posts()); self.assertFalse(self.engine.journal.of_type("SEND_INTENT"))

    def test_A7_exit_send_m_above_available_refused_zero_exit_post(self):
        # BUY in envelope, EXIT proposal m ok, EXIT send m > held quantity -> no EXIT POST
        self.build([raw(), raw(), raw(), raw(min_order_size="0.01")])
        r = self.engine.run(lambda p: p.approval_token)
        self.assertEqual(len(self.posts()), 1)
        self.assertGreater(self.engine.ledger.held_btc, 0)
        self.assertNotEqual(r["closure"]["operationally_closed"], "yes")

    def test_A8_qhi_is_not_exit_sellability_floor(self):
        # 80% partial BUY at ~300k leaves held < Q_hi (0.00005) but >= m (0.00002), notional > 10.03:
        # the sole EXIT must still be offered and sent (Q_hi is not an actual sellability floor).
        self.build([raw(min_order_size="0.00002")] * 4, bid="300000", ask="300010", default=("partial", F(8, 10)))
        shown = []
        r = self.engine.run(lambda p: (shown.append((p.side, p.q)), p.approval_token)[1])
        held_after_buy = shown[0][1] * F(8, 10) if shown else None
        self.__class__.A8 = dict(shown=[(s, str(q)) for s, q in shown], milestone=r["milestone"])
        self.assertEqual([s for s, _ in shown], ["BUY", "EXIT"], self.A8)
        self.assertLess(shown[1][1], O.Q_HI, self.A8)
        self.assertEqual(len(self.posts()), 2)

    def test_A9_fee_in_btc_round_trip_residual_classification_stable(self):
        self.build(fee_rate=F("0.0025"), fee_in_btc=True)
        r = self.engine.run(lambda p: p.approval_token)
        held = self.engine.ledger.held_btc
        first = (r["milestone"], r["closure"]["p21_residual_state"], r["closure"]["exposure_state"])
        self.clock.sleep(20)                       # metadata now older than T_meta
        later = self.engine.closure()
        self.__class__.A9 = dict(held=str(held), first=first,
                                 later=(later["p21_residual_state"], later["exposure_state"],
                                        later.get("economic_state", later.get("execution_sequence"))))
        self.assertEqual(len(self.posts()), 2)
        self.assertEqual(first[1], later["p21_residual_state"], f"residual class drifts with time: {self.A9}")


class AdvResidual(Base):
    """OFC-104 residual fixtures. Synthetic ledger-state injection after authoritative resume (no broker).
    Pre-fix 499e97b is expected to fail A10 and A14 (F-1); all must pass on the corrected pin."""
    def inject(self, held, **flags):
        self.build()
        self.engine.ledger.held_btc = F(held)
        for k, v in flags.items(): setattr(self.engine.ledger, k, v)
        self.engine.latest_observation = None          # no metadata at all

    def test_A10_unreconciled_subgrid_balance_is_unresolved_not_dust(self):
        # OFC-104: an injected balance never reconciled (resume RECONCILE recorded 0) is unverified -> never dust.
        # (Revised from the pre-fix expectation in 4ac2051, which over-specified dust without reconciliation proof.)
        self.inject(G / 2)
        self.assertEqual(self.engine.residual_state(), "INVENTORY_UNRESOLVED")
        self.assertEqual(self.engine.exposure_state(), "UNRESOLVED")

    def test_A15_proven_dust_then_invalid_newer_observation_loses_proof(self):
        self.build(fee_rate=F("0.0025"), fee_in_btc=True)
        self.engine.run(lambda p: p.approval_token)
        self.assertEqual(self.engine.residual_state(), "BELOW_QUANTITY_FLOOR")
        self.items = [raw(min_trade_increment="0.00000001")]
        with self.assertRaises(GovernanceRefusal):
            self.engine.observe("proposal", "EXIT")
        self.assertNotEqual(self.engine.residual_state(), "BELOW_QUANTITY_FLOOR")
        self.assertEqual(self.engine.exposure_state(), "UNRESOLVED")

    def test_A16_proven_dust_audit_rebuilds_from_journal(self):
        import tempfile, pathlib
        from sl_pt_001i import p21_evidence
        self.build(fee_rate=F("0.0025"), fee_in_btc=True)
        self.engine.run(lambda p: p.approval_token); self.clock.sleep(20); self.engine.closure()
        rows = [r for r in self.engine.journal.of_type("P21_RESIDUAL")]
        self.assertTrue(rows and all(r["body"]["state"] == "BELOW_QUANTITY_FLOOR" for r in rows))
        self.assertTrue(all("grid_observation_digest" in r["body"] for r in rows))

    def test_A11_one_grid_residual_without_metadata_stays_unresolved(self):
        self.inject(G)                                  # floor == dq > 0: depends on m, so must not be dust
        self.assertEqual(self.engine.residual_state(), "METADATA_UNRESOLVED")
        self.assertEqual(self.engine.exposure_state(), "UNRESOLVED")
        self.assertEqual(self.engine.sellable_quantity(), "UNKNOWN")

    def test_A12_subgrid_but_halted_is_unresolved_never_dust(self):
        self.inject(G / 2, halted="synthetic halt")
        self.assertEqual(self.engine.exposure_state(), "UNRESOLVED")

    def test_A13_eligible_inventory_stale_metadata_not_suppressed_or_zeroed(self):
        self.inject("0.000300")
        self.assertTrue(self.engine.exit_candidate())
        self.assertEqual(self.engine.sellable_quantity(), "UNKNOWN")
        self.assertNotEqual(self.engine.exposure_state(), "FLAT")

    def test_A14_subgrid_residual_is_not_an_exit_candidate(self):
        self.inject(G / 2)
        self.assertFalse(self.engine.exit_candidate())


if __name__ == "__main__":
    unittest.main(verbosity=2)
