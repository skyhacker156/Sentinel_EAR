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

# Directive §5 / Strike I-4 §5: representative longitudinal record with admissibility controls.
# A is mechanical; B and C are EXAMPLE PLACEHOLDERS, not genuine AI output. Market data synthetic.
from sl_pt_001i import longitudinal as LG
t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                      connection_factory=fixture_factory(fx["fixtures"], []))
outrep = PRE.run_outcomes(t, int(fx["outcomes_now_ns"]), rep)
pop = rep["population_record"]; cut = int(pop["information_cutoff_ns"]); pkg = rep["information_package_digest"]
dl = int(rep["longitudinal_record"]["decision_deadline_ns"])
assessed = [m["symbol"] for m in pop["members"] if m["status"] in ("RANKED", "EXCLUDED")]
EXPO = "PLACEHOLDER: model training data and prior chat context not controlled; web access not recorded"
refs = [{"ref": "Sentinel_EAR:experiments/sl-pt-001/SL-PT-001_Strike_I-2_Return_Claude_2026-11-28.md "
                "(52 bps taker round trip vs 30-min volatility)", "digest": "8bd1cb0"},
        {"ref": "Sentinel_SITF:SL-MI-002 incremental intelligence value memo", "digest": "2606c92"}]
B = LG.manual_assessment("B", "EXAMPLE_PLACEHOLDER (not a genuine AI assessment)", cut + 120 * NS,
                         {s: {"stance": "FAVOR" if s in ("SOL/USD", "ETH/USD") else "NEUTRAL",
                              "rationale": "placeholder: fresh read of the common package"} for s in assessed},
                         [{"kind": "COMMON_PACKAGE", "digest": pkg}], EXPO, model={"identity": "UNSPECIFIED (placeholder)"})
C = LG.manual_assessment("C", "EXAMPLE_PLACEHOLDER (not a genuine AI assessment)", cut + 240 * NS,
                         {s: {"stance": "AVOID" if s == "USDT/USD" else ("FAVOR" if s == "AVAX/USD" else "NEUTRAL"),
                              "rationale": "placeholder: cites cost-burden history"} for s in assessed},
                         [{"kind": "COMMON_PACKAGE", "digest": pkg}] + [{"kind": "SENTINEL_HISTORY", "digest": r["digest"]} for r in refs],
                         EXPO, history_refs=refs, model={"identity": "UNSPECIFIED (placeholder)"})
LATE = LG.manual_assessment("B", "EXAMPLE_PLACEHOLDER", cut + 14 * 60 * NS, {"BTC/USD": {"stance": "FAVOR", "rationale": "late"}},
                            [{"kind": "COMMON_PACKAGE", "digest": pkg}], EXPO)
lrec = LG.longitudinal_record(pop, [LG.conventional_assessment(pop, pkg), B, C], pkg, dl)
late = LG.longitudinal_record(pop, [LG.conventional_assessment(pop, pkg), LATE], pkg, dl)
dump("sample_longitudinal_record_FIXTURE.json", lrec)
dump("sample_longitudinal_record_LATE_B_FIXTURE.json", late)
dump("sample_outcome_report_FIXTURE.json", dict(outrep, source="OFFLINE_FIXTURE"))
dump("sample_longitudinal_tally_FIXTURE.json", LG.descriptive_tally(lrec, outrep["comparison_outcome_record"]))
print("longitudinal sample:", lrec["longitudinal_id"][:12], "late B:", late["comparators"]["B"]["admissibility"])

# Strike I-4 Part 2: attended Mode A over the offline FAKE Alpaca HTTP venue (real response shapes, synthetic values)
import tempfile as _tf
from fake_alpaca import FakeAlpaca
from helpers import Clock
from sl_pt_001i import order_transport as OT
from sl_pt_001i.lifecycle import Engine as _Engine, Quote as _Quote, freeze_policy_from_account as _freeze
from sl_pt_001i.ledger import Ledger as _Ledger
from sl_pt_001i.journal import Journal as _Journal
from sl_pt_001i.terminal import run_terminal_mode_a as _run
v = FakeAlpaca(bid="90000.105", ask="90010.553", fill_lag=1)
br_, _t = OT.paper_broker({"APCA-API-KEY-ID": "FAKE", "APCA-API-SECRET-KEY": "FAKE"}, connection_factory=v.factory)
clk_ = Clock()
class _M:
    def quote(self): return _Quote(v.bid, v.ask, clk_() - 2 * NS)
    def bar_t(self): return T0
    def sleep(self, s): clk_.sleep(s)
pol_ = _freeze("500", "500", {"min_order_size": "0.0001", "min_trade_increment": "0.0001", "price_increment": "0.01"})
e_ = _Engine(_Ledger(0), _Journal(os.path.join(_tf.mkdtemp(), "j.jsonl")), br_, pol_, clk_, _M().bar_t)
e_.venue_label = "FAKE ALPACA (offline HTTP shapes)"; e_.resume_authority(); e_.open_session(None)
lines_ = []
def _read(prompt):
    return "APPROVE " + e_.journal.of_type("PROPOSAL")[-1]["body"]["proposal_id"][:12]
res_ = _run(e_, _M(), {"coverage": {"eligible": 1, "valid": 1, "fraction": 1.0, "rejected_future_observations": 0},
                       "result": "NOT_RUN", "shortlist": [], "population": []}, _read, lines_.append)
res_["journal_types"] = [x["type"] for x in e_.journal.records]; res_["venue_orders"] = v.orders
res_["venue_requests"] = [{"method": r["method"], "target": r["target"]} for r in v.requests]
dump("sample_mode_a_FAKE_ALPACA.json", res_)
with open(os.path.join(out, "sample_terminal_mode_a_FAKE_ALPACA.txt"), "w", newline="\n") as f:
    f.write("\n".join(lines_) + "\n")
print("fake alpaca mode A:", res_["milestone"], res_["closure"]["exposure_state"])

# Strike I-7: a ten-minute observation grid over a SCRIPTED SYNTHETIC market (one fixture per grid point;
# SOL/USD spread widened at slot 2, ETH/USD quote stale at slot 3). Illustrates the record only.
from sl_pt_001i import observe as OB
NOW = int(fx["now_ns"]); fxs = {}
for k in range(11):
    fxs.update(PF.build(now=NOW + k * 60 * NS)["fixtures"])
qk = [k for k in fxs if "/latest/quotes?symbols=" in k]
base = {s: dict(q) for k in qk for s, q in fxs[k]["json"]["quotes"].items()}
clock = {"t": NOW}


def market(t):
    k = (t - NOW) // (60 * NS)
    for key in qk:
        for s, q in fxs[key]["json"]["quotes"].items():
            q.update(base[s]); q["t"] = PF.iso(t - 2 * NS)
            mid = (q["bp"] + q["ap"]) / 2
            if s == "SOL/USD" and k == 1:
                q["bp"], q["ap"] = mid * 0.996, mid * 1.004
            if s == "ETH/USD" and k == 2:
                q["t"] = PF.iso(t - 60 * NS)


def sleep(s):
    clock["t"] += int(s * NS); market(clock["t"])


market(NOW)
t = ReadOnlyTransport({"APCA-API-KEY-ID": "OFFLINE-DUMMY-KEY", "APCA-API-SECRET-KEY": "OFFLINE-DUMMY-SECRET"},
                      connection_factory=fixture_factory(fxs, []))
shown = []
osumm, osnaps = OB.run_observation(t, lambda: clock["t"], sleep, say=lambda x: None,
                                   on_snapshot=lambda k, r, s_, sn, txt: shown.append(txt),
                                   source="OFFLINE_FIXTURE (scripted synthetic market)")
osumm["source"] = "OFFLINE_FIXTURE (scripted synthetic market)"
dump("sample_observation_session_report_FIXTURE.json", osumm)
with open(os.path.join(out, "sample_observation_display_FIXTURE.txt"), "w", newline="\n") as f:
    f.write("\n".join(shown) + "\n")
print("observation sample:", osumm["completed_observations"], "slots,", len(osumm["entries_into_qualifying"]), "entries")
