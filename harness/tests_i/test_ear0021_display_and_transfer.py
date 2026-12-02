"""EAR-0021: (F02) the approval screen shows every field the Founder approves; (VI) an authorization cannot be
transferred to a changed proposal. Offline; stub broker."""
import dataclasses, unittest

from helpers import make, NS
from test_radar import universe, NOW
from test_broker_lifecycle import entry, exitp, go, kills
from sl_pt_001i.radar import scan
from sl_pt_001i.terminal import render
from sl_pt_001i.lifecycle import GovernanceRefusal


class ApprovalScreen(unittest.TestCase):
    def flat(self, s):
        return " ".join(x.strip() for x in s.splitlines())

    def test_buy_proposal_shows_required_fields(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt)
        s = render(eng, scan(*universe(), NOW), p)
        f = self.flat(s)
        for want in ("[PROPOSAL] BUY", "BTC/USD @ limit", "est. taker fee", "half-spread",          # instrument, side, q, L, cost
                     f"R8 cap ${eng.policy.max_btc_notional}", f"R7 cap ${eng.policy.max_buy_reservation}",  # max exposure
                     "SIGNAL: NONE \u2014 OPERATIONAL TEST", "decision bar",                                      # signal and evidence
                     "approval expires", "(R21)",                                                    # expiry
                     p.proposal_id, "single use",                                                    # identity
                     eng.policy.digest(),                                                            # policy digest
                     "[RECONCILE] authority"):                                                       # reconciliation
            self.assertIn(want, f)
        self.assertTrue(all(len(l) <= 96 for l in s.splitlines()))

    def test_exit_proposal_shows_no_new_exposure(self):
        eng, br, clk, mkt, _ = make()
        go(eng, mkt, entry(eng, mkt))
        px = exitp(eng, mkt)
        f = self.flat(render(eng, scan(*universe(), NOW), px))
        self.assertIn("[PROPOSAL] EXIT", f); self.assertIn("no new exposure", f); self.assertIn(px.proposal_id, f)


class AuthorizationTransfer(unittest.TestCase):
    def test_authorization_cannot_move_to_a_changed_proposal(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt)
        a = eng.approve(p, p.approval_token)
        changed = dataclasses.replace(p, q=p.q * 2)                  # same everything except quantity
        self.assertNotEqual(changed.proposal_id, p.proposal_id)
        self.assertNotEqual(changed.approval_token, p.approval_token)
        eng.record_proposal(changed)
        kills(self, eng, changed, a, mkt.quote, "bound to a different proposal")
        self.assertEqual(br.calls, [])
        with self.assertRaises(GovernanceRefusal):                  # the original token does not approve the change
            eng.approve(changed, p.approval_token)
        with self.assertRaises(GovernanceRefusal):                  # and the killed authorization is spent
            eng.execute(p, a, mkt.quote)
        self.assertEqual(br.calls, [])

    def test_approval_cannot_be_extended(self):
        eng, br, clk, mkt, _ = make()
        p = entry(eng, mkt)
        clk.sleep(eng.policy.approval_window_s + 1)
        with self.assertRaises(GovernanceRefusal):
            eng.approve(p, p.approval_token)
        later = dataclasses.replace(p, created_ns=clk())             # re-dating is a NEW proposal, new token
        self.assertNotEqual(later.approval_token, p.approval_token)


class AccountBodyHash(unittest.TestCase):
    def test_account_response_hash_not_recorded(self):
        import hashlib, json
        import preflight_fixture as PF
        from test_transport_preflight import NoSocket, fx_transport
        from sl_pt_001i import preflight as PRE
        fx = PF.build()
        key, spec = next((k, v) for k, v in fx["fixtures"].items() if k.endswith("/v2/account"))
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        rec = [r for r in rep["responses"] if r["url"].endswith("/v2/account")]
        self.assertEqual(len(rec), 1); self.assertTrue(rec[0]["sha256"].startswith("OMITTED"))
        self.assertEqual(rep["verdict"], "PREFLIGHT_PASS")
        others = [r for r in rep["responses"] if not r["url"].endswith("/v2/account")]
        self.assertTrue(others and all(len(r["sha256"]) == 64 for r in others if r["class"] == "OK"))


if __name__ == "__main__":
    unittest.main()
