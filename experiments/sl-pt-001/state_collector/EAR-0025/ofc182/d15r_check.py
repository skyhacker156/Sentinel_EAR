"""OFC-182 D15R local checks (read-only; no credentials, no network, no writes).

    pre  : before the founder issues or uses an FD-D15R release.
    post : after one released smoke run, against the same home, root and release digest.

Run from <clone>\\harness with Python 3.12:
    py -3.12 -B <this file> pre  --d11r-report <preflight_report.json> [--home <dir>]
    py -3.12 -B <this file> post --release-sha256 <hex> [--home <dir>]

Prints only booleans, counts and public digests. The registered root path is printed ONLY with --show-root (local
screen; do not publish it). Exit 0 = all checks PASS, 1 = any FAIL, 2 = usage. It never creates, modifies or deletes
a file: the private registry, key, journal and locks are read directly, never through code paths that may write.
"""
import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

CANDIDATE = "b4a9233d82a95e88a57b4c71674df6db783125f3"
TREE = "c2ffb0e5002c49ac2c510b3464835d470afa4754"
POLICY = "700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352"
D11R = "988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997"
STATE_SUBDIR = "sl_pt_001i_state_paper"
TRADING = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "AMBIGUOUS", "LEDGER_HALT")


def default_home():
    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA")
        return os.path.join(base, "SentinelEAR") if base else None
    return os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_journal(root):
    p = Path(root) / STATE_SUBDIR / "journal.jsonl"
    if not p.is_file():
        return None, p
    return [json.loads(line) for line in p.read_bytes().splitlines() if line.strip()], p


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("pre", "post"))
    ap.add_argument("--home")
    ap.add_argument("--d11r-report")
    ap.add_argument("--release-sha256")
    ap.add_argument("--show-root", action="store_true")
    a = ap.parse_args(argv)
    if (a.mode == "pre") != bool(a.d11r_report) or (a.mode == "post") != bool(a.release_sha256):
        ap.error("pre needs --d11r-report; post needs --release-sha256")
    sys.path.insert(0, os.getcwd())
    from sl_pt_001i import p21_paper as PP
    from sl_pt_001i.journal import GENESIS
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok)))
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
        return ok

    import subprocess
    git = lambda *x: subprocess.run(["git", *x], capture_output=True, text=True).stdout.strip()
    check("running commit is the accepted candidate", git("rev-parse", "HEAD") == CANDIDATE)
    check("running tree is the accepted tree", git("rev-parse", "HEAD^{tree}") == TREE)
    check("tracked files clean", git("status", "--porcelain", "--untracked-files=no") == "")

    home = a.home or default_home()
    reg_path = Path(home or "") / "registry" / "registry.json"
    reg = json.loads(reg_path.read_bytes()) if reg_path.is_file() else None
    check("private registry present", reg is not None)
    check("binding key present", (Path(home or "") / "key" / "binding.key").is_file())
    paper = (reg or {}).get("paper")
    check("paper state root registered (no first-use registration by the smoke)", bool(paper and paper.get("root")))
    root = paper.get("root") if paper else None
    if root and a.show_root:
        print(f"      registered root (LOCAL ONLY, do not publish): {root}")
    check("accepted D11R report has a private receipt", D11R in (reg or {}).get("d11_receipts", {}))
    check("authority lock absent", not (Path(home or "") / "authority.lock").exists())

    J, jpath = read_journal(root) if root else (None, None)
    check("account journal present under the registered root", J is not None)
    if J is not None:
        check("journal hash chain intact", bool(J) and J[0]["prev"] == GENESIS and PP._chain_ok(J, GENESIS))
        closed = {r["body"]["coid"] for r in J if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
        open_orders = {r["body"]["coid"] for r in J if r["type"] == "SEND_INTENT"} - closed
        check("no unresolved order in the journal", not open_orders, f"unresolved={len(open_orders)}")
        check("no ledger halt in the journal", not any(r["type"] == "LEDGER_HALT" for r in J))
        check("journal state lock absent", not (jpath.parent / "state.lock").exists())

    if a.mode == "pre":
        rp = Path(a.d11r_report)
        ok = rp.is_file() and sha(rp) == D11R
        check("D11R report is the accepted file (SHA-256)", ok)
        if ok:
            rep = json.loads(rp.read_bytes())
            pp = rep.get("proposed_policy") or {}
            try:
                pol = PP.policy_from_fields(pp.get("fields") or {})
                same = pp.get("digest") == POLICY and pol.digest() == POLICY and rep.get("verdict") == "PREFLIGHT_PASS"
            except Exception:
                same = False
            check("adopted policy digest reproduces from the D11R report (D2R)", same)
        print("NOTE  not checkable offline here (enforced later by Step F / PRE_START, not by the smoke): raw account "
              "eligibility and X2 exact policy reproduction from live cash/equity")
    else:
        h = a.release_sha256
        check("release digest well formed", len(h) == 64 and all(c in "0123456789abcdef" for c in h))
        check("release consumed exactly once (one-use marker present)",
              (Path(home or "") / "releases" / f"{h}.consumed").is_file())
        marks = [r for r in (J or []) if r["type"] == "P21_PAPER_EXPERIMENT"
                 and r["body"].get("scope") == "D15R_SMOKE_NON_SUBMITTING" and r["body"].get("release_sha256") == h]
        check("exactly one D15R marker for this release", len(marks) == 1)
        if len(marks) == 1:
            m = marks[0]
            check("marker binds candidate, policy and D11R basis",
                  m["body"].get("candidate_commit") == CANDIDATE and m["body"].get("policy_digest") == POLICY
                  and m["body"].get("d11r_report_sha256") == D11R)
            after = J[m["seq"]:]
            n = {t: sum(r["type"] == t for r in after) for t in ("PROPOSAL", "DECLINED") + TRADING}
            check("one BUY proposal recorded", n["PROPOSAL"] == 1)
            check("the proposal was DECLINED", n["DECLINED"] == 1)
            check("no order intent, acknowledgement, fill, authorization or ambiguity after the marker",
                  all(n[t] == 0 for t in TRADING), json.dumps({t: n[t] for t in TRADING}, sort_keys=True))
            check("sealed metadata observed for the proposal",
                  any(r["type"] == "P21_METADATA" and r["body"].get("stage") == "proposal" for r in after))
    failed = [n for n, ok in results if not ok]
    print(f"D15R_{a.mode.upper()}_CHECK {'PASS' if not failed else 'FAIL'}  checks={len(results)} failed={len(failed)}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
