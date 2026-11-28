import unittest
from helpers import *  # noqa (path setup)
from sl_pt_001.validate import build_header_artifact, check_bars_response as frozen
from sl_pt_001i.v1v2 import check_bars_response, v2_independent

H200 = build_header_artifact("1.1", 200, "OK", [("Content-Type", "application/json")])
GZIP = build_header_artifact("1.1", 200, "OK", [("Content-Encoding", "gzip")])
BAR = '{"t":"2026-11-27T02:20:00Z","o":1,"h":1,"l":1,"c":1,"v":0,"n":0,"vw":1}'


class V1V2(unittest.TestCase):
    def test_defect_reproduced_in_frozen_function(self):
        body = ('{"bars":{"ETH/USD":[' + BAR + ']},"next_page_token":null}').encode()
        r = frozen(H200, body)
        self.assertEqual((r["V1"], r["V2"]), ("FAIL", "NOT_EVALUATED"))      # seq-16 shape

    def test_corrected_v2_evaluated_when_v1_fails(self):
        cases = [
            (H200, ('{"bars":{"ETH/USD":[' + BAR + ']},"next_page_token":null}').encode(), "PASS"),   # symbol fail
            (H200, ('{"bars":{"ETH/USD":[' + BAR + ']},"next_page_token":"abc"}').encode(), "FAIL"),
            (H200, b"not json", "FAIL"),                                                             # unparseable
            (GZIP, ('{"bars":{"BTC/USD":[' + BAR + ']},"next_page_token":null}').encode(), "PASS"),  # encoding fail
            (H200, ('{"bars":{"BTC/USD":[{"t":"x"}]},"next_page_token":null}').encode(), "PASS"),     # missing keys
            (H200, b'{"bars":{"BTC/USD":[]}}', "FAIL"),                                               # token absent
        ]
        for h, b, v2 in cases:
            r = check_bars_response(h, b)
            self.assertEqual(r["V1"], "FAIL"); self.assertEqual(r["V2"], v2, b)
            self.assertIn(r["V2"], ("PASS", "FAIL"))

    def test_v1_pass_path_unchanged(self):
        body = ('{"bars":{"BTC/USD":[' + BAR + ']},"next_page_token":null}').encode()
        self.assertEqual(check_bars_response(H200, body), frozen(H200, body))

    def test_no_response_unchanged(self):
        r = check_bars_response(None, None)
        self.assertEqual((r["V1"], r["V2"], r["subreason"]), ("NOT_EVALUATED", "NOT_EVALUATED", "FETCH_FAILED"))
        self.assertEqual(v2_independent(None), "FAIL")


if __name__ == "__main__":
    unittest.main()
