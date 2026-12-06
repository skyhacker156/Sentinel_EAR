"""OFC-182/OFC-184 D15R local checks (read-only; no credentials, no network, no writes).

    pre  : before the founder authorizes an FD-D15R digest, and again immediately before the smoke.
    post : immediately after the one smoke attempt, against the same home and release digest.

Run from <clone>\\harness with Python 3.12, no inherited PYTHONPATH or user site:
    py -3.12 -B -E -s <this file> pre  --d11r-report <preflight_report.json> [--home <dir>]
    py -3.12 -B -E -s <this file> post --release-sha256 <hex> --console-prefix <12 hex> [--home <dir>]

Prints only PASS/FAIL lines, counts and public digests; never a private path, commitment, account value or
credential. Exit 0 = all checks PASS, 1 = any FAIL (malformed local state fails closed), 2 = usage.
It never creates, modifies or deletes a file: registry, key, journal and locks are read directly.

Evidence limits (stated, not overclaimed): `pre` compares the private D11R receipt with the registered paper
commitment, but only the smoke itself binds the live credentials' account. `post` shows that the release marker file
exists and that exactly one journal marker matches; it cannot count historical consumptions of a digest.
"""
import argparse
import hashlib
import hmac
import json
import os
import subprocess
import sys
from pathlib import Path

CANDIDATE = "b4a9233d82a95e88a57b4c71674df6db783125f3"
TREE = "c2ffb0e5002c49ac2c510b3464835d470afa4754"
POLICY = "700c4ad4db0e7186805a67bd6e09278bfdb7ea86596585439a94eca249445352"
D11R = "988d235f493d714cb9ac3b29f39bdce1cf2c5b14bd43f155c902d77cdf0a2997"
STATE_SUBDIR = "sl_pt_001i_state_paper"
TRADING = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "AMBIGUOUS", "LEDGER_HALT", "NOT_SENT",
           "REJECTED")
HEX = set("0123456789abcdef")


def default_home():
    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA")
        return os.path.join(base, "SentinelEAR") if base else None
    return os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("pre", "post"))
    ap.add_argument("--home")
    ap.add_argument("--d11r-report")
    ap.add_argument("--release-sha256")
    ap.add_argument("--console-prefix", help="post: the 12-hex proposal prefix printed on the D15R SMOKE line")
    a = ap.parse_args(argv)
    if (a.mode == "pre") != bool(a.d11r_report) or (a.mode == "post") != bool(a.release_sha256 and a.console_prefix):
        ap.error("pre needs --d11r-report; post needs --release-sha256 and --console-prefix")
    results = []

    def check(name, ok, detail=""):
        results.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'}  {name}{('  ' + detail) if detail else ''}")
        return bool(ok)

    def done():
        failed = results.count(False)
        print(f"D15R_{a.mode.upper()}_CHECK {'PASS' if not failed else 'FAIL'}  checks={len(results)} failed={failed}")
        return 0 if not failed else 1

    # (1) exact pin, fully clean isolated checkout, clean interpreter environment, BEFORE importing harness code
    def git(*x):
        r = subprocess.run(["git", *x], capture_output=True, text=True)
        return r.returncode, r.stdout.strip()
    rc_h, head = git("rev-parse", "HEAD")
    rc_t, tree = git("rev-parse", "HEAD^{tree}")
    rc_s, status = git("status", "--porcelain", "--untracked-files=all", "--ignored")
    check("running commit is the accepted candidate", rc_h == 0 and head == CANDIDATE)
    check("running tree is the accepted tree", rc_t == 0 and tree == TREE)
    check("checkout fully clean (tracked, untracked and ignored)", rc_s == 0 and status == "")
    check("no inherited PYTHONPATH/PYTHONHOME/PYTHONSTARTUP and user site disabled",
          not any(os.environ.get(k) for k in ("PYTHONPATH", "PYTHONHOME", "PYTHONSTARTUP"))
          and sys.flags.ignore_environment and sys.flags.no_user_site)
    harness = Path.cwd().resolve()
    check("working directory is the clone's harness folder", (harness / "sl_pt_001i" / "p21_paper.py").is_file())
    if not all(results):
        return done()
    sys.path.insert(0, str(harness))
    from sl_pt_001i import p21_paper as PP
    from sl_pt_001i.journal import GENESIS
    check("harness modules load from this clone only", Path(PP.__file__).resolve().parent == harness / "sl_pt_001i")

    home = a.home or default_home()
    H = Path(home or "")
    try:
        reg = json.loads((H / "registry" / "registry.json").read_bytes())
        ok = isinstance(reg, dict) and isinstance(reg.get("d11_receipts"), dict) and \
            (reg.get("paper") is None or isinstance(reg.get("paper"), dict))
    except (OSError, ValueError):
        reg, ok = None, False
    check("private registry present and well formed", ok)
    reg = reg if ok else {"d11_receipts": {}, "paper": None}
    check("binding key present", (H / "key" / "binding.key").is_file())
    paper = reg.get("paper") or {}
    root, commit_reg = paper.get("root"), paper.get("commitment")
    check("paper state root registered (the smoke must not perform a first registration)",
          isinstance(root, str) and root != "")
    receipt = reg["d11_receipts"].get(D11R)
    check("accepted D11R report has a private receipt", isinstance(receipt, str) and receipt != "")
    check("receipt commitment equals the registered paper commitment (values kept private)",
          isinstance(receipt, str) and isinstance(commit_reg, str) and receipt != "" and commit_reg != ""
          and hmac.compare_digest(receipt, commit_reg))
    check("authority lock absent (private home)", not (H / "authority.lock").exists())

    J = None
    jdir = Path(root) / STATE_SUBDIR if isinstance(root, str) and root else None
    try:
        J = [json.loads(x) for x in (jdir / "journal.jsonl").read_bytes().splitlines() if x.strip()] if jdir else None
    except (OSError, ValueError):
        J = None
    check("account journal present and parseable under the registered root", isinstance(J, list) and bool(J))
    J = J or []
    try:
        seq_ok = all(isinstance(r, dict) and r.get("seq") == i for i, r in enumerate(J))
        chain_ok = seq_ok and J[0].get("prev") == GENESIS and PP._chain_ok(J, GENESIS)
    except (KeyError, TypeError, IndexError, AttributeError):
        seq_ok = chain_ok = False
    check("journal seq values contiguous from 0 (seq == physical index)", seq_ok)
    check("journal hash chain intact", chain_ok)
    if not chain_ok:
        return done()
    closed = {r["body"].get("coid") for r in J if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    open_orders = {r["body"].get("coid") for r in J if r["type"] == "SEND_INTENT"} - closed
    check("no unresolved order in the journal", not open_orders, f"unresolved={len(open_orders)}")
    check("no ledger halt in the journal", not any(r["type"] == "LEDGER_HALT" for r in J))
    check("journal state lock absent (registered root)", not (jdir / "state.lock").exists())

    if a.mode == "pre":
        rp = Path(a.d11r_report)
        try:
            data = rp.read_bytes()
        except OSError:
            data = b""
        ok = hashlib.sha256(data).hexdigest() == D11R
        check("D11R report is the accepted file (SHA-256)", ok)
        try:
            rep = json.loads(data) if ok else {}
            pp = rep.get("proposed_policy") or {}
            pol = PP.policy_from_fields(pp.get("fields") or {})
            same = rep.get("verdict") == "PREFLIGHT_PASS" and pp.get("digest") == POLICY and pol.digest() == POLICY
        except Exception:
            same = False
        check("adopted policy digest reproduces from the D11R report (D2R)", same)
        print("NOTE  not checked here (Step F / PRE_START enforce them, the smoke does not): raw account eligibility, "
              "X2 policy reproduction from live cash/equity; the live account binding is established by the smoke")
        return done()

    # (6) post: one matching marker located by physical index, then metadata -> BUY proposal -> DECLINED (same id)
    h, pre12 = a.release_sha256, a.console_prefix
    check("release digest and console prefix well formed",
          len(h) == 64 and set(h) <= HEX and len(pre12) == 12 and set(pre12) <= HEX)
    check("release marker file present (cannot count historical consumptions)",
          (H / "releases" / f"{h}.consumed").is_file())
    idx = [i for i, r in enumerate(J) if r["type"] == "P21_PAPER_EXPERIMENT"
           and r["body"].get("scope") == "D15R_SMOKE_NON_SUBMITTING" and r["body"].get("release_sha256") == h]
    check("exactly one journal marker for this release", len(idx) == 1)
    if len(idx) != 1:
        return done()
    m = J[idx[0]]["body"]
    check("marker binds candidate, policy and D11R basis",
          m.get("candidate_commit") == CANDIDATE and m.get("policy_digest") == POLICY
          and m.get("d11r_report_sha256") == D11R)
    after = J[idx[0] + 1:]
    props = [i for i, r in enumerate(after) if r["type"] == "PROPOSAL"]
    decl = [i for i, r in enumerate(after) if r["type"] == "DECLINED"]
    meta = [i for i, r in enumerate(after) if r["type"] == "P21_METADATA" and r["body"].get("stage") == "proposal"]
    check("exactly one proposal and one decline after the marker", len(props) == 1 and len(decl) == 1)
    ok = len(props) == 1 and len(decl) == 1 and bool(meta)
    if ok:
        p, d = after[props[0]]["body"], after[decl[0]]["body"]
        pid = p.get("proposal_id", "")
        ok_order = meta[0] < props[0] < decl[0]
        check("order: sealed metadata, then the proposal, then the decline", ok_order)
        check("the proposal is a BUY", p.get("side") == "BUY")
        check("the decline names the same full proposal id", isinstance(pid, str) and len(pid) == 64
              and d.get("proposal_id") == pid)
        check("console prefix matches the declined proposal id", pid[:12] == pre12)
    else:
        check("sealed metadata, proposal and decline all present", False)
    n = {t: sum(r["type"] == t for r in after) for t in TRADING}
    check("zero trading events from the marker to the journal end (post run immediately)", not any(n.values()),
          json.dumps(n, sort_keys=True))
    return done()


if __name__ == "__main__":
    sys.exit(main())
