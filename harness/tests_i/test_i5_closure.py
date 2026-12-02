"""Strike I-5 §7: I4-G01..G03 closure falsifiers (offline; fake Alpaca HTTP venue; sockets disabled)."""
import os, shutil, tempfile, unittest
from fractions import Fraction as F

from helpers import Clock, T0, NS, make, bound_domain
from fake_alpaca import FakeAlpaca
from test_transport_preflight import NoSocket
from test_i4_execution import Mkt, CRED, ASSET
from test_broker_lifecycle import entry, exitp, go as go_stub, kills
from sl_pt_001i import order_transport as OT, mode_a as MA
from sl_pt_001i.lifecycle import GovernanceRefusal, freeze_policy_from_account, propose_entry, propose_exit
from sl_pt_001i.operational import run_mode_a


class Invocations:
    """Separate 'terminal invocations' against ONE venue and ONE state root, as the Founder would run them."""
    def __init__(self, **venue_kw):
        self.v = FakeAlpaca(**venue_kw); self.root = tempfile.mkdtemp(); self.clk = Clock()
        self.home, self.report = bound_domain(self.v.account_id)              # EAR-0025: private test domain

    def open(self, pol=None, new_session=False, venue=None):
        v = venue or self.v
        broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        mkt = Mkt(self.clk, v)
        pol = pol or freeze_policy_from_account("500", "500", ASSET)
        return MA.build_engine(pol, broker, mkt, self.root, new_session=new_session, attested_account="PAFAKE",
                               home=self.home, report_path=self.report), mkt


def trade(eng, mkt, side="BUY"):
    eng.clock.sleep(1)
    p = (propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
         if side == "BUY" else propose_exit("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(),
                                            eng.ledger.btc_available, eng.policy, "OPERATIONAL_EXIT"))
    eng.record_proposal(p); a = eng.approve(p, p.approval_token)
    return p, a


class G01_UncertainReservation(unittest.TestCase):
    def test_lost_order_stays_reserved_across_disposition_and_invocations(self):
        inv = Invocations(submit_fault="lost")
        eng, mkt = inv.open()
        p, a = trade(eng, mkt); c = eng.execute(p, a, mkt.quote)
        self.assertIn(c, eng.ambiguous)
        for _ in range(4):
            eng.resolve_ambiguous(c); eng.clock.sleep(31)
        eng.record_incident_disposition(c, "founder: venue shows nothing")
        self.assertTrue(eng.ledger.open_reservations()); self.assertEqual(eng.exposure_state(), "UNRESOLVED")
        p2, a2 = trade(eng, mkt)
        with self.assertRaises(GovernanceRefusal): eng.execute(p2, a2, mkt.quote)       # no second order
        with self.assertRaises(GovernanceRefusal): inv.open()                           # new invocation: refused
        self.assertEqual([o for o in inv.v.orders], [])


class G02_CrossInvocation(unittest.TestCase):
    def test_counters_survive_new_invocations(self):
        pol = freeze_policy_from_account("500", "500", ASSET, max_entries_per_session=1, max_entries_per_day=2)
        inv = Invocations()
        eng, mkt = inv.open(pol)
        r = run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        self.assertEqual(r["milestone"], "ROUND_TRIP_COMPLETED")
        eng2, mkt2 = inv.open(pol)                                                      # new terminal, same account
        self.assertEqual((len(eng2.entries), eng2.session_entries, len(eng2.realized)), (1, 1, 1))
        p, a = trade(eng2, mkt2); kills(self, eng2, p, a, mkt2.quote, "session entry cap")
        eng3, mkt3 = inv.open(pol, new_session=True)                                    # explicit, journaled
        p, a = trade(eng3, mkt3); eng3.execute(p, a, mkt3.quote)
        self.assertEqual(eng3.exposure_state(), "SELLABLE")
        eng3.clock.sleep(130); px, ax = trade(eng3, mkt3, "EXIT"); eng3.execute(px, ax, mkt3.quote)
        eng4, mkt4 = inv.open(pol, new_session=True)
        p, a = trade(eng4, mkt4); kills(self, eng4, p, a, mkt4.quote, "daily entry cap")   # day cap not reset

    def test_reservation_cannot_be_bypassed_by_restart_while_settling(self):
        inv = Invocations(fill_lag=50)
        eng, mkt = inv.open()
        p, a = trade(eng, mkt); c = eng.execute(p, a, mkt.quote)
        self.assertEqual(eng.orders[c]["state"], "SETTLING")
        with self.assertRaises(GovernanceRefusal): inv.open()                           # EAR-0024: fills still lag
        inv.v.fill_lag = 0
        eng2, _ = inv.open()                                                             # recovers by positive report
        self.assertEqual(eng2.journal.of_type("AMBIGUOUS_RESOLVED")[-1]["body"]["finding"], "FOUND_ON_RECOVERY")
        self.assertEqual((eng2.ledger.cash, eng2.ledger.held_btc), (inv.v.cash, inv.v.btc))
        self.assertEqual(len(eng2.entries), 1)                                           # entry still counted

    def test_lost_or_replaced_journal_is_refused(self):
        inv = Invocations()
        eng, mkt = inv.open()
        run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        shutil.rmtree(os.path.dirname(eng.journal.path))                                 # state lost
        with self.assertRaises(GovernanceRefusal) as e: inv.open()
        self.assertTrue(any("absent from this journal" in f for f in e.exception.failures))

    def test_journal_bound_to_one_account(self):                         # EAR-0022: by continuity, not by id hash
        inv = Invocations()
        eng, mkt = inv.open()
        run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        other = FakeAlpaca(account_id="another-account")                 # same folder, different account
        with self.assertRaises(GovernanceRefusal) as e: inv.open(venue=other)
        self.assertTrue(any("differs from the account bound" in f for f in e.exception.failures))    # EAR-0025


class G03_DustAndClosure(unittest.TestCase):
    def test_exact_flat_round_trip(self):
        inv = Invocations(); eng, mkt = inv.open()
        r = run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        c = r["closure"]
        self.assertEqual((r["milestone"], c["execution_sequence"], c["economic_closure"], c["entries_permitted"],
                          c["positive_entry_fill"], c["positive_exit_fill"], c["accounting_final"]),
                         ("ROUND_TRIP_COMPLETED", "COMPLETED_EXACT_FLAT", "EXACT_FLAT", "yes", "yes", "yes", "no"))

    def test_residual_dust_is_not_closure_and_blocks_entry(self):
        eng, br, clk, mkt, _ = make(fee_rate=F("0.0025"), fee_in_btc=True)
        r = run_mode_a(eng, mkt, lambda p: p.approval_token)
        c = r["closure"]
        self.assertEqual((r["milestone"], c["execution_sequence"], c["economic_closure"], c["operationally_closed"]),
                         ("ROUND_TRIP_EXECUTED_RESIDUAL_DUST", "COMPLETED_WITH_RESIDUAL_DUST",
                          "RESIDUAL_DUST_NOT_ECONOMICALLY_CLOSED", "no"))
        eng.acknowledge_dust("founder DUST_ACK")
        p = entry(eng, mkt); a = eng.approve(p, p.approval_token)
        kills(self, eng, p, a, mkt.quote, "not flat before entry (DUST)")

    def test_unresolved_and_open_exposure_distinguished(self):
        eng, br, clk, mkt, _ = make(default="timeout_lost")
        go_stub(eng, mkt, entry(eng, mkt))
        self.assertEqual(eng.closure()["economic_closure"], "UNRESOLVED_EXPOSURE")
        eng2, br2, clk2, mkt2, _ = make()
        go_stub(eng2, mkt2, entry(eng2, mkt2))
        c = eng2.closure()
        self.assertEqual((c["economic_closure"], c["execution_sequence"], c["positive_entry_fill"]),
                         ("OPEN_EXPOSURE", "INCOMPLETE", "yes"))


if __name__ == "__main__":
    unittest.main()


class Step9_TargetedVerification(unittest.TestCase):
    def test_concurrent_invocation_refused(self):
        inv = Invocations()
        broker, _ = OT.paper_broker(CRED, connection_factory=inv.v.factory)
        pol = freeze_policy_from_account("500", "500", ASSET)
        e1 = MA.build_engine(pol, broker, Mkt(inv.clk, inv.v), inv.root, lock=True, attested_account="PAFAKE", home=inv.home, report_path=inv.report)
        with self.assertRaises(GovernanceRefusal) as e:                                  # EAR-0025: the domain lock
            MA.build_engine(pol, broker, Mkt(inv.clk, inv.v), inv.root, lock=True, attested_account="PAFAKE", home=inv.home, report_path=inv.report)     # second terminal
        self.assertTrue(any("authority is held" in f for f in e.exception.failures))
        MA.release_lock(e1.lock_path)
        e2 = MA.build_engine(pol, broker, Mkt(inv.clk, inv.v), inv.root, lock=True, attested_account="PAFAKE", home=inv.home, report_path=inv.report)
        MA.release_lock(e2.lock_path)

    def test_lock_released_when_authority_refused(self):
        inv = Invocations(submit_fault="lost")
        eng, mkt = inv.open(); p, a = trade(eng, mkt); eng.execute(p, a, mkt.quote)
        broker, _ = OT.paper_broker(CRED, connection_factory=inv.v.factory)
        pol = freeze_policy_from_account("500", "500", ASSET)
        for _ in range(2):                                                               # refused, not locked out
            with self.assertRaises(GovernanceRefusal):
                MA.build_engine(pol, broker, Mkt(inv.clk, inv.v), inv.root, lock=True, attested_account="PAFAKE", home=inv.home, report_path=inv.report)

    def test_alternate_journal_directory_cannot_bypass(self):
        inv = Invocations(); eng, mkt = inv.open()
        run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        inv.root = tempfile.mkdtemp()                                                    # Founder points elsewhere
        with self.assertRaises(GovernanceRefusal) as e: inv.open()
        self.assertTrue(any("another paper state root is registered" in f for f in e.exception.failures))  # EAR-0024
        broker, _ = OT.paper_broker(CRED, connection_factory=inv.v.factory)              # re-registration is gone
        with self.assertRaises(GovernanceRefusal) as e:                                  # (EAR-0025): handover only
            MA.build_engine(freeze_policy_from_account("500", "500", ASSET), broker, Mkt(inv.clk, inv.v), inv.root,
                            attested_account="PAFAKE", home=inv.home, report_path=inv.report, register_root=True)
        self.assertTrue(any("re-registration is not supported" in f for f in e.exception.failures))

    def test_delayed_fee_posting_is_recorded_as_drift(self):
        inv = Invocations(); eng, mkt = inv.open()
        run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)
        inv.v.cash -= F("0.09")                                                          # end-of-day fee posts
        eng2, _ = inv.open()
        d = eng2.journal.of_type("STATE_DRIFT_SINCE_LAST_RECONCILE")[-1]["body"]
        self.assertEqual((d["cash_delta"], d["btc_delta"]), ("-0.09", "0"))
        self.assertEqual(eng2.ledger.cash, inv.v.cash)                                    # broker authoritative
        self.assertEqual(eng2.closure()["accounting_final"], "no")

    def test_btc_fee_drift_leaves_dust_that_blocks_entry(self):
        inv = Invocations(); eng, mkt = inv.open()
        p, a = trade(eng, mkt); eng.execute(p, a, mkt.quote)
        eng.clock.sleep(130); px, ax = trade(eng, mkt, "EXIT"); eng.execute(px, ax, mkt.quote); eng.closure()
        inv.v.btc += F("0.00001")                                                        # residual after posting
        eng2, mkt2 = inv.open()
        self.assertEqual(eng2.exposure_state(), "DUST")
        p, a = trade(eng2, mkt2); kills(self, eng2, p, a, mkt2.quote, "not flat before entry (DUST)")
