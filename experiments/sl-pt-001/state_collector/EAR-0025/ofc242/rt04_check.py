"""OFC-242 RT04 successor (FD-SESSION-2 pre-consumption readiness) (FD-SESSION-1 one-use session transition) (FD-AUTH-1 single START + FD-MKT-1 5 bp BUY headroom) local checks — read-only; no credentials, network or writes.

Modes (run from <successor clone>\\harness with py -3.12 -B -E -s):
  pre        --d11r-report F --predecessor P --out STEPF_DIR            before the RT04 Step F record / Step F
  stepf-post --d11r-report F --predecessor P --out STEPF_DIR --release-sha256 H     right after Step F
  admit      --d11r-report F --predecessor P --renewal STEPF_DIR --stepf-release-sha256 H   before / at START
  post       --d11r-report F --predecessor P --renewal STEPF_DIR --release-sha256 H --out START_DIR   after START
Optional --home; --at-utc-ns is for offline validation only.

Prints PASS/FAIL, counts, public digests, UTC times and latency only. Exit 0 = PASS, 1 = FAIL (fails closed), 2 = usage.
Limits: the successor code itself re-checks every gate (admission, raw eligibility, X2, deadlines, cap); a PASS here is
not current account evidence; no fill or flatness is guaranteed; FD-C-3 certification stays unattainable.
"""
import argparse
import hashlib
import hmac
import json
from fractions import Fraction
import os
import subprocess
import sys
import time
from pathlib import Path

CANDIDATE = "760790b9cba94fe1cabaadd8e2d19ef3a5975724"     # OFC-242 receipt-bound successor
TREE = "fa3a97c8caa7089c27167c769a1354a1d90ce638"
POLICY = "700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352"
D11R = "988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997"
EXPERIMENT = "SLPT001-P21-RT04"
D15R_RELEASE = "72647316f7b814288a5db960cacc280e9f03ed9c33d33b36a9a31010f37e79c1"
PREDECESSOR_CLOSURE = "82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1"   # RT03 START NO_ENTRY
PREDECESSOR_RELEASE = "3e583c71cdedaa123bbf7708e669045296963f7046d27c5a7edbad48100dc7c9"   # RT03 FD-D13S
SESSION_TRANSITION = "FD-SESSION-1"
HEADROOM_BPS = "5"                                                                            # FD-MKT-1
CAP_CEILING = "15.00"                                                                         # FD-C-7R
HANDOFF_S = 300
STATE_SUBDIR = "sl_pt_001i_state_paper"
TRADING = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "AMBIGUOUS", "LEDGER_HALT", "NOT_SENT",
           "REJECTED")
FORBIDDEN_AFTER_RENEWAL = {"SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "P21_PAPER_EXPERIMENT",
                           "P21_FEASIBILITY", "LEDGER_HALT", "AMBIGUOUS"}
D13_SCOPES = ("D13_ONE_ROUND_TRIP", "D13S_SINGLE_START_ROUND_TRIP")
HEX = set("0123456789abcdef")


def default_home():
    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA")
        return os.path.join(base, "SentinelEAR") if base else None
    return os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear")


def utc(ns):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ns // 10**9))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("pre", "stepf-post", "admit", "post"))
    ap.add_argument("--home")
    ap.add_argument("--d11r-report", required=True)
    ap.add_argument("--predecessor", required=True, help="the RT03 START closure folder (NO_ENTRY)")
    ap.add_argument("--out")
    ap.add_argument("--renewal")
    ap.add_argument("--release-sha256")
    ap.add_argument("--stepf-release-sha256")
    ap.add_argument("--at-utc-ns", type=int, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    need = {"pre": ("out",), "stepf-post": ("out", "release_sha256"), "admit": ("renewal", "stepf_release_sha256"),
            "post": ("renewal", "release_sha256", "out")}[a.mode]
    if not all(getattr(a, k) for k in need):
        ap.error(f"{a.mode} needs " + ", ".join("--" + k.replace("_", "-") for k in need))
    now = a.at_utc_ns or time.time_ns()
    results = []

    def check(name, ok, detail=""):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
        return bool(ok)

    def done():
        failed = results.count(False)
        print(f"SUCC_{a.mode.upper().replace('-', '_')}_CHECK {'PASS' if not failed else 'FAIL'}  "
              f"checks={len(results)} failed={failed}")
        return 0 if not failed else 1

    def git(*x):
        r = subprocess.run(["git", *x], capture_output=True, text=True)
        return r.returncode, r.stdout.strip()
    rc_h, head = git("rev-parse", "HEAD")
    rc_t, tree = git("rev-parse", "HEAD^{tree}")
    rc_s, status = git("status", "--porcelain", "--untracked-files=all", "--ignored")
    rc_r, top = git("rev-parse", "--show-toplevel")
    check("running commit is the successor candidate", rc_h == 0 and head == CANDIDATE)
    check("running tree is the successor tree", rc_t == 0 and tree == TREE)
    check("checkout fully clean (tracked, untracked and ignored)", rc_s == 0 and status == "")
    check("no inherited PYTHONPATH/PYTHONHOME/PYTHONSTARTUP and user site disabled",
          not any(os.environ.get(k) for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"))
          and sys.flags.ignore_environment and sys.flags.no_user_site)
    harness = Path.cwd().resolve()
    check("working directory is the clone's harness folder", (harness / "sl_pt_001i" / "p21_paper.py").is_file())
    for label, p in (("predecessor folder", a.predecessor), ("renewal folder", a.renewal), ("evidence folder", a.out)):
        if p:
            q = Path(p).resolve()
            check(f"{label} is outside the clone", rc_r == 0 and Path(top).resolve() not in (q, *q.parents))
    if a.mode in ("pre",):
        check("Step F evidence folder does not exist yet", not Path(a.out).exists())
    if a.mode == "admit":
        pass
    if not all(results):
        return done()
    sys.path.insert(0, str(harness))
    from sl_pt_001i import p21_paper as PP
    from sl_pt_001i.journal import GENESIS
    check("harness modules load from this clone only", Path(PP.__file__).resolve().parent == harness / "sl_pt_001i")

    H = Path(a.home or default_home() or "")
    try:
        reg = json.loads((H / "registry" / "registry.json").read_bytes())
        ok = isinstance(reg, dict) and isinstance(reg.get("d11_receipts"), dict) and isinstance(reg.get("paper"), dict)
    except (OSError, ValueError):
        reg, ok = None, False
    check("private registry present and well formed", ok)
    reg = reg if ok else {"d11_receipts": {}, "paper": {}}
    root, commit_reg = reg["paper"].get("root"), reg["paper"].get("commitment")
    same = lambda v: isinstance(v, str) and isinstance(commit_reg, str) and v != "" and hmac.compare_digest(v, commit_reg)
    check("paper state root registered (no new registration)", isinstance(root, str) and root != "")
    check("binding key present", (H / "key" / "binding.key").is_file())
    check("D11R receipt equals the registered commitment (values kept private)", same(reg["d11_receipts"].get(D11R)))
    check("authority lock absent (private home)", not (H / "authority.lock").exists())
    jdir = Path(root) / STATE_SUBDIR if isinstance(root, str) and root else None
    try:
        J = [json.loads(x) for x in (jdir / "journal.jsonl").read_bytes().splitlines() if x.strip()]
        chain_ok = bool(J) and all(isinstance(r, dict) and r.get("seq") == i for i, r in enumerate(J)) \
            and J[0].get("prev") == GENESIS and PP._chain_ok(J, GENESIS)
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        J, chain_ok = [], False
    check("journal present, seq contiguous and hash chain intact", chain_ok)
    if not chain_ok:
        return done()
    check("journal state lock absent", not (jdir / "state.lock").exists())
    closed = {r["body"].get("coid") for r in J if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    check("no unresolved order and no ledger halt",
          not ({r["body"].get("coid") for r in J if r["type"] == "SEND_INTENT"} - closed)
          and not any(r["type"] == "LEDGER_HALT" for r in J))
    try:
        data = Path(a.d11r_report).read_bytes()
        pp = (json.loads(data) or {}).get("proposed_policy") or {}
        pol_ok = hashlib.sha256(data).hexdigest() == D11R and pp.get("digest") == POLICY \
            and PP.policy_from_fields(pp.get("fields") or {}).digest() == POLICY
    except Exception:
        pol_ok = False
    check("D11R report is the accepted file and the D2R policy reproduces", pol_ok)
    check("D15R closure continuity (one marker for the closed D15R release)",
          len([r for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("release_sha256") == D15R_RELEASE]) == 1)

    # predecessor continuity (history read, never changed)
    d13 = [r for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") in D13_SCOPES]
    pred_ok, pred = False, None
    try:
        pred = PP.verify_predecessor(J if a.mode != "post" else J[:_pred_end(J, PP, a.predecessor) + 1],
                                     a.predecessor, PREDECESSOR_CLOSURE, "0" * 64, EXPERIMENT)
        pred_ok = pred["release"]["sha256"] == PREDECESSOR_RELEASE
    except Exception as e:
        print(f"      predecessor: {type(e).__name__}: {str(e)[:100]}")
    check("predecessor is the RT03 START NO_ENTRY closure, re-verified against this journal", pred_ok)
    if not pred_ok:
        return done()
    if a.mode != "post":
        check("no D13 attempt after the predecessor (RT01 manual + RT02, RT03 START only)",
              len(d13) == 3 and d13[-1]["body"].get("scope") == "D13S_SINGLE_START_ROUND_TRIP")
        # prospective entry capacity for the ONE RT04 entry, from this journal, by the engine's own counting rules
        try:
            pol = PP.policy_from_fields(json.loads(Path(a.d11r_report).read_bytes())["proposed_policy"]["fields"])
            cap = capacity(J, now, pol)
        except Exception as e:
            cap = None
            print(f"      capacity: {type(e).__name__}: {str(e)[:100]}")
        check("FD-SESSION-1 transition not yet used (one-use)", cap is not None and not cap["transitions"])
        check("prospective rolling 24 h entries leave room for one entry (R19 6/24 h)",
              cap is not None and cap["day"] + 1 <= pol.max_entries_per_day)
        check("daily loss stop not reached (R20)", cap is not None and cap["loss"] > -pol.daily_loss_stop)
        if cap is not None:
            print(f"INFO  current session SESSION_OPEN seq {cap['session_seq']} end {cap['session_end'] or 'none'}: "
                  f"{cap['session']}/{pol.max_entries_per_session} counted entries"
                  + (" (exhausted: RT04 requires the FD-SESSION-1 transition)" if cap["session"] >= pol.max_entries_per_session else ""))
            print(f"INFO  rolling 24 h entries {cap['day']}/{pol.max_entries_per_day}  24 h realized {cap['loss']}  "
                  f"(stop {-pol.daily_loss_stop}); after the transition the RT04 session starts at 0/{pol.max_entries_per_session}")

    expected = {"commit": CANDIDATE, "tree": TREE, "policy_digest": POLICY, "d11r_report_sha256": D11R,
                "experiment_id": EXPERIMENT, "stage": "STEP_F", "side": "BUY"}
    if a.mode == "pre":
        print("NOTE  Step F enforces raw eligibility and X2 itself ('exact adopted policy fields changed' = STOP)")
        return done()

    if a.mode == "stepf-post":
        h = a.release_sha256
        check("release marker file present (presence only)", (H / "releases" / f"{h}.consumed").is_file())
        idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
               and r["body"].get("scope") == "STEP_F_RENEWAL_GET_ONLY" and r["body"].get("release_sha256") == h]
        check("exactly one RT04 Step F marker for this release", len(idx) == 1
              and J[idx[0]]["body"].get("experiment_id") == EXPERIMENT if idx else False)
        renewal_dir = a.out
    else:
        renewal_dir = a.renewal
    rfile = Path(renewal_dir) / PP.RENEWAL_FILE
    rsha = hashlib.sha256(rfile.read_bytes()).hexdigest() if rfile.is_file() else ""
    check("renewal receipt equals the registered commitment", same(reg["d11_receipts"].get(rsha)))

    if a.mode in ("stepf-post", "admit"):
        try:
            doc = PP.verify_renewal(renewal_dir, provenance=jdir / "f3_operational_provenance", journal=J,
                                    expected=expected,
                                    **({"max_age_ns": HANDOFF_S * 10**9, "now_ns": now} if a.mode == "admit" else {}))
            err = ""
        except Exception as e:
            doc, err = None, type(e).__name__ + ": " + str(e)[:120]
        check("renewal verifies (accepted reader" + (", 300 s handoff now" if a.mode == "admit" else "") + ")",
              doc is not None, err)
        if doc is None:
            return done()
        if a.mode == "admit":
            h = a.stepf_release_sha256
            check("renewal belongs to the named RT04 Step F release", doc["release"]["sha256"] == h)
            later = sorted({r["type"] for r in J[doc["journal"]["head_seq"] + 1:] if r["type"] in FORBIDDEN_AFTER_RENEWAL})
            check("renewal not superseded or used", not later, ",".join(later))
        oldest = min(int(doc["observation"]["received_utc_ns"]), int(doc["quote"]["t_ns"]))
        print(f"INFO  renewal SHA-256 {rsha}  cash={doc['account']['cash']} equity={doc['account']['equity']} "
              f"R={doc['feasibility']['R']}")
        print(f"INFO  START admission deadline {utc(oldest + HANDOFF_S * 10**9)}  now {utc(now)}  "
              f"seconds remaining {(oldest + HANDOFF_S * 10**9 - now) // 10**9}")
        return done()

    # post: the single-START attempt
    h = a.release_sha256
    check("release marker file present (presence only)", (H / "releases" / f"{h}.consumed").is_file())
    idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
           and r["body"].get("scope") == "D13S_SINGLE_START_ROUND_TRIP" and r["body"].get("release_sha256") == h]
    check("exactly one START attempt for this release, and exactly four D13 attempts in total",
          len(idx) == 1 and len(d13) == 4 and d13[-1]["seq"] == (idx[0] if idx else -1))
    if len(idx) != 1:
        return done()
    m = J[idx[0]]["body"]
    check("START marker binds candidate, tree, policy, D11R, experiment, renewal, predecessor, SINGLE_START, 5 bp",
          (m.get("candidate_commit"), m.get("candidate_tree"), m.get("policy_digest"), m.get("d11r_report_sha256"),
           m.get("experiment_id"), m.get("renewal_sha256"), m.get("predecessor_closure_sha256"), m.get("authorization"),
           m.get("entry_limit_headroom_bps"))
          == (CANDIDATE, TREE, POLICY, D11R, EXPERIMENT, rsha, PREDECESSOR_CLOSURE, "SINGLE_START", HEADROOM_BPS))
    tr = [r for r in J if r["type"] == "SESSION_OPEN" and r["body"].get("transition")]
    tb = tr[0]["body"] if len(tr) == 1 else {}
    check("FD-SESSION-1: exactly one transition, immediately before the START marker, bound to release, RT04, RT03",
          len(tr) == 1 and tr[0]["seq"] == idx[0] - 1 and m.get("session_transition") == SESSION_TRANSITION
          and (tb.get("transition"), tb.get("release_sha256"), tb.get("experiment_id"), tb.get("predecessor_closure_sha256"))
          == (SESSION_TRANSITION, h, EXPERIMENT, PREDECESSOR_CLOSURE)
          and isinstance(m.get("session_end_utc"), str) and tb.get("end_ns") == str(PP._utc_ns(m["session_end_utc"])))
    sess_buys = [r for r in J[idx[0]:] if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"]
    check("at most one counted entry in the RT04 session", len(sess_buys) <= 1)
    print(f"INFO  FD-SESSION-1 SESSION_OPEN seq {tr[0]['seq'] if tr else '-'}  end {m.get('session_end_utc')}  "
          f"session entries {len(sess_buys)}")
    try:
        doc = PP.verify_closure(a.out, journal=J, expected={"commit": CANDIDATE, "tree": TREE, "experiment_id": EXPERIMENT})
        lat = PP.verify_latency(a.out, journal=J)
        err = ""
    except Exception as e:
        doc, lat, err = None, None, type(e).__name__ + ": " + str(e)[:120]
    check("closure and latency verify against the local journal (accepted readers)", doc is not None, err)
    if doc is None:
        return done()
    R = J[doc["journal"]["anchor_seq"]:doc["journal"]["end_seq"] + 1]
    approvers = {r["body"].get("approver") for r in R if r["type"] == "AUTHORIZATION"}
    check("every authorization is machine-issued under this START (none claimed as human)",
          approvers <= {f"SINGLE_START:{h}"})
    st = [r["body"] for r in R if r["type"] == "P21_START_AUTHORITY"]
    check("one START authority record with zero human order prompts and 5 bp headroom",
          len(st) == 1 and st[0].get("human_order_prompts") == 0 and st[0].get("release_sha256") == h
          and st[0].get("entry_limit_headroom_bps") == HEADROOM_BPS)
    check("at most one entry order", len([o for o in doc["orders"] if o["request"]["side"] == "buy"]) <= 1)
    from fractions import Fraction
    from sl_pt_001i.lifecycle import ceil_to
    buys = [r["body"] for r in R if r["type"] == "PROPOSAL" and r["body"].get("side") == "BUY"]
    sent = [r["body"] for r in R if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"]
    # FD-C-7R cap evidence: the cap bound in the START marker equals the START authority's, lies in (0, 15.00], and
    # bounds every recorded BUY reservation (a cap refusal records no BUY proposal at all)
    cap = m.get("max_buy_reservation_usd")
    cap_ok = (isinstance(cap, str) and len(st) == 1 and st[0].get("max_buy_reservation_usd") == cap
              and PP.RESERVATION.fullmatch(cap) is not None and 0 < Fraction(cap) <= Fraction(CAP_CEILING))
    check("cap evidence: marker cap == START authority cap, within (0, 15.00], bounds every BUY reservation",
          cap_ok and all(Fraction(b["R"]) <= Fraction(cap) for b in buys))
    # FD-MKT-1 audit: at most one BUY proposal, at ceil(proposal ask * (1 + 5 bp)) on the adopted grid; any SENT BUY
    # used exactly that L and was marketable at send. Zero proposals is legitimate only as a recorded pre-proposal
    # refusal (cap, deadline, R7/R8, unresolved order) with nothing sent and a NO_ENTRY outcome.
    inc = PP.policy_from_fields(json.loads(Path(a.d11r_report).read_bytes())["proposed_policy"]["fields"]).price_increment
    pid_L = {b["proposal_id"]: Fraction(b["L"]) for b in buys}
    refused = [r["body"] for r in R if r["type"] == "P21_PROPOSAL_REFUSED" and r["body"].get("side") == "BUY"]
    if buys:
        mkt_ok = (len(buys) == 1
                  and Fraction(buys[0]["L"]) == ceil_to(Fraction(buys[0]["quote"]["ask"]) * Fraction(10005, 10000), inc)
                  and all(Fraction(x["request"]["limit_price"]) == pid_L.get(x["proposal_id"])
                          and Fraction(x["refreshed_quote"]["ask"]) <= pid_L.get(x["proposal_id"]) for x in sent))
    else:
        mkt_ok = bool(refused) and not sent and doc["outcome"]["classification"] == "NO_ENTRY"
    check("FD-MKT-1: one BUY at ceil(ask x 1.0005), sent only if marketable; or a recorded pre-proposal refusal",
          mkt_ok)
    print(f"INFO  START cap {cap}  BUY proposals {len(buys)}  BUY sent {len(sent)}  BUY refusals {len(refused)}")
    for b in refused:
        print("INFO  BUY refusal " + "; ".join(str(x)[:90] for x in b.get("failures", []))[:200])
    for b in buys:
        print(f"INFO  BUY proposal ask {b['quote']['ask']}  L {b['L']}  R {b['R']}  sent {bool(sent)}"
              + (f"  send ask {sent[0]['refreshed_quote']['ask']}" if sent else ""))
    o = doc["outcome"]
    print(f"INFO  classification {o['classification']}  certified {o['certified']}  blockers {o['certification_blockers']}")
    print(f"INFO  bought {o['bought_btc']} sold {o['sold_btc']} venue-reported net {o['venue_reported_net_btc']} "
          f"unattributed {o['unattributed_shortfall']} unresolved {len(o['unresolved'])}")
    for row in lat["orders"]:
        print("INFO  latency " + json.dumps({k: v for k, v in row.items() if k != "coid"}, sort_keys=True))
    print(f"INFO  closure SHA-256 {hashlib.sha256((Path(a.out) / PP.CLOSURE_FILE).read_bytes()).hexdigest()}")
    if o["classification"] not in ("ROUND_TRIP_COMPLETED_FLAT", "EXITED_PENDING_ATTRIBUTION", "NO_ENTRY"):
        print("NOTE  requires separate founder disposition (residual / unresolved); no automatic action")
    return done()


def capacity(J, now, pol):
    """The engine's restore rules: BUY SEND_INTENTs not closed NOT_SENT count (canceled ZERO IOCs included), the
    session count runs after the latest SESSION_OPEN; rolling 24 h entries and realized P&L at `now`."""
    not_sent = {r["body"].get("coid") for r in J if r["type"] == "NOT_SENT"}
    opens = [r for r in J if r["type"] == "SESSION_OPEN"]
    mark = opens[-1]["seq"] if opens else -1
    buys = [r for r in J if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"
            and r["body"].get("coid") not in not_sent]
    day_ns = 86_400 * 10**9
    return {"session": len([r for r in buys if r["seq"] > mark]), "session_seq": mark,
            "session_end": opens[-1]["body"].get("end_ns") if opens else "",
            "day": len([r for r in buys if int(r["body"]["t_intent_ns"]) > now - day_ns]),
            "loss": sum((Fraction(r["body"]["pnl"]) for r in J if r["type"] == "ROUND_CLOSED"
                         and int(r["body"]["t_ns"]) > now - day_ns), Fraction(0)),
            "transitions": [r["seq"] for r in opens if r["body"].get("transition")]}


def _pred_end(J, PP, folder):
    """In post mode the successor follows the predecessor; verify the predecessor against the journal as it stood at
    its own terminal anchor (verify_predecessor requires it to be the latest attempt)."""
    data, _ = PP._read(Path(folder), PP.CLOSURE_FILE)
    return json.loads(data)["journal"]["end_seq"]


if __name__ == "__main__":
    sys.exit(main())
