"""SL-PT-001 OFC-009 - offline verification of D13 attempt 01 (NO_ENTRY) before attempt 02 (founder tooling).

    py -3.12 -I -B ofc009_attempt1_verify.py --harness <repo>\\harness --state-root <...\\sentinel_paper_3000>
        --report <private preflight_report.json> --digest <adopted 64 hex> --out <new folder outside the repo>

OFFLINE (no network module; no broker). Read-only on all preserved files; chain checks run on temporary copies.
Writes only D13A1_VERIFICATION_RETURN.json and SHA256SUMS_D13A1.txt in --out (outcomes only; self-scanned).
Exit 0 = ATTEMPT 01 VERIFIED CLEAN (attempt 02 may proceed under its own release); 2 = a check failed; 1 = refused.
"""
import argparse, hashlib, json, os, re, shutil, sys, tempfile

D15_FOLDER = "mode_a_smoke_2026-12-02T042615Z_733179"
D15_HASHES = {"journal_snapshot.jsonl": "03587b71227469f24148c25111a4638c3a243e83b19f7d7ebaa703c129c873d8",
              "smoke_result.json": "8a6dce2cfa4479e26784db6ef23f57c19cb505d99e89dff92de29937f27b21ba",
              "smoke_terminal.txt": "d17ab3fef5c6eceb2cc4d56f67b3c4684663c91636ee3605f705cf75aa0a8d53"}
RUN_ARTS = ("journal_snapshot.jsonl", "run_result.json", "run_terminal.txt")
FORBIDDEN = ("SEND_INTENT", "ORDER_ACK", "TERMINAL", "NOT_SENT", "REJECTED", "AMBIGUOUS", "AMBIGUOUS_RESOLVED", "FILL",
             "FILLS_PENDING", "FILLS_UNVERIFIED", "FILLS_INVALID", "SEND_GATE_REFUSED", "AUTHORIZATION",
             "AUTHORIZATION_KILLED", "LEDGER_HALT", "AUTHORITY_REFUSED", "ABSENCE_EVIDENCED", "ROUND_CLOSED")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def manifest(d):
    out = {}
    with open(os.path.join(d, "SHA256SUMS.txt"), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                h, n = line.split(None, 1); out[n.strip()] = h
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ofc009_attempt1_verify")
    for a in ("--harness", "--state-root", "--report", "--digest", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.realpath(a.harness))
    from sl_pt_001.evidence import jcs_bytes, sha256_hex
    from sl_pt_001i.journal import Journal
    net = [m for m in ("socket", "http.client", "urllib.request", "ssl") if m in sys.modules]
    checks, private = [], set()

    def chk(name, ok, detail=""):
        checks.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": str(detail)}); return ok

    def chain(path):
        t = tempfile.mkdtemp(); c = os.path.join(t, "j.jsonl"); shutil.copyfile(path, c)
        try:
            return Journal(c).records
        except Exception:
            return None
        finally:
            shutil.rmtree(t, ignore_errors=True)

    chk("no network module loaded by this verifier", not net, ",".join(net) or "none")
    root = os.path.realpath(a.state_root)
    ls = os.listdir(root)
    smokes = sorted(x for x in ls if x.startswith("mode_a_smoke_"))
    runs = sorted(x for x in ls if x.startswith("mode_a_run_"))
    chk("D15 smoke folder is the only smoke folder", smokes == [D15_FOLDER], ",".join(smokes))
    chk("exactly one prior D13 run folder (attempt 01)", len(runs) == 1, f"{len(runs)} found")
    sd = os.path.join(root, D15_FOLDER)
    for n, h in D15_HASHES.items():
        p = os.path.join(sd, n)
        chk(f"D15 artifact unchanged: {n}", os.path.exists(p) and sha(p) == h)
    if len(runs) != 1:
        return finish(a, checks, {}, private)
    rd = os.path.join(root, runs[0])

    man = manifest(rd)
    chk("attempt 01 manifest lists exactly the three run artifacts", sorted(man) == sorted(RUN_ARTS), ",".join(sorted(man)))
    hashes = {}
    for n in RUN_ARTS:
        p = os.path.join(rd, n); hashes[n] = sha(p) if os.path.exists(p) else None
        chk(f"attempt 01 recomputed sha256 equals manifest: {n}", hashes[n] is not None and hashes[n] == man.get(n))
    with open(os.path.join(rd, "run_result.json"), encoding="utf-8") as f:
        res = json.load(f)
    with open(os.path.join(rd, "run_terminal.txt"), encoding="utf-8") as f:
        term = f.read()
    recs = chain(os.path.join(rd, "journal_snapshot.jsonl"))
    chk("attempt 01 journal snapshot hash chain recomputed", recs is not None, f"{len(recs or [])} records")
    recs = recs or []
    types = [r["type"] for r in recs]

    # continuity: D15 snapshot is a byte prefix of the attempt-01 snapshot; the live journal equals the attempt-01 snapshot
    with open(os.path.join(sd, "journal_snapshot.jsonl"), "rb") as f:
        s15 = f.read()
    with open(os.path.join(rd, "journal_snapshot.jsonl"), "rb") as f:
        s1 = f.read()
    with open(os.path.join(root, "sl_pt_001i_state_paper", "journal.jsonl"), "rb") as f:
        live = f.read()
    chk("D15 journal snapshot is a byte prefix of the attempt-01 snapshot", s1.startswith(s15))
    appended = live[len(s1):].count(b"\n") if live.startswith(s1) else None
    chk("live account journal == attempt-01 snapshot (nothing appended since)", live == s1,
        "equal" if live == s1 else (f"{appended} record(s) appended" if appended is not None else "prefix mismatch"))
    n15 = s15.count(b"\n")
    new = recs[n15:]
    nt = [r["type"] for r in new]

    # attempt-01 content: one BUY proposal, declined, no order/authorization record anywhere in the journal
    props = [r["body"] for r in new if r["type"] == "PROPOSAL"]
    decs = [r["body"] for r in new if r["type"] == "DECLINED"]
    chk("attempt 01: exactly one PROPOSAL and one DECLINED", len(props) == 1 and len(decs) == 1, f"{len(props)}/{len(decs)}")
    if len(props) == 1 and len(decs) == 1:
        pb = props[0]; pid = pb.get("proposal_id", ""); private.add(pid)
        chk("attempt 01 proposal: BUY, OPERATIONAL_TEST, adopted digest",
            pb.get("side") == "BUY" and pb.get("mode") == "OPERATIONAL_TEST" and pb.get("policy_digest") == a.digest)
        chk("attempt 01 proposal id is the canonical hash of its body",
            sha256_hex(jcs_bytes({k: v for k, v in pb.items() if k != "proposal_id"})) == pid)
        chk("attempt 01 DECLINED id == PROPOSAL id", decs[0].get("proposal_id") == pid)
        chk("attempt 01 terminal shows that proposal and its token", f"[IDENTITY] proposal {pid}" in term and f"APPROVE {pid[:12]}" in term)
        typed = [l[2:] for l in term.splitlines() if l.startswith("> ")]
        chk("attempt 01 typed input was not the approval token", all(t.strip() != f"APPROVE {pid[:12]}" for t in typed))
        q, L = pb.get("q"), pb.get("L")
    else:
        typed, q, L = [], None, None
    bad = sorted({t for t in types if t in FORBIDDEN})
    chk("zero SEND_INTENT in the whole account journal", types.count("SEND_INTENT") == 0)
    chk("no order, authorization, halt or refusal record in the whole account journal", not bad, ",".join(bad) or "none")
    chk("attempt 01 binding check PASS", [r["body"].get("outcome") for r in new if r["type"] == "ACCOUNT_BINDING_CHECK"] == ["PASS"])
    clo = [r["body"] for r in new if r["type"] == "CLOSURE"]
    chk("attempt 01 closure: FLAT, operationally closed, no reconciliation failure, no ambiguous",
        len(clo) == 1 and clo[0].get("exposure_state") == "FLAT" and clo[0].get("operationally_closed") == "yes"
        and not clo[0].get("reconciliation_failures") and not clo[0].get("ambiguous"))
    chk("run_result: NO_ENTRY, not entered, filled 0/0, journal verified",
        res.get("milestone") == "NO_ENTRY" and res.get("entered") is False and res.get("filled_buy_btc") == "0"
        and res.get("filled_exit_btc") == "0" and res.get("journal_verified") is True)
    chk("run_result journal_types == recomputed snapshot types", res.get("journal_types") == types)
    chk("run_result policy digest == adopted", res.get("policy_digest") == a.digest)
    rsha = sha(os.path.realpath(a.report)); private.add(rsha)
    d11 = manifest(os.path.dirname(os.path.realpath(a.report)))
    chk("D11 report bytes == D11 manifest == attempt-01 recorded report hash",
        rsha == d11.get("preflight_report.json") == res.get("preflight_report_sha256"))
    facts = {"attempt01_folder": runs[0], "attempt01_artifact_sha256": hashes, "attempt01_record_types": nt,
             "journal_records_total": len(recs), "attempt01_proposal_q_btc": q, "attempt01_proposal_limit_usd": L,
             "attempt01_typed_inputs": ["[TOKEN]" if re.fullmatch(r"APPROVE [0-9a-f]{12}", t.strip()) else t[:20] for t in typed]}
    return finish(a, checks, facts, private)


def finish(a, checks, facts, private):
    ok = bool(checks) and all(c["result"] == "PASS" for c in checks)
    ret = {"kind": "SL-PT-001 OFC-009 D13 ATTEMPT 01 VERIFICATION (sanitized; outcomes only)",
           "implementation": "1f157ece60dc231979ee00f596b97c7dc17f2cc7", "adopted_digest": a.digest, "offline": True,
           "verdict": "ATTEMPT 01 VERIFIED CLEAN (NO_ENTRY)" if ok else "FAIL", "checks": checks, **facts,
           "excluded": "proposal ids, approval tokens, D11 report hash, balances, raw journal/terminal text, account and binding data"}
    text = json.dumps(ret, indent=1, sort_keys=True)
    allowed = set((facts.get("attempt01_artifact_sha256") or {}).values()) | {a.digest, ret["implementation"]}
    leak = [s for s in private if s and s in text] + [h for h in re.findall(r"[0-9a-f]{32,}", text) if h not in allowed]
    leak += re.findall(r"APPROVE [0-9a-f]{12}", text)
    if leak:
        print(f"REFUSED: {len(leak)} private value(s) would enter the return; nothing written"); return 1
    os.makedirs(a.out, exist_ok=False)
    data = (text + "\n").encode("utf-8")
    with open(os.path.join(a.out, "D13A1_VERIFICATION_RETURN.json"), "wb") as f:
        f.write(data)
    with open(os.path.join(a.out, "SHA256SUMS_D13A1.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{hashlib.sha256(data).hexdigest()}  D13A1_VERIFICATION_RETURN.json\n")
    for c in checks:
        print(f"{c['result']}  {c['check']}" + (f"  ({c['detail']})" if c["detail"] else ""))
    print(ret["verdict"] + f"  return sha256 {hashlib.sha256(data).hexdigest()}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
