"""Offline self-test for ofc041_run06_closure_verifier.py (synthetic venue only; no network, no credentials).

    python3.12 -I -B ofc041_run06_closure_verifier_selftest.py <accepted pin>/harness

Drives the pinned engine through the existing synthetic Alpaca test venue to produce genuine journals and Run 06
artifact folders for each outcome, then asserts the verifier's exit code. Prints SELFTEST PASS n/n.
"""
import io
import json
import shutil
import sys
import tempfile
from contextlib import redirect_stdout
from dataclasses import asdict
from pathlib import Path

H = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(H), str(H / "tests_i")]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from sl_pt_001i import lifecycle as lc, preflight as PRE                      # noqa: E402
from sl_pt_001i.journal import Journal                                       # noqa: E402
from sl_pt_001i.ledger import Ledger                                         # noqa: E402
from sl_pt_001i.operational import run_mode_a                                # noqa: E402
from sl_pt_001i import order_transport as OT                                 # noqa: E402
from test_i4_execution import FakeAlpaca, Clock, Mkt, CRED                   # noqa: E402
import ofc041_run06_closure_verifier as V                                    # noqa: E402

ASSET = {"min_order_size": "0.00001676", "min_trade_increment": "0.000000001", "price_increment": "0.000000001"}
SMOKE, RUN = "mode_a_smoke_2026-12-04T130000Z_aaaaaa", "mode_a_run_2026-12-04T131000Z_bbbbbb"


def build(approve_factory):
    root = Path(tempfile.mkdtemp())
    for n in V.HISTORICAL:
        (root / n).mkdir()
    state = root / "sl_pt_001i_state_paper"; state.mkdir()
    v = FakeAlpaca(cash="3000", bid="60000", ask="60118.31")
    broker, _ = OT.paper_broker(CRED, connection_factory=v.factory)
    clk = Clock(); mkt = Mkt(clk, v)
    base = lc.freeze_policy_from_account("3000", "3000", ASSET, minimum_profile=lc.CONSERVATIVE_PROFILE)
    pol = lc.HeadroomPolicy(**asdict(base), proposal_bid_headroom_bps=20)
    eng = lc.Engine(Ledger(lc.Fraction(0)), Journal(str(state / "journal.jsonl")), broker, pol, clk, mkt.bar_t)
    eng.resume_authority()
    eng.journal.append("ACCOUNT_BINDING_CHECK", {"outcome": "PASS"})          # D15R smoke invocation
    report = root.parent / (root.name + "_report.json")
    report.write_text(json.dumps({"proposed_policy": {"digest": pol.digest(),
                                                      "fields": {"proposal_bid_headroom_bps": 20}}}))
    rsha = PRE.hashlib.sha256(report.read_bytes()).hexdigest()
    (root / SMOKE).mkdir()
    PRE.write_artifacts(str(root / SMOKE), {"smoke_result.json": {"policy_digest": pol.digest(), "milestone": "SMOKE_DECLINED"},
                                            "smoke_terminal.txt": "x\n",
                                            "journal_snapshot.jsonl": (state / "journal.jsonl").read_text(encoding="utf-8")})
    eng.journal.append("ACCOUNT_BINDING_CHECK", {"outcome": "PASS"})          # Run 06 invocation
    res = run_mode_a(eng, mkt, approve_factory(eng, v, pol), fill_wait_s=1)
    res["journal_types"] = [r["type"] for r in eng.journal.records]; res["journal_verified"] = eng.journal.verify()
    res.update(policy_digest=pol.digest(), preflight_report_sha256=rsha, state_journal=state.name)
    (root / RUN).mkdir()
    PRE.write_artifacts(str(root / RUN), {"run_result.json": res, "run_terminal.txt": "x\n",
                                          "journal_snapshot.jsonl": (state / "journal.jsonl").read_text(encoding="utf-8")})
    return root, report, pol.digest(), res["milestone"]


def verify(root, report, digest, *extra):
    out = io.StringIO()
    with redirect_stdout(out):
        code = V.main(["--harness", str(H), "--root", str(root), "--report", str(report), "--digest", digest, *extra])
    return code, out.getvalue()


def approve_all(eng, v, pol):
    return lambda p: p.approval_token


def decline_all(eng, v, pol):
    return lambda p: ""


def decline_exit(eng, v, pol):
    return lambda p: p.approval_token if p.side == "BUY" else ""


def bid_drops_past_headroom(eng, v, pol):
    def approve(p):
        if p.side == "BUY":
            v.bid = pol.minimum_send_bid(p.quote.bid) - pol.price_increment
        return p.approval_token
    return approve


cases, passed = [], 0


def case(name, cond, detail=""):
    global passed
    cases.append(name); passed += bool(cond)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else "  " + detail[-600:]))


r, rep, d, m = build(approve_all)
code, out = verify(r, rep, d)
case("round trip completed -> 0", code == 0 and m == "ROUND_TRIP_COMPLETED" and "RUN06 VERIFIED: ROUND_TRIP_COMPLETED" in out, out)
case("no coid/venue id printed", "SL1I-" not in out and "venue_id" not in out, out)
snap = r / RUN / "journal_snapshot.jsonl"
b = bytearray(snap.read_bytes()); b[-5] ^= 1; snap.write_bytes(bytes(b))
code, out = verify(r, rep, d)
case("tampered snapshot -> STOP", code == 1 and "manifest" in out, out)

r, rep, d, m = build(bid_drops_past_headroom)
code, out = verify(r, rep, d)
case("headroom refusal NO_ENTRY -> 0 with D-2 evidence", code == 0 and m == "NO_ENTRY" and "exceeds adopted proposal-to-send headroom" in out
     and "refreshed_bid" in out and "minimum_send_bid" in out and "bid_move_bp" in out, out)
code, out = verify(r, rep, "0" * 64)
case("wrong digest -> STOP", code == 1, out)
code, out = verify(r, rep, d, "--report-sha256", "f" * 64)
case("wrong report sha -> STOP", code == 1, out)
code, out = verify(r, rep, d, "--expect-hashes", json.dumps({"run_result.json": "0" * 64}))
case("console hash mismatch -> STOP", code == 1 and "founder console" in out, out)
(r / "mode_a_run_2026-12-04T140000Z_cccccc").mkdir()
code, out = verify(r, rep, d)
case("extra run folder -> STOP", code == 1 and "run history" in out, out)

r, rep, d, m = build(decline_all)
code, out = verify(r, rep, d)
case("founder decline NO_ENTRY -> 0", code == 0 and m == "NO_ENTRY" and '"declined": 1' in out, out)
shutil.rmtree(r / SMOKE)
code, out = verify(r, rep, d)
case("missing D15R smoke prefix -> STOP", code == 1, out)

r, rep, d, m = build(decline_exit)
code, out = verify(r, rep, d)
case("EXIT declined after BUY fill -> INCIDENT 2", code == 2 and "RUN06 INCIDENT CLASSIFIED" in out and "SELLABLE" in out, out)

print(f"SELFTEST {'PASS' if passed == len(cases) else 'FAIL'} {passed}/{len(cases)}")
sys.exit(0 if passed == len(cases) else 1)
