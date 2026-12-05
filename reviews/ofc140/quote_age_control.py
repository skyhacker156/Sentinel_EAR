import json, unittest
from unittest.mock import patch
import test_b_gated_d11r as x
class Late(x.Gate):
    def runTest(self):
        path, digest = self.release()
        qt = next(v["json"] for k,v in self.fx["fixtures"].items() if "/latest/quotes" in k)
        qtime = x.P._quotes(qt)["BTC/USD"]["t_ns"]
        limit = int(x.freeze("3000","3000",x.ASSET).freshness_s)*10**9
        clock=[qtime+limit-100_000_000]
        get=x.T.alpaca_asset_get
        def receive(*args):
            result=get(*args)
            clock[0]+=200_000_000
            return result
        before=self.registry()
        with patch.object(x.B,"_now",lambda:clock[0]), patch.object(x.T,"alpaca_asset_get",receive):
            rc=self.main(path,digest)
        verdict=json.loads(self.report().read_bytes())["verdict"]
        print(f"limit_ns={limit} age_at_return_ns={clock[0]-qtime} verdict={verdict} rc={rc} registry_changed={self.registry()!=before}")
        self.assertGreater(clock[0]-qtime,limit)
        self.assertEqual(verdict,"PREFLIGHT_PASS")
        self.assertNotEqual(self.registry(),before)
x.setUpModule()
try: unittest.main(argv=["control","Late.runTest"],exit=False)
finally: x.tearDownModule()
