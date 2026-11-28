"""Regenerate Strike I-1/I-2 representative samples (SYNTHETIC data, STUB broker). Run: python -B tests_i/make_samples.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from helpers import make, T0, NS
from test_radar import universe, NOW
from test_replay_record import quote_series
from sl_pt_001i.radar import scan
from sl_pt_001i.opportunity import opportunity_record, population_record, observe_outcomes, ReplayFeed
from sl_pt_001i.terminal import run_terminal_mode_a

out = os.path.join(HERE, "results"); os.makedirs(out, exist_ok=True)
def dump(name, obj):
    with open(os.path.join(out, name), "w", newline="\n") as f:
        json.dump(obj, f, indent=2, sort_keys=True, default=str); f.write("\n")

assets, bars, _ = universe()
T = T0 + 270 * 60 * NS + 10 * NS
feed = ReplayFeed(bars, quote_series(bars)); feed.advance(T)
r = scan(assets, {s: feed.bars(s) for s in bars}, {s: feed.quote(s) for s in bars}, T)
dump("sample_scan_SYNTHETIC.json", r)
pr = population_record(r, "SYNTHETIC_TEST", T, limitations=["synthetic fixture; not market data", "horizons not frozen",
                                                           "thresholds exploratory"])
dump("sample_scan_population_SYNTHETIC.json", pr)
feed.advance(T + 30 * 60 * NS)
dump("sample_scan_population_outcomes_SYNTHETIC.json", observe_outcomes(pr, feed, T))
if r["shortlist"]:
    dump("sample_opportunity_record_SYNTHETIC.json",
         opportunity_record(r, r["shortlist"][0], "SYNTHETIC_TEST", T, limitations=["synthetic fixture"]))

eng, br, clk, mkt, d = make()
lines = []
def read(prompt):
    p = eng.journal.of_type("PROPOSAL")[-1]["body"]["proposal_id"]
    return "APPROVE " + p[:12]
res = run_terminal_mode_a(eng, mkt, scan(*universe(), NOW), read, lines.append)
with open(os.path.join(out, "sample_terminal_mode_a_STUB.txt"), "w", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
res["journal_types"] = [x["type"] for x in eng.journal.records]; res["journal_verified"] = eng.journal.verify()
dump("sample_mode_a_STUB.json", res)
print("scan:", r["result"], "ranked", len(r["ranked"]), "population", len(r["population"]))
print("mode A:", res["closure"]["operationally_closed"], res["elapsed_s"], "s;", res["journal_types"])

# Strike I-3: offline pre-flight report and read-only scan (fixture), as the Founder's first genuine output would look
import preflight_fixture as PF
from sl_pt_001i import preflight as PRE
from sl_pt_001i.transport import ReadOnlyTransport, fixture_factory
from sl_pt_001i.terminal import render_snapshot
fx = PF.build()
t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                      connection_factory=fixture_factory(fx["fixtures"], []))
dump("sample_preflight_report_FIXTURE.json", dict(PRE.run_check(t, int(fx["now_ns"]), fx["probe_coid"]), source="OFFLINE_FIXTURE"))
t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                      connection_factory=fixture_factory(fx["fixtures"], []))
rep, sc = PRE.run_scan(t, int(fx["now_ns"]))
dump("sample_scan_report_FIXTURE.json", dict(rep, source="OFFLINE_FIXTURE"))
with open(os.path.join(out, "sample_terminal_snapshot_FIXTURE.txt"), "w", newline="\n") as f:
    f.write(render_snapshot(sc, int(fx["now_ns"]), "OFFLINE_FIXTURE") + "\n")
print("preflight fixture:", "written")
