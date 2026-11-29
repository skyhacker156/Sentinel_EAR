"""EAR-0020: no account identifier (raw or hashed) in any pre-flight artifact."""
import json, unittest

import preflight_fixture as PF
from test_transport_preflight import NoSocket, fx_transport
from sl_pt_001i import preflight as PRE


class NoAccountIdentifier(unittest.TestCase):
    def test_report_carries_no_account_identifier(self):
        fx = PF.build()
        acct = next(v["json"] for v in fx["fixtures"].values() if isinstance(v.get("json"), dict) and "account_number" in v["json"])
        t, _ = fx_transport(fx["fixtures"])
        with NoSocket():
            rep = PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"])
        text = json.dumps(rep, default=str)
        for v in (acct["id"], acct["account_number"], PRE._h(acct["id"]), PRE._h(acct["account_number"])):
            self.assertNotIn(v, text)
        self.assertNotIn("account_id", text); self.assertNotIn("account_number", text)
        self.assertTrue(rep["data"]["execution_readiness"]["account_binding_available"])   # binding still evidenced


if __name__ == "__main__":
    unittest.main()
