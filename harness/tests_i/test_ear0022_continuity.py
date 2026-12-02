"""EAR-0022 falsifiers. F01: account continuity without any persisted account-derived value (fail closed when it
cannot be established). F03: the operational-test signal statement; the hold never authorizes an exit.
Offline: fake Alpaca HTTP venue, sockets disabled by construction of the fake."""
import glob, hashlib, json, os, shutil, tempfile, unittest

from helpers import Clock, bound_domain
from fake_alpaca import FakeAlpaca
from test_i4_execution import Mkt, CRED, ASSET
from test_radar import universe, NOW
from sl_pt_001i import order_transport as OT, mode_a as MA
from sl_pt_001i.journal import Journal, JournalError
from sl_pt_001i.lifecycle import GovernanceRefusal, freeze_policy_from_account, propose_entry
from sl_pt_001i.operational import run_mode_a
from sl_pt_001i.radar import scan
from sl_pt_001i.terminal import render

ACCT_ID, ACCT_NO = "acct-7f3e9c21-unique-id", "PAFAKE"


def venue(**kw):
    return FakeAlpaca(account_id=kw.pop("account_id", ACCT_ID), **kw)


class Runs:
    def __init__(self, v=None, root=None):
        self.v = v or venue(); self.root = root or tempfile.mkdtemp(); self.clk = Clock()
        self.home, self.report = bound_domain(self.v.account_id)              # EAR-0025: private test domain

    def open(self, v=None, root=None, register=False):
        v = v or self.v
        broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
        mkt = Mkt(self.clk, v)
        return MA.build_engine(freeze_policy_from_account("500", "500", ASSET), broker, mkt, root or self.root,
                               attested_account=ACCT_NO, home=self.home, report_path=self.report,
                               register_root=register), mkt

    def round_trip(self, eng, mkt):
        return run_mode_a(eng, mkt, lambda p: p.approval_token, query_wait_s=1, fill_wait_s=1)


def refused(test, fn, text):
    with test.assertRaises(GovernanceRefusal) as e:
        fn()
    test.assertTrue(any(text in f for f in e.exception.failures), e.exception.failures)


def continuity(eng):
    return eng.journal.of_type("CONTINUITY")[-1]["body"]


class FirstUse(unittest.TestCase):
    def test_no_orders_is_genesis(self):
        eng, _ = Runs().open()
        self.assertEqual((eng.authority, continuity(eng)), ("ACTIVE", {"status": "GENESIS", "anchors_verified": 0}))

    def test_unrelated_history_is_genesis(self):
        v = venue(); v.history = [{"id": "x-1", "client_order_id": "manual-1", "symbol": "ETH/USD", "status": "filled"}]
        eng, _ = Runs(v).open()
        self.assertEqual(continuity(eng)["status"], "GENESIS")

    def test_after_round_trip_continuity_is_established(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        eng2, _ = r.open()
        self.assertEqual(continuity(eng2), {"status": "ESTABLISHED", "anchors_verified": 2})


class Substitution(unittest.TestCase):
    def setUp(self):
        self.r = Runs(); eng, mkt = self.r.open(); self.r.round_trip(eng, mkt)
        self.coid = eng.journal.of_type("ORDER_ACK")[0]["body"]["coid"]

    def test_other_account_refused(self):                                # EAR-0025: refused by the binding first
        refused(self, lambda: self.r.open(v=venue(account_id="another")), "differs from the account bound")

    def test_same_venue_id_other_coid_refused(self):                     # same account id, different history:
        other = venue()                                                  # isolates the continuity check
        other.history = [{"id": "ord-0001", "client_order_id": "someone-else", "symbol": "BTC/USD", "status": "filled"},
                         {"id": "ord-0002", "client_order_id": "someone-else-2", "symbol": "BTC/USD", "status": "filled"}]
        refused(self, lambda: self.r.open(v=other), "account continuity not established")

    def test_same_coid_other_venue_id_refused(self):
        other = venue()
        other.history = [{"id": "ord-9999", "client_order_id": c, "symbol": "BTC/USD", "status": "filled"}
                         for c in (r["body"]["coid"] for r in Journal(self.journal_path()).of_type("ORDER_ACK"))]
        refused(self, lambda: self.r.open(v=other), "account continuity not established")

    def journal_path(self):
        return os.path.join(MA.state_dir_for(self.r.root, "paper"), "journal.jsonl")


class History(unittest.TestCase):
    def _break_history(self, v, how):
        orig = v.handle

        def handle(method, target, body):
            if method == "GET" and target.startswith("/v2/orders?") and "status=all" in target:
                if how == "error":
                    return 500, {"message": "internal"}
                return 200, [{"id": f"h{i}", "client_order_id": f"m{i}", "symbol": "BTC/USD", "status": "filled"}
                             for i in range(500)]
            return orig(method, target, body)
        v.handle = handle

    def test_inaccessible_history_refused_first_use(self):
        v = venue(); self._break_history(v, "error")
        refused(self, lambda: Runs(v).open(), "order history listing unavailable or truncated")

    def test_inaccessible_history_refused_after_orders(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        self._break_history(r.v, "error")
        refused(self, r.open, "order history listing unavailable or truncated")

    def test_truncated_history_refused(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        self._break_history(r.v, "truncated")
        refused(self, r.open, "order history listing unavailable or truncated")


class JournalStates(unittest.TestCase):
    def test_reset_refused(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        os.remove(eng.journal.path)
        refused(self, r.open, "absent from this journal")

    def test_stale_copy_refused_after_divergence(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        copy_root = tempfile.mkdtemp()
        shutil.copytree(os.path.dirname(eng.journal.path), MA.state_dir_for(copy_root, "paper"), dirs_exist_ok=True)
        eng2, mkt2 = r.open(); r.round_trip(eng2, mkt2)                           # original journal moves on
        refused(self, lambda: r.open(root=copy_root), "another paper state root is registered")   # EAR-0024 registry
        refused(self, lambda: r.open(root=copy_root, register=True), "re-registration is not supported")

    def test_corrupted_journal_refused(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        with open(eng.journal.path, "rb") as f:
            lines = f.read().splitlines(True)
        lines[3] = lines[3].replace(b'"type":"', b'"type":"X', 1)
        with open(eng.journal.path, "wb") as f:
            f.writelines(lines)
        with self.assertRaises(JournalError):
            r.open()

    def test_torn_last_line_refused(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt)
        with open(eng.journal.path, "ab") as f:
            f.write(b'{"seq": 99, "prev"')
        with self.assertRaises(ValueError):
            r.open()

    def test_legacy_account_tag_journal_refused(self):
        r = Runs()
        j = Journal(os.path.join(MA.state_dir_for(r.root, "paper"), "journal.jsonl"))
        j.append("ACCOUNT_BOUND", {"account_tag": "0123456789abcdef"})
        refused(self, r.open, "legacy account-derived tag")


class AmbiguousRestart(unittest.TestCase):
    def _trade(self, eng, mkt):
        eng.clock.sleep(1)
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
        eng.record_proposal(p); a = eng.approve(p, p.approval_token)
        return eng.execute(p, a, mkt.quote)

    def test_accepted_but_unseen_becomes_an_anchor(self):
        r = Runs(venue(submit_fault="send")); eng, mkt = r.open(); coid = self._trade(eng, mkt)
        self.assertIn(coid, eng.ambiguous)
        r.v.submit_fault = None
        eng2, _ = r.open()                                                        # recovered by positive report
        self.assertEqual(eng2.continuity_anchors(), {coid: "ord-0001"})   # EAR-0024: venue id kept
        refused(self, lambda: r.open(v=venue(account_id="another")), "differs from the account bound")   # EAR-0025

    def test_never_reached_venue_stays_refused(self):
        r = Runs(venue(submit_fault="lost")); eng, mkt = r.open(); coid = self._trade(eng, mkt)
        r.v.submit_fault = None
        for _ in range(2):
            refused(self, r.open, "unresolved AMBIGUOUS")


class ExistingState(unittest.TestCase):
    def test_existing_position_first_use_blocks_entry(self):
        from fractions import Fraction
        v = venue(); v.btc = Fraction("0.001")
        eng, mkt = Runs(v).open()
        self.assertEqual(eng.exposure_state(), "SELLABLE")
        res = run_mode_a(eng, mkt, lambda p: "no", query_wait_s=1, fill_wait_s=1)  # an EXIT is offered, declined
        self.assertEqual(res["entry_attempts"], 0)
        self.assertFalse([q for q in v.requests if q["method"] == "POST"])

    def test_open_order_refused(self):
        v = venue(); v.history = [{"id": "o-1", "client_order_id": "manual", "symbol": "BTC/USD", "status": "new"}]
        refused(self, lambda: Runs(v).open(), "open order")


class Privacy(unittest.TestCase):
    def test_no_account_identifier_persisted(self):
        r = Runs(); eng, mkt = r.open(); r.round_trip(eng, mkt); r.open()
        forbidden = [ACCT_ID, ACCT_NO]
        for x in (ACCT_ID, ACCT_NO):
            h = hashlib.sha256(x.encode()).hexdigest()
            forbidden += [h, h[:16], h[:12]]
        files = [p for p in glob.glob(os.path.join(r.root, "**", "*"), recursive=True) if os.path.isfile(p)]
        self.assertTrue(files)
        for p in files + [os.path.dirname(eng.journal.path)]:
            blob = p if os.path.isdir(p) else p + open(p, encoding="utf-8").read()
            for x in forbidden:
                self.assertNotIn(x, blob, p)
        self.assertEqual(os.path.basename(os.path.dirname(eng.journal.path)), "sl_pt_001i_state_paper")

    def test_offline_and_paper_state_never_share_a_folder(self):
        root = tempfile.mkdtemp()
        self.assertNotEqual(MA.state_dir_for(root, "offline"), MA.state_dir_for(root, "paper"))
        with self.assertRaises(ValueError):
            MA.state_dir_for(root, "live")


class OperationalTestStatement(unittest.TestCase):
    def test_signal_line_exact_and_console_safe(self):
        r = Runs(); eng, mkt = r.open()
        p = propose_entry("OPERATIONAL_TEST", mkt.quote(), mkt.bar_t(), eng.clock(), eng.ledger.cash_available, eng.policy)
        s = render(eng, scan(*universe(), NOW), p)
        self.assertIn("SIGNAL: NONE — OPERATIONAL TEST", s)
        s.encode("cp1252")                                          # the Windows ANSI code page can show it

    def test_hold_never_authorizes_exit(self):
        r = Runs(); eng, mkt = r.open()
        seen = []

        def approve(p):
            seen.append(p.side)
            return p.approval_token if p.side == "BUY" else "no"     # entry approved, every exit declined
        res = run_mode_a(eng, mkt, approve, query_wait_s=1, fill_wait_s=1)
        sells = [json.loads(q["body"]) for q in r.v.requests if q["method"] == "POST"]
        self.assertEqual([b["side"] for b in sells], ["buy"])          # no sell left the process
        self.assertIn("EXIT", seen); self.assertEqual(res["milestone"], "ROUND_TRIP_INCOMPLETE")
        self.assertEqual(eng.exposure_state(), "SELLABLE")


if __name__ == "__main__":
    unittest.main()
