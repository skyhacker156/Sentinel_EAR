"""SL-PT-001 OFC-006B - offline D15 evidence verification (founder tooling; not part of the pinned harness).

    py -3.12 -I -B ofc006b_d15_verify.py --harness <repo>\\harness --state-root <...\\sentinel_paper_3000>
        --report <private preflight_report.json> --digest <adopted 64 hex> --out <new folder outside the repo>

OFFLINE: no network module is imported, and no broker or GitHub contact is made. It reads the preserved D15 smoke
folder, the private D11 report and its D11 manifest, and the live state journal, and writes nothing except two files
in --out:
  D15_VERIFICATION_RETURN.json   outcomes only (sanitized)
  SHA256SUMS_D15.txt             manifest of that return
The three D15 artifact hashes are included. Proposal ids, the D11 report hash, balances, journal contents and every
binding artefact are excluded. A self-scan refuses to write if any of them appears in the return.
The pinned harness is used only for its hash-chain and canonical-JSON functions (sl_pt_001.evidence, journal.py).
Exit 0 = D15 EVIDENCE VERIFIED; 2 = a check failed (the return is still written, with verdict FAIL); 1 = could not run.
"""
import argparse, hashlib, json, os, re, shutil, sys, tempfile

ARTS = ("journal_snapshot.jsonl", "smoke_result.json", "smoke_terminal.txt")
ORDER_TYPES = ("SEND_INTENT", "ORDER_ACK", "TERMINAL", "NOT_SENT", "REJECTED", "AMBIGUOUS", "AMBIGUOUS_RESOLVED",
               "FILL", "FILLS_PENDING", "FILLS_UNVERIFIED", "FILLS_INVALID", "SEND_GATE_REFUSED", "AUTHORIZATION",
               "AUTHORIZATION_KILLED", "LEDGER_HALT", "AUTHORITY_REFUSED")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ofc006b_d15_verify")
    for a in ("--harness", "--state-root", "--report", "--digest", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args(argv)
    sys.path.insert(0, os.path.realpath(a.harness))
    from sl_pt_001.evidence import jcs_bytes, sha256_hex
    from sl_pt_001i.journal import Journal
    blocked = [m for m in ("socket", "http.client", "urllib.request", "ssl") if m in sys.modules]
    checks, secrets_ = [], set()

    def chk(name, ok, detail=""):
        checks.append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail})
        return ok

    chk("no network module loaded by this verifier", not blocked, ",".join(blocked) or "none")
    root = os.path.realpath(a.state_root)
    smokes = sorted(d for d in os.listdir(root) if d.startswith("mode_a_smoke_") and os.path.isdir(os.path.join(root, d)))
    runs = [d for d in os.listdir(root) if d.startswith("mode_a_run_")]
    chk("exactly one preserved D15 smoke folder", len(smokes) == 1, f"{len(smokes)} found")
    chk("no D13 run folder yet", not runs, f"{len(runs)} found")
    if len(smokes) != 1:
        return finish(a, checks, {}, secrets_)
    sd = os.path.join(root, smokes[0])

    # 1-2. manifest and the three artifact hashes, recomputed from the preserved bytes
    with open(os.path.join(sd, "SHA256SUMS.txt"), encoding="utf-8") as f:
        man = {}
        for line in f:
            if line.strip():
                h, n = line.split(None, 1); man[n.strip()] = h
    chk("smoke manifest lists exactly the three artifacts", sorted(man) == sorted(ARTS), ",".join(sorted(man)))
    hashes = {}
    for n in ARTS:
        p = os.path.join(sd, n)
        hashes[n] = sha(p) if os.path.exists(p) else None
        chk(f"recomputed sha256 equals manifest: {n}", hashes[n] is not None and hashes[n] == man.get(n))
    with open(os.path.join(sd, "smoke_result.json"), encoding="utf-8") as f:
        res = json.load(f)
    with open(os.path.join(sd, "smoke_terminal.txt"), encoding="utf-8") as f:
        term = f.read()
    tmp = tempfile.mkdtemp(); jc = os.path.join(tmp, "j.jsonl")
    shutil.copyfile(os.path.join(sd, "journal_snapshot.jsonl"), jc)          # verify a copy; preserved bytes untouched
    try:
        recs = Journal(jc).records
        chk("journal snapshot hash chain recomputed", True, f"{len(recs)} records")
    except Exception as e:
        recs = []; chk("journal snapshot hash chain recomputed", False, type(e).__name__)
    shutil.rmtree(tmp, ignore_errors=True)
    types = [r["type"] for r in recs]

    # 3. proposal-to-decline identifier correspondence (outcomes only; ids never leave this process)
    props = [r["body"] for r in recs if r["type"] == "PROPOSAL"]
    decs = [r["body"] for r in recs if r["type"] == "DECLINED"]
    chk("exactly one PROPOSAL and one DECLINED", len(props) == 1 and len(decs) == 1, f"{len(props)}/{len(decs)}")
    pid_ok = derived_ok = term_ok = False
    q = L = None
    if len(props) == 1 and len(decs) == 1:
        pb = props[0]; pid = pb.get("proposal_id", ""); secrets_.add(pid)
        body = {k: v for k, v in pb.items() if k != "proposal_id"}
        derived_ok = sha256_hex(jcs_bytes(body)) == pid
        pid_ok = bool(pid) and decs[0].get("proposal_id") == pid == res.get("proposal_id")
        term_ok = (f"[IDENTITY] proposal {pid}" in term and f"type 'APPROVE {pid[:12]}'" in term)
        q, L = pb.get("q"), pb.get("L")
        chk("proposal side BUY, mode OPERATIONAL_TEST, policy digest adopted",
            pb.get("side") == "BUY" and pb.get("mode") == "OPERATIONAL_TEST" and pb.get("policy_digest") == a.digest)
    chk("proposal id is the canonical hash of the journaled proposal body", derived_ok)
    chk("DECLINED proposal id == PROPOSAL id == smoke_result proposal id", pid_ok)
    chk("terminal shows the same proposal id and its approval token", term_ok)
    chk("decline recorded after the proposal",
        "PROPOSAL" in types and "DECLINED" in types and types.index("DECLINED") > types.index("PROPOSAL"))

    # 4. D11 report SHA-256 equality (outcome only)
    rp = os.path.realpath(a.report); rsha = sha(rp); secrets_.add(rsha)
    d11 = {}
    with open(os.path.join(os.path.dirname(rp), "SHA256SUMS.txt"), encoding="utf-8") as f:
        for line in f:
            if line.strip():
                h, n = line.split(None, 1); d11[n.strip()] = h
    chk("D11 report bytes == D11 manifest == smoke_result.preflight_report_sha256",
        rsha == d11.get("preflight_report.json") == res.get("preflight_report_sha256"))
    with open(rp, encoding="utf-8") as f:
        rep = json.load(f)
    chk("D11 report proposes the adopted digest", (rep.get("proposed_policy") or {}).get("digest") == a.digest)

    # 5. zero SEND_INTENT, zero order records, zero orders sent; clean decline
    bad = sorted({t for t in types if t in ORDER_TYPES})
    chk("zero SEND_INTENT records", types.count("SEND_INTENT") == 0)
    chk("no order, authorization, halt or refusal record of any kind", not bad, ",".join(bad) or "none")
    chk("smoke_result: SMOKE_TEST, declined, orders_sent 0, journal verified",
        res.get("kind") == "SMOKE_TEST" and res.get("declined") is True and res.get("orders_sent") == 0
        and res.get("journal_verified") is True)
    chk("smoke_result policy digest == adopted digest", res.get("policy_digest") == a.digest)
    chk("smoke_result journal_types == recomputed snapshot types", res.get("journal_types") == types)
    chk("account binding check outcome PASS", [r["body"].get("outcome") for r in recs if r["type"] == "ACCOUNT_BINDING_CHECK"] == ["PASS"])
    clo = [r["body"] for r in recs if r["type"] == "CLOSURE"]
    chk("closure: operationally closed, FLAT, no reconciliation failure",
        len(clo) == 1 and clo[0].get("operationally_closed") == "yes" and clo[0].get("exposure_state") == "FLAT"
        and not clo[0].get("reconciliation_failures"))
    chk("operational-test banner on screen", "SIGNAL: NONE" in term)

    # continuity: the live account journal still begins with the snapshot (nothing rewritten since D15)
    live = os.path.join(root, "sl_pt_001i_state_paper", "journal.jsonl")
    with open(os.path.join(sd, "journal_snapshot.jsonl"), "rb") as f:
        snap = f.read()
    with open(live, "rb") as f:
        lb = f.read()
    extra = lb[len(snap):].count(b"\n") if lb.startswith(snap) else None
    chk("live account journal begins with the D15 snapshot (continuity)", lb.startswith(snap),
        f"records appended since D15: {extra}" if extra is not None else "prefix mismatch")
    chk("no record appended to the account journal since D15", extra == 0, str(extra))

    facts = {"smoke_folder": smokes[0], "artifact_sha256": hashes, "journal_records": len(recs),
             "journal_types": types, "proposal_q_btc": q, "proposal_limit_usd": L,
             "typed_token_matched": res.get("typed_token_matched"), "records_appended_since_d15": extra}
    return finish(a, checks, facts, secrets_)


def finish(a, checks, facts, secrets_):
    ok = bool(checks) and all(c["result"] == "PASS" for c in checks)
    ret = {"kind": "SL-PT-001 OFC-006B D15 EVIDENCE VERIFICATION (sanitized; outcomes only)",
           "implementation": "1f157ece60dc231979ee00f596b97c7dc17f2cc7", "adopted_digest": a.digest,
           "verifier": "ofc006b_d15_verify.py", "offline": True,
           "verdict": "D15 EVIDENCE VERIFIED" if ok else "FAIL", "checks": checks, **facts,
           "excluded": "proposal/authorization ids, D11 report hash, balances, raw journal and terminal text, "
                       "account data, binding key/registry/lock"}
    text = json.dumps(ret, indent=1, sort_keys=True)
    allowed = set(facts.get("artifact_sha256", {}).values()) | {a.digest, "1f157ece60dc231979ee00f596b97c7dc17f2cc7"}
    leak = [s for s in secrets_ if s and s in text] + [h for h in re.findall(r"[0-9a-f]{32,}", text) if h not in allowed]
    if leak:
        print(f"REFUSED: {len(leak)} private value(s) would enter the return; nothing written"); return 1
    os.makedirs(a.out, exist_ok=False)
    data = (text + "\n").encode("utf-8")
    with open(os.path.join(a.out, "D15_VERIFICATION_RETURN.json"), "wb") as f:
        f.write(data)
    with open(os.path.join(a.out, "SHA256SUMS_D15.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{hashlib.sha256(data).hexdigest()}  D15_VERIFICATION_RETURN.json\n")
    for c in checks:
        print(f"{c['result']}  {c['check']}" + (f"  ({c['detail']})" if c["detail"] else ""))
    for n, h in (facts.get("artifact_sha256") or {}).items():
        print(f"  {h}  {n}")
    print(ret["verdict"] + f"  return sha256 {hashlib.sha256(data).hexdigest()}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
