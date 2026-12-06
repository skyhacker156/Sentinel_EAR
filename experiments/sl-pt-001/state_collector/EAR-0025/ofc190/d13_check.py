"""OFC-190 D13 local checks (read-only; no credentials, no network, no writes).

    admit : after Step F post PASS, before creating the D13 record and again immediately before D13. Verifies the
            renewal with the accepted reader under the accepted 300 s handoff, and prints the seconds remaining.
    post  : immediately after the one D13 attempt. Verifies the closure projection against the LOCAL journal with
            the accepted reader and prints the classification and certification state.

Run from <clone>\\harness:
    py -3.12 -B -E -s <this file> admit --d11r-report <report> --stepf-release-sha256 <hex> --renewal <stepf folder>
    py -3.12 -B -E -s <this file> post  --d11r-report <report> --release-sha256 <hex> --renewal <stepf folder> --out <d13 folder>
    (optional --home <dir>; --at-utc-ns is for offline validation only and is never used by the founder)

Prints PASS/FAIL, counts, public digests and UTC times only. Exit 0 = all PASS, 1 = any FAIL (fails closed), 2 = usage.
Limits: the accepted D13 code itself re-checks admission, raw eligibility, X2 and both deadlines; a PASS here is not
current account evidence. FD-C-3 certification is not attainable in this candidate (no positive attributable fee
evidence writer); the expected filled outcome is uncertified. Nothing here guarantees an exit or flatness.
"""
import argparse
import hashlib
import hmac
import json
import os
import subprocess
import sys
import time
from pathlib import Path

CANDIDATE = "b4a9233d82a95e88a57b4c71674df6db783125f3"
TREE = "c2ffb0e5002c49ac2c510b3464835d470afa4754"
POLICY = "700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352"
D11R = "988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997"
EXPERIMENT = "SLPT001-P21-RT01"
D15R_RELEASE = "72647316f7b814288a5db960cacc280e9f03ed9c33d33b36a9a31010f37e79c1"
HANDOFF_S = 300
STATE_SUBDIR = "sl_pt_001i_state_paper"
TRADING = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "AMBIGUOUS", "LEDGER_HALT", "NOT_SENT",
           "REJECTED")
FORBIDDEN_AFTER_RENEWAL = {"SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "P21_PAPER_EXPERIMENT",
                           "P21_FEASIBILITY", "LEDGER_HALT", "AMBIGUOUS"}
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
    ap.add_argument("mode", choices=("admit", "post"))
    ap.add_argument("--home")
    ap.add_argument("--d11r-report", required=True)
    ap.add_argument("--renewal", required=True)
    ap.add_argument("--stepf-release-sha256")
    ap.add_argument("--release-sha256")
    ap.add_argument("--out")
    ap.add_argument("--at-utc-ns", type=int, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.mode == "admit" and not a.stepf_release_sha256 or a.mode == "post" and not (a.release_sha256 and a.out):
        ap.error("admit needs --stepf-release-sha256; post needs --release-sha256 and --out")
    now = a.at_utc_ns or time.time_ns()
    results = []

    def check(name, ok, detail=""):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
        return bool(ok)

    def done():
        failed = results.count(False)
        print(f"D13_{a.mode.upper()}_CHECK {'PASS' if not failed else 'FAIL'}  checks={len(results)} failed={failed}")
        return 0 if not failed else 1

    def git(*x):
        r = subprocess.run(["git", *x], capture_output=True, text=True)
        return r.returncode, r.stdout.strip()
    rc_h, head = git("rev-parse", "HEAD")
    rc_t, tree = git("rev-parse", "HEAD^{tree}")
    rc_s, status = git("status", "--porcelain", "--untracked-files=all", "--ignored")
    rc_r, top = git("rev-parse", "--show-toplevel")
    check("running commit is the accepted candidate", rc_h == 0 and head == CANDIDATE)
    check("running tree is the accepted tree", rc_t == 0 and tree == TREE)
    check("checkout fully clean (tracked, untracked and ignored)", rc_s == 0 and status == "")
    check("no inherited PYTHONPATH/PYTHONHOME/PYTHONSTARTUP and user site disabled",
          not any(os.environ.get(k) for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"))
          and sys.flags.ignore_environment and sys.flags.no_user_site)
    harness = Path.cwd().resolve()
    check("working directory is the clone's harness folder", (harness / "sl_pt_001i" / "p21_paper.py").is_file())
    for label, p in (("renewal folder", a.renewal), ("D13 evidence folder", a.out)):
        if p:
            q = Path(p).resolve()
            check(f"{label} is outside the clone", rc_r == 0 and Path(top).resolve() not in (q, *q.parents))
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
    check("paper state root registered", isinstance(root, str) and root != "")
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
    try:
        data = Path(a.d11r_report).read_bytes()
    except OSError:
        data = b""
    check("D11R report is the accepted file (SHA-256)", hashlib.sha256(data).hexdigest() == D11R)
    d15 = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("release_sha256") == D15R_RELEASE]
    check("D15R closure continuity (one marker for the closed D15R release)", len(d15) == 1)
    expected = {"commit": CANDIDATE, "tree": TREE, "policy_digest": POLICY, "d11r_report_sha256": D11R,
                "experiment_id": EXPERIMENT, "stage": "STEP_F", "side": "BUY"}
    rfile = Path(a.renewal) / PP.RENEWAL_FILE
    rsha = hashlib.sha256(rfile.read_bytes()).hexdigest() if rfile.is_file() else ""
    rc = reg["d11_receipts"].get(rsha)
    check("renewal has a private receipt equal to the registered commitment (values kept private)",
          isinstance(rc, str) and isinstance(commit_reg, str) and rc != "" and hmac.compare_digest(rc, commit_reg))

    if a.mode == "admit":
        h = a.stepf_release_sha256
        idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
               and r["body"].get("scope") == "STEP_F_RENEWAL_GET_ONLY" and r["body"].get("release_sha256") == h]
        check("exactly one Step F marker for the named FD-STEP-F release", len(idx) == 1)
        check("no D13 attempt in the journal yet (first round trip)",
              not [r for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") == "D13_ONE_ROUND_TRIP"])
        try:
            doc = PP.verify_renewal(a.renewal, provenance=jdir / "f3_operational_provenance", journal=J,
                                    expected=expected, max_age_ns=HANDOFF_S * 10**9, now_ns=now)
            err = ""
        except Exception as e:
            doc, err = None, type(e).__name__ + ": " + str(e)[:120]
        check("renewal admissible now (accepted reader incl. 300 s handoff, journal and provenance linkage)",
              doc is not None, err)
        if doc is None:
            return done()
        check("renewal belongs to the named Step F release and marker",
              doc["release"]["sha256"] == h and doc["journal"]["stepf_marker_seq"] == (idx[0] if idx else -1))
        later = sorted({r["type"] for r in J[doc["journal"]["head_seq"] + 1:] if r["type"] in FORBIDDEN_AFTER_RENEWAL})
        check("renewal not superseded or used (no later attempt, feasibility or trading record)", not later,
              ",".join(later))
        oldest = min(int(doc["observation"]["received_utc_ns"]), int(doc["quote"]["t_ns"]))
        left = (oldest + HANDOFF_S * 10**9 - now) // 10**9
        print(f"INFO  renewal SHA-256: {rsha}")
        print(f"INFO  admission deadline {utc(oldest + HANDOFF_S * 10**9)}  now {utc(now)}  seconds remaining {left}")
        return done()

    # post: closure of the one D13 attempt
    h = a.release_sha256
    check("release digest well formed", len(h) == 64 and set(h) <= HEX)
    check("release marker file present (cannot count historical consumptions)", (H / "releases" / f"{h}.consumed").is_file())
    idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
           and r["body"].get("scope") == "D13_ONE_ROUND_TRIP" and r["body"].get("release_sha256") == h]
    check("exactly one D13 attempt marker for this release, and no other D13 attempt",
          len(idx) == 1 and len([r for r in J if r["type"] == "P21_PAPER_EXPERIMENT"
                                 and r["body"].get("scope") == "D13_ONE_ROUND_TRIP"]) == 1)
    if len(idx) != 1:
        return done()
    m = J[idx[0]]["body"]
    check("attempt marker binds candidate, tree, policy, D11R, experiment and this renewal",
          (m.get("candidate_commit"), m.get("candidate_tree"), m.get("policy_digest"), m.get("d11r_report_sha256"),
           m.get("experiment_id"), m.get("renewal_sha256")) == (CANDIDATE, TREE, POLICY, D11R, EXPERIMENT, rsha))
    try:
        doc = PP.verify_closure(a.out, journal=J, expected={"commit": CANDIDATE, "tree": TREE, "experiment_id": EXPERIMENT})
        err = ""
    except Exception as e:
        doc, err = None, type(e).__name__ + ": " + str(e)[:120]
    check("closure verifies against the local journal (accepted reader: terminal anchor, projection, outcome)",
          doc is not None, err)
    if doc is None:
        return done()
    buys = [o for o in doc["orders"] if o["request"]["side"] == "buy"]
    check("at most one entry order (single entry, no top-up)", len(buys) <= 1, f"buy_orders={len(buys)}")
    o = doc["outcome"]
    print(f"INFO  classification {o['classification']}  certified {o['certified']}  blockers {o['certification_blockers']}")
    print(f"INFO  bought {o['bought_btc']}  sold {o['sold_btc']}  venue-reported net {o['venue_reported_net_btc']}  "
          f"unattributed shortfall {o['unattributed_shortfall']}  unresolved {len(o['unresolved'])}")
    print(f"INFO  {o['recorded_discrepancy_bound_btc']['scope']}")
    print(f"INFO  orders {len(doc['orders'])}  events {len(doc['events'])}  closure SHA-256 "
          f"{hashlib.sha256((Path(a.out) / PP.CLOSURE_FILE).read_bytes()).hexdigest()}")
    if o["classification"] not in ("ROUND_TRIP_COMPLETED_FLAT", "EXITED_PENDING_ATTRIBUTION", "NO_ENTRY"):
        print("NOTE  classification requires separate founder disposition (residual / unresolved); no automatic action")
    return done()


if __name__ == "__main__":
    sys.exit(main())
