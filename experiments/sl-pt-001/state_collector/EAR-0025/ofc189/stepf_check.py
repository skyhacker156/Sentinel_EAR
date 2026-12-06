"""OFC-189 Step F local checks (read-only; no credentials, no network, no writes).

    pre  : before the founder authorizes an FD-STEP-F digest, and again immediately before Step F.
    post : immediately after the one Step F attempt: verifies the operational renewal with the accepted reader
           against the LOCAL journal and private provenance, and prints the 300 s D13 handoff deadline.

Run from <clone>\\harness:
    py -3.12 -B -E -s <this file> pre  --d11r-report <preflight_report.json> --out <planned new folder> [--home <dir>]
    py -3.12 -B -E -s <this file> post --d11r-report <preflight_report.json> --release-sha256 <hex> --out <folder> [--home <dir>]

Prints PASS/FAIL lines, counts, public digests and UTC times only; never a private path, commitment, account
identifier or credential. Exit 0 = all PASS, 1 = any FAIL (malformed local state fails closed), 2 = usage.
Evidence limits: the live credential-to-account binding is established by Step F itself; X2 (exact policy
reproduction from live cash/equity) and raw eligibility are enforced by Step F's code and evidenced here only
through its renewal, journal and receipt; the marker file cannot count historical consumptions.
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
D15R_RELEASE = "72647316f7b814288a5db960cacc280e9f03ed9c33d33b36a9a31010f37e79c1"   # OFC-189: closed PASS
HANDOFF_S = 300
STATE_SUBDIR = "sl_pt_001i_state_paper"
TRADING = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "AMBIGUOUS", "LEDGER_HALT", "NOT_SENT",
           "REJECTED")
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
    ap.add_argument("mode", choices=("pre", "post"))
    ap.add_argument("--home")
    ap.add_argument("--d11r-report", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--release-sha256")
    a = ap.parse_args(argv)
    if (a.mode == "post") != bool(a.release_sha256):
        ap.error("post needs --release-sha256")
    results = []

    def check(name, ok, detail=""):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
        return bool(ok)

    def done():
        failed = results.count(False)
        print(f"STEPF_{a.mode.upper()}_CHECK {'PASS' if not failed else 'FAIL'}  checks={len(results)} failed={failed}")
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
    out = Path(a.out).resolve()
    inside = rc_r == 0 and (out == Path(top).resolve() or Path(top).resolve() in out.parents)
    check("evidence folder is outside the clone", not inside)
    if a.mode == "pre":
        check("evidence folder does not exist yet (Step F creates it)", not out.exists())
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
    check("binding key present", (H / "key" / "binding.key").is_file())
    root, commit_reg = reg["paper"].get("root"), reg["paper"].get("commitment")
    check("paper state root registered (no new registration)", isinstance(root, str) and root != "")
    receipt = reg["d11_receipts"].get(D11R)
    check("D11R receipt equals the registered paper commitment (values kept private)",
          isinstance(receipt, str) and isinstance(commit_reg, str) and receipt != "" and commit_reg != ""
          and hmac.compare_digest(receipt, commit_reg))
    check("authority lock absent (private home)", not (H / "authority.lock").exists())

    jdir = Path(root) / STATE_SUBDIR if isinstance(root, str) and root else None
    try:
        J = [json.loads(x) for x in (jdir / "journal.jsonl").read_bytes().splitlines() if x.strip()]
    except (OSError, ValueError, TypeError):
        J = []
    check("account journal present and parseable", bool(J))
    try:
        seq_ok = all(isinstance(r, dict) and r.get("seq") == i for i, r in enumerate(J))
        chain_ok = bool(J) and seq_ok and J[0].get("prev") == GENESIS and PP._chain_ok(J, GENESIS)
    except (KeyError, TypeError, AttributeError):
        seq_ok = chain_ok = False
    check("journal seq contiguous and hash chain intact", chain_ok)
    if not chain_ok:
        return done()
    closed = {r["body"].get("coid") for r in J if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    open_orders = {r["body"].get("coid") for r in J if r["type"] == "SEND_INTENT"} - closed
    check("no unresolved order and no ledger halt in the journal",
          not open_orders and not any(r["type"] == "LEDGER_HALT" for r in J), f"unresolved={len(open_orders)}")
    check("journal state lock absent", not (jdir / "state.lock").exists())
    d15 = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
           and r["body"].get("release_sha256") == D15R_RELEASE]
    check("D15R closure continuity: exactly one marker for the closed D15R release", len(d15) == 1)
    if len(d15) == 1:
        later = [r["type"] for r in J[d15[0] + 1:] if r["type"] in TRADING]
        check("no trading event since the D15R marker", not later, f"events={len(later)}")
    d13 = [r for r in J if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") == "D13_ONE_ROUND_TRIP"]
    check("no D13 attempt in the journal yet (first round trip)", not d13)

    try:
        data = Path(a.d11r_report).read_bytes()
    except OSError:
        data = b""
    check("D11R report is the accepted file (SHA-256)", hashlib.sha256(data).hexdigest() == D11R)
    try:
        pp = (json.loads(data) or {}).get("proposed_policy") or {}
        policy = PP.policy_from_fields(pp.get("fields") or {})
        pol_ok = pp.get("digest") == POLICY and policy.digest() == POLICY
    except Exception:
        policy, pol_ok = None, False
    check("adopted policy digest reproduces from the D11R report (D2R)", pol_ok)

    if a.mode == "pre":
        print("NOTE  Step F itself enforces raw eligibility and X2 (exact policy from live cash/equity); it refuses "
              "with 'exact adopted policy fields changed' if X2 fails -- that is a STOP (no refreeze)")
        return done()

    h = a.release_sha256
    check("release digest well formed", len(h) == 64 and set(h) <= HEX)
    check("release marker file present (cannot count historical consumptions)", (H / "releases" / f"{h}.consumed").is_file())
    idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
           and r["body"].get("scope") == "STEP_F_RENEWAL_GET_ONLY" and r["body"].get("release_sha256") == h]
    check("exactly one Step F journal marker for this release", len(idx) == 1)
    if len(idx) != 1:
        return done()
    m = J[idx[0]]["body"]
    check("marker binds candidate, tree, policy, D11R and experiment",
          (m.get("candidate_commit"), m.get("candidate_tree"), m.get("policy_digest"), m.get("d11r_report_sha256"),
           m.get("experiment_id")) == (CANDIDATE, TREE, POLICY, D11R, EXPERIMENT))
    after = J[idx[0] + 1:]
    check("zero trading events from the Step F marker to the journal end", not [r for r in after if r["type"] in TRADING])
    rf = out / PP.RENEWAL_FILE
    try:
        doc = PP.verify_renewal(out, provenance=jdir / "f3_operational_provenance", journal=J,
                                expected={"commit": CANDIDATE, "tree": TREE, "policy_digest": POLICY,
                                          "d11r_report_sha256": D11R, "experiment_id": EXPERIMENT,
                                          "stage": "STEP_F", "side": "BUY"})
        ver = None
    except Exception as e:                      # accepted reader: policy, sizing, freshness, gates, S11, linkage
        doc, ver = None, type(e).__name__ + ": " + str(e)[:120]
    check("renewal verifies (accepted reader: X2 policy, eligibility projection, sizing, freshness, R7/R8/R12, "
          "flat/reconciled, local journal + private provenance linkage)", doc is not None, ver or "")
    if doc is None:
        return done()
    check("renewal belongs to this release", doc["release"]["sha256"] == h)
    check("renewal journal marker is this Step F marker", doc["journal"]["stepf_marker_seq"] == idx[0])
    rsha = hashlib.sha256(rf.read_bytes()).hexdigest()
    rc = reg["d11_receipts"].get(rsha)
    check("renewal has a private receipt equal to the registered commitment",
          isinstance(rc, str) and isinstance(commit_reg, str) and rc != "" and hmac.compare_digest(rc, commit_reg))
    oldest = min(int(doc["observation"]["received_utc_ns"]), int(doc["quote"]["t_ns"]))
    print(f"INFO  renewal SHA-256: {rsha}")
    print(f"INFO  account cash={doc['account']['cash']} equity={doc['account']['equity']}  "
          f"q={doc['feasibility']['q']} L={doc['feasibility']['L']} R={doc['feasibility']['R']}")
    print(f"INFO  evidence time (oldest of quote/metadata): {utc(oldest)}  "
          f"D13 admission deadline (H={HANDOFF_S} s): {utc(oldest + HANDOFF_S * 10**9)}  now: {utc(time.time_ns())}")
    return done()


if __name__ == "__main__":
    sys.exit(main())
