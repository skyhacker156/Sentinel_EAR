"""Strike I-3 Front B (I2-G01..G07) and Front C (acquisition) direct regression tests."""
import os, unittest
from fractions import Fraction as F
from helpers import make, Clock, Market, T0, NS
from sl_pt_001i.broker import StubBroker, classify_submit, btc_position
from sl_pt_001i.ledger import Ledger, LedgerDiscrepancy
from sl_pt_001i.journal import Journal
from sl_pt_001i.lifecycle import (GovernanceRefusal, Policy, Engine, Authorization, freeze_policy_from_account)
from sl_pt_001i.operational import run_mode_a
from sl_pt_001i import acquisition as AQ
from test_broker_lifecycle import entry, exitp, go, kills


def restart(eng, broker=None, resume=True):
    """New process: fresh ledger and engine on the SAME journal file and venue."""
    e2 = Engine(Ledger(F(0)), Journal(eng.journal.path), broker or eng.broker, eng.policy, eng.clock, eng.latest_bar_t,
                session_end_ns=None)
    if resume:
        e2.resume_authority()
    return e2


# ---------------------------------------------------------------- I2-G01 AMBIGUOUS resolution
class I2G01_AmbiguousResolution(unittest.TestCase):
    def test_non_404_resets_consecutive_count(self):
        eng, br, clk, mkt, _ = make(default=("hidden", 99))
        c, _ = go(eng, mkt, entry(eng, mkt))
        self.assertIn(c, eng.ambiguous)
        real = br.get_order_by_coid
        for i in range(2):
            self.assertEqual(eng.resolve_ambiguous(c), "PENDING"); clk.sleep(40)
        br.get_order_by_coid = lambda coid: {"_http": 503, "message": "unavailable"}
        self.assertEqual(eng.resolve_ambiguous(c), "PENDING")
        br.get_order_by_coid = real
        self.assertEqual(eng.nf.get(c), None)                                   # counter reset
        clk.sleep(40); self.assertEqual(eng.resolve_ambiguous(c), "PENDING")    # 1 consecutive, not 3
        self.assertIn(c, eng.ambiguous); self.assertNotEqual(eng.ledger.reserved_usd, 0)

    def test_truncated_listing_is_inconclusive(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        c, _ = go(eng, mkt, entry(eng, mkt))
        br.padding_orders = [{"id": f"P{i}", "client_order_id": f"HIST-{i}", "status": "filled"} for i in range(500)]
        for _ in range(4):
            r = eng.resolve_ambiguous(c); clk.sleep(30)
        self.assertEqual(r, "PENDING"); self.assertIn(c, eng.ambiguous)
        q = [x["body"] for x in eng.journal.of_type("AMBIGUOUS_QUERY") if x["body"].get("result") == "inconclusive"]
        self.assertTrue(q and q[-1]["truncated"] == "yes")
        br.padding_orders = []
        self.assertEqual(eng.resolve_ambiguous(c), "ABSENCE_EVIDENCED"); self.assertNotEqual(eng.ledger.reserved_usd, 0)
        eng.record_incident_disposition(c, "founder ack"); self.assertNotEqual(eng.ledger.reserved_usd, 0)


# ---------------------------------------------------------------- I2-G02 durable state across restart
class I2G02_DurableState(unittest.TestCase):
    def test_entry_counters_and_realized_survive_restart(self):
        pol = Policy(max_entries_per_session=1)
        eng, br, clk, mkt, _ = make(policy=pol)
        go(eng, mkt, entry(eng, mkt)); clk.sleep(60); go(eng, mkt, exitp(eng, mkt))
        e2 = restart(eng)
        self.assertEqual((len(e2.entries), e2.session_entries, len(e2.realized)), (1, 1, 1))
        p = entry(e2, mkt); a = e2.approve(p, p.approval_token)
        kills(self, e2, p, a, mkt.quote, "session entry cap")
        e2.open_session(); e3 = restart(e2)
        self.assertEqual((len(e3.entries), e3.session_entries), (1, 0))

    def test_unresolved_intent_restores_as_ambiguous_and_blocks_authority(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        c, _ = go(eng, mkt, entry(eng, mkt))
        e2 = restart(eng, resume=False)
        self.assertIn(c, e2.ambiguous)
        with self.assertRaises(GovernanceRefusal): e2.resume_authority()

    def test_consumed_authorization_stays_consumed_after_restart(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); c, a = go(eng, mkt, p)
        e2 = restart(eng)
        self.assertEqual(e2.auth_state[a.auth_id], "CONSUMED")
        with self.assertRaises(GovernanceRefusal) as e: e2.execute(p, a, mkt.quote)
        self.assertIn("CONSUMED", e.exception.failures[0])

    def test_ledger_halt_is_durable(self):
        eng, br, clk, mkt, _ = make(default="over_report")
        c, _ = go(eng, mkt, entry(eng, mkt))
        with self.assertRaises(LedgerDiscrepancy):
            for _ in range(eng.policy.fill_verify_attempts): eng.settle(c)
        self.assertTrue(eng.journal.of_type("LEDGER_HALT"))
        e2 = restart(eng, resume=False)
        self.assertTrue(e2.ledger.halted)
        with self.assertRaises(GovernanceRefusal): e2.resume_authority()

    def test_dust_ack_survives_restart(self):
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True)
        go(eng, mkt, entry(eng, mkt)); clk.sleep(60); go(eng, mkt, exitp(eng, mkt))
        self.assertEqual(eng.exposure_state(), "DUST")
        eng.acknowledge_dust("founder DUST_ACK"); e2 = restart(eng)
        self.assertEqual(e2.ledger.dust_ack, e2.ledger.held_btc)                         # the record survives
        self.assertFalse(e2.ledger.entry_permitted_position(e2.policy.min_order_size, e2.policy.qty_increment))


# ---------------------------------------------------------------- I2-G03 authorization identity
class I2G03_AuthorizationIdentity(unittest.TestCase):
    def test_authorization_is_immutable(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        with self.assertRaises(Exception): a.deadline_ns = a.deadline_ns + 3600 * NS

    def test_forged_copy_with_extended_deadline_refused(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        forged = Authorization(a.auth_id, a.proposal_id, a.approved_ns, a.deadline_ns + 3600 * NS, a.approver, a.policy_digest)
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, forged, mkt.quote)
        self.assertIn("not recorded", e.exception.failures[0]); self.assertEqual(br.calls, [])

    def test_in_memory_registry_tamper_detected_against_journal(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        forged = Authorization(a.auth_id, a.proposal_id, a.approved_ns, a.deadline_ns + 3600 * NS, a.approver, a.policy_digest)
        eng.auths[a.auth_id] = forged                                            # registry altered in memory
        with self.assertRaises(GovernanceRefusal) as e: eng.execute(p, forged, mkt.quote)
        self.assertIn("not recorded", e.exception.failures[0]); self.assertEqual(br.calls, [])

    def test_transition_only_from_active(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); c, a = go(eng, mkt, p)
        with self.assertRaises(GovernanceRefusal): eng._transition(a.auth_id, "KILLED")   # CONSUMED -> KILLED illegal

    def test_policy_change_invalidates_proposal_and_authorization(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        eng.policy = Policy(max_buy_reservation=F(100))
        kills(self, eng, p, a, mkt.quote, "active policy differs")
        self.assertEqual(br.calls, [])


# ---------------------------------------------------------------- I2-G04 position states
class I2G04_PositionStates(unittest.TestCase):
    def test_states(self):
        mos, inc = F("0.0001"), F("0.0001")
        L = Ledger(F(0))
        L.held_btc = F(0); self.assertEqual(L.position_state(mos, inc), "FLAT")
        L.held_btc = F("0.00005"); self.assertEqual(L.position_state(mos, inc), "DUST")
        L.held_btc = F("0.000199"); self.assertEqual(L.position_state(mos, inc), "SELLABLE")
        self.assertEqual(L.sellable_qty(mos, inc), F("0.0001")); self.assertEqual(L.residual_below_increment(inc), F("0.000099"))
        L.held_btc = F("0.00015"); self.assertEqual(L.position_state(F("0.0002"), inc), "DUST")   # floored below minimum
        L.held_btc = F("0.00018"); self.assertEqual(L.position_state(F("0.00015"), inc), "DUST")  # held >= min, floor < min

    def test_closure_only_when_flat(self):
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True)
        go(eng, mkt, entry(eng, mkt)); clk.sleep(60); go(eng, mkt, exitp(eng, mkt))
        st = eng.closure()
        self.assertEqual((st["exposure_state"], st["operationally_closed"]), ("DUST", "no"))

    def test_exposure_unresolved_while_ambiguous(self):
        eng, br, clk, mkt, _ = make(default="timeout_accepted")
        go(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.exposure_state(), "UNRESOLVED")
        self.assertEqual(eng.closure()["unresolved_exposure"], "yes")


# ---------------------------------------------------------------- I2-G05 BTC/USD position identity
class I2G05_PositionIdentity(unittest.TestCase):
    def test_other_crypto_not_aggregated(self):
        eng, br, clk, mkt, _ = make(resume=False)
        br.other_positions = [{"symbol": "ETHUSD", "asset_class": "crypto", "qty": "1"}]
        eng.resume_authority()
        self.assertEqual(eng.ledger.held_btc, 0)
        self.assertEqual(len(eng.foreign_positions), 1)

    def test_duplicate_or_non_crypto_btc_row_refused(self):
        with self.assertRaises(ValueError):
            btc_position([{"symbol": "BTCUSD", "asset_class": "crypto", "qty": "1"},
                          {"symbol": "BTC/USD", "asset_class": "crypto", "qty": "1"}])
        with self.assertRaises(ValueError):
            btc_position([{"symbol": "BTCUSD", "asset_class": "us_equity", "qty": "1"}])
        eng, br, clk, mkt, _ = make(resume=False)
        br.btc = F("0.001")                                                       # venue's own BTCUSD row
        br.other_positions = [{"symbol": "BTC/USD", "asset_class": "crypto", "qty": "0.5"}]   # second BTC row
        with self.assertRaises(GovernanceRefusal) as e: eng.resume_authority()
        self.assertIn("position identity", e.exception.failures[0])


# ---------------------------------------------------------------- I2-G06 milestone disposition
class I2G06_Milestone(unittest.TestCase):
    approve = staticmethod(lambda p: p.approval_token)

    def test_round_trip_completed(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, self.approve)
        self.assertEqual(r["milestone"], "ROUND_TRIP_COMPLETED")

    def test_no_entry_on_decline(self):
        eng, br, clk, mkt, _ = make()
        self.assertEqual(run_mode_a(eng, mkt, lambda p: "no")["milestone"], "NO_ENTRY")

    def test_zero_fill_is_no_entry(self):
        eng, br, clk, mkt, _ = make(default="zero")
        self.assertEqual(run_mode_a(eng, mkt, self.approve)["milestone"], "NO_ENTRY")

    def test_declined_exit_is_incomplete(self):
        eng, br, clk, mkt, _ = make()
        r = run_mode_a(eng, mkt, lambda p: p.approval_token if p.side == "BUY" else "no", max_exit_attempts=2)
        self.assertEqual(r["milestone"], "ROUND_TRIP_INCOMPLETE")

    def test_dust_after_exit_counts_as_completed(self):
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True)
        r = run_mode_a(eng, mkt, self.approve)
        self.assertEqual((r["milestone"], r["closure"]["exposure_state"]), ("ROUND_TRIP_EXECUTED_RESIDUAL_DUST", "DUST"))
        self.assertEqual((r["closure"]["execution_sequence"], r["closure"]["economic_closure"], r["closure"]["entries_permitted"]),
                         ("COMPLETED_WITH_RESIDUAL_DUST", "RESIDUAL_DUST_NOT_ECONOMICALLY_CLOSED", "no"))

    def test_partial_entry_left_as_dust_is_incomplete(self):
        eng, br, clk, mkt, _ = make(default=("partial", "0.4"))                   # 0.00008 BTC: below the minimum
        r = run_mode_a(eng, mkt, self.approve)
        self.assertEqual((r["milestone"], r["closure"]["exposure_state"], r["exit_attempts"]),
                         ("ROUND_TRIP_INCOMPLETE", "DUST", 0))

    def test_flat_without_a_sentinel_exit_is_not_completed(self):
        """I8-G11 follow-up: flatness alone is not a round trip. If the position disappears without any Sentinel
        exit fill (e.g. closed manually at the venue), the milestone must not be ROUND_TRIP_COMPLETED."""
        eng, br, clk, mkt, _ = make()
        real_sleep = mkt.sleep; once = {"done": False}

        def external_close(s):
            if not once["done"] and eng.ledger.held_btc > 0:
                once["done"] = True
                br.btc = F(0); eng.ledger.held_btc = F(0)               # flattened outside Sentinel
            return real_sleep(s)
        mkt.sleep = external_close
        r = run_mode_a(eng, mkt, self.approve)
        self.assertTrue(once["done"])
        self.assertEqual(r["filled_exit_btc"], "0")
        self.assertNotEqual(r["milestone"], "ROUND_TRIP_COMPLETED")
        self.assertEqual(r["milestone"], "ROUND_TRIP_INCOMPLETE")

    def test_lost_entry_is_entry_unresolved(self):
        eng, br, clk, mkt, _ = make(default=("hidden", 10_000))
        r = run_mode_a(eng, mkt, self.approve, query_wait_s=1)
        self.assertEqual(r["milestone"], "ENTRY_UNRESOLVED")


# ---------------------------------------------------------------- I2-G07 rejection classification
class I2G07_Rejection(unittest.TestCase):
    def test_recognised_codes_only(self):
        self.assertEqual(classify_submit({"_http": 403, "code": 40310000, "message": "insufficient balance"}), "REJECTED")
        self.assertEqual(classify_submit({"_http": 403, "message": "blocked"}), "UNCERTAIN")
        self.assertEqual(classify_submit({"_http": 422, "code": 40010001, "message": "x"}), "UNCERTAIN")
        self.assertEqual(classify_submit({"_http": 200, "id": "O1"}), "UNCERTAIN")              # no status

    def test_unknown_403_stays_ambiguous_and_reserved(self):
        eng, br, clk, mkt, _ = make(default="unknown_403")
        c, _ = go(eng, mkt, entry(eng, mkt))
        self.assertIn(c, eng.ambiguous); self.assertNotEqual(eng.ledger.reserved_usd, 0)


# ---------------------------------------------------------------- §5 capital: policy frozen from verified account
class Capital(unittest.TestCase):
    ASSET = {"min_order_size": "0.0001", "min_trade_increment": "0.0001", "price_increment": "0.01"}

    def test_500_account(self):
        pol = freeze_policy_from_account("500", "500", self.ASSET)
        self.assertEqual((pol.max_buy_reservation, pol.max_btc_notional, pol.equity_buy_gate, pol.daily_loss_stop),
                         (F(25), F(50), F(450), F(15)))
        self.assertEqual(pol.reference_capital, F(3000))

    def test_caps_never_exceed_research_draft(self):
        pol = freeze_policy_from_account("100000", "100000", self.ASSET)
        self.assertEqual((pol.max_buy_reservation, pol.max_btc_notional), (F(150), F(300)))

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError): freeze_policy_from_account("0", "0", self.ASSET)
        with self.assertRaises(ValueError): freeze_policy_from_account("500", "500", dict(self.ASSET, price_increment="0"))


# ---------------------------------------------------------------- Front C acquisition
def bar(t, c=1.0):
    return {"t_ns": t, "o": c, "h": c, "l": c, "c": c, "v": 1}


class FrontC_Acquisition(unittest.TestCase):
    def test_missing_token_is_not_complete(self):
        r = AQ.fetch_paginated(lambda u: {"bars": {"A/USD": [bar(T0)]}}, "u")
        self.assertEqual(r["pagination"], "INCOMPLETE_TOKEN_MISSING")

    def test_alpaca_adapter_preserves_token_absence(self):
        page = {"bars": {"A/USD": [{"t": "2026-11-28T15:00:00Z", "o": 1, "h": 1, "l": 1, "c": 1, "v": 1}]}}
        self.assertNotIn("next_page_token", AQ.bars_from_alpaca(page))
        self.assertIn("next_page_token", AQ.bars_from_alpaca(dict(page, next_page_token=None)))
        bad = AQ.bars_from_alpaca({"bars": {"A/USD": [{"t": "garbage"}]}, "next_page_token": None})
        self.assertEqual(len(bad["invalid"]), 1)

    def test_conflicting_duplicates_flagged_and_invalidate(self):
        pages = {None: {"bars": {"A/USD": [bar(T0, 1.0)]}, "next_page_token": "p2"},
                 "p2": {"bars": {"A/USD": [bar(T0, 2.0)]}, "next_page_token": None}}
        r = AQ.fetch_paginated(lambda u: pages["p2" if "page_token=p2" in u else None], "u")
        self.assertEqual((r["pagination"], len(r["conflicts"]), r["duplicates_dropped"]), ("COMPLETE", 1, 0))
        rep = AQ.completeness(r["bars"], ["A/USD"], T0, T0 + 60 * NS, conflicts=r["conflicts"])
        self.assertEqual(rep["A/USD"]["status"], "INVALID")

    def test_invalid_values_not_complete(self):
        data = {"A/USD": [bar(T0), dict(bar(T0 + 60 * NS), h=0.5)]}           # high below close
        self.assertEqual(AQ.completeness(data, ["A/USD"], T0, T0 + 120 * NS)["A/USD"]["status"], "INVALID")
        data = {"A/USD": [bar(T0), dict(bar(T0 + 60 * NS), c=float("nan"))]}
        self.assertEqual(AQ.completeness(data, ["A/USD"], T0, T0 + 120 * NS)["A/USD"]["invalid_values"], 1)

    def test_off_grid_not_complete(self):
        data = {"A/USD": [bar(T0), bar(T0 + 60 * NS), bar(T0 + 90 * NS)]}
        self.assertEqual(AQ.completeness(data, ["A/USD"], T0, T0 + 120 * NS)["A/USD"]["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
