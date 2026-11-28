"""Regenerate the Strike I-1 representative samples (synthetic data only). Run: python -B tests_i/make_samples.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from helpers import make
from test_radar import universe, NOW
from sl_pt_001i.radar import scan
from sl_pt_001i.opportunity import opportunity_record
from sl_pt_001i.operational import run_mode_a

out = os.path.join(HERE, "results"); os.makedirs(out, exist_ok=True)
r = scan(*universe(), NOW)
with open(os.path.join(out, "sample_scan_SYNTHETIC.json"), "w", newline="\n") as f:
    json.dump(r, f, indent=2, sort_keys=True, default=str); f.write("\n")
rec = opportunity_record(r, r["shortlist"][0], "SYNTHETIC_TEST", NOW - 5 * 10**9,
                         limitations=["synthetic fixture; not market data", "horizons not frozen"])
with open(os.path.join(out, "sample_opportunity_record_SYNTHETIC.json"), "w", newline="\n") as f:
    json.dump(rec, f, indent=2, sort_keys=True, default=str); f.write("\n")
eng, br, clk, mkt, d = make()
res = run_mode_a(eng, mkt, approve=lambda p: p.approval_token, hold_s=120)
res["journal_types"] = [x["type"] for x in eng.journal.records]
res["journal_verified"] = eng.journal.verify()
with open(os.path.join(out, "sample_mode_a_STUB.json"), "w", newline="\n") as f:
    json.dump(res, f, indent=2, sort_keys=True, default=str); f.write("\n")
print("scan:", r["result"], [c["symbol"] for c in r["shortlist"]])
print("mode A:", res["closure"]["operationally_closed"], res["elapsed_s"], "s;", res["journal_types"])
