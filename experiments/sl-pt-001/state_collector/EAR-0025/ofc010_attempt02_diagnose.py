"""SL-PT-001 OFC-010 - offline diagnostic of D13 attempt 02 (founder tooling; not part of the pinned harness).

    py -3.12 -I -B ofc010_attempt02_diagnose.py --harness <repo>\\harness --state-root <...\\sentinel_paper_3000>
        --report <private D11 preflight_report.json used by attempt 02> --digest <adopted 64 hex> --out <new folder>

OFFLINE (imports no network module; no broker; no GitHub). Read-only on every preserved file; hash chains are
recomputed on temporary copies. Writes only D13A2_DIAGNOSTIC_RETURN.json and SHA256SUMS_D13A2.txt in --out.

Resolves the single SEND_INTENT of attempt 02:
  NOT_SENT  - refused locally; the request never left the process (late check, send gate or connect failure);
  REJECTED  - the request reached Alpaca and was definitively refused (HTTP status, Alpaca code and message reported);
  other     - ORDER_ACK / AMBIGUOUS / absent: reported as found (each is a STOP for the A-Team).
Also verifies artifact integrity, proposal -> authorization -> intent -> outcome correspondence, the typed input per
proposal (token classes only), journal continuity D15 < attempt 01 < attempt 02 == live journal, and the closure.
The return carries outcomes, reasons, quantities, prices and UTC times only: no proposal, authorization or client
order ids, no tokens, no report hash, no balances beyond what an Alpaca message itself states (shown verbatim).
Exit 0 = DIAGNOSIS COMPLETE (integrity and correspondence verified); 2 = an integrity check failed; 1 = refused.
"""
import argparse, datetime as dt, hashlib, json, os, re, shutil, sys, tempfile

D15 = ("mode_a_smoke_2026-12-02T042615Z_733179",
       {"journal_snapshot.jsonl": "03587b71227469f24148c25111a4638c3a243e83b19f7d7ebaa703c129c873d8",
        "smoke_result.json": "8a6dce2cfa4479e26784db6ef23f57c19cb505d99e89dff92de29937f27b21ba",
        "smoke_terminal.txt": "d17ab3fef5c6eceb2cc4d56f67b3c4684663c91636ee3605f705cf75aa0a8d53"})
A1 = "mode_a_run_2026-12-02T045215Z_7d753a"
A2 = ("mode_a_run_2026-12-02T045837Z_bae419",
      {"run_result.json": "366b4587f398a16e3b49b8c0ab3c7ef0bdc36fae610decd78d79c26d48cc171e",
       "run_terminal.txt": "7fb9073d9fb67eadb1262184ba4ff8ef98472dd632db975857393d79e62105a0",
       "journal_snapshot.jsonl": "bb138d64cf57a255d13c3586d04e7e5670bca74dab53ffc5b3f58a95345c9b62"})
RUN_ARTS = ("journal_snapshot.jsonl", "run_result.json", "run_terminal.txt")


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


def utc(ns):
    try:
        return dt.datetime.fromtimestamp(int(ns) / 1e9, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")[:-4] + "Z"
    except Exception:
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="ofc010_attempt02_diagnose")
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

    def rb(p):
        with open(p, "rb") as f:
            return f.read()

    chk("no network module loaded by this diagnostic", not net, ",".join(net) or "none")
    root = os.path.realpath(a.state_root)
    ls = os.listdir(root)
    smokes = sorted(x for x in ls if x.startswith("mode_a_smoke_"))
    runs = sorted(x for x in ls if x.startswith("mode_a_run_"))
    chk("state root holds exactly the D15 smoke and the two attempt folders",
        smokes == [D15[0]] and runs == sorted([A1, A2[0]]), f"smoke {len(smokes)} run {len(runs)}")
    d15, d1, d2 = (os.path.join(root, x) for x in (D15[0], A1, A2[0]))
    for n, h in D15[1].items():
        chk(f"D15 artifact unchanged: {n}", os.path.exists(os.path.join(d15, n)) and sha(os.path.join(d15, n)) == h)
    m1 = manifest(d1)
    chk("attempt 01 artifacts equal their manifest", sorted(m1) == sorted(RUN_ARTS) and
        all(sha(os.path.join(d1, n)) == m1[n] for n in RUN_ARTS))
    m2 = manifest(d2)
    for n, h in A2[1].items():
        chk(f"attempt 02 artifact equals manifest and the console hash: {n}",
            os.path.exists(os.path.join(d2, n)) and sha(os.path.join(d2, n)) == h == m2.get(n))
    recs = chain(os.path.join(d2, "journal_snapshot.jsonl"))
    chk("attempt 02 journal snapshot hash chain recomputed", recs is not None, f"{len(recs or [])} records")
    recs = recs or []
    s15, s1, s2 = rb(os.path.join(d15, "journal_snapshot.jsonl")), rb(os.path.join(d1, "journal_snapshot.jsonl")), \
        rb(os.path.join(d2, "journal_snapshot.jsonl"))
    live = rb(os.path.join(root, "sl_pt_001i_state_paper", "journal.jsonl"))
    chk("continuity: D15 snapshot is a byte prefix of attempt 01", s1.startswith(s15))
    chk("continuity: attempt 01 snapshot is a byte prefix of attempt 02", s2.startswith(s1))
    chk("continuity: live account journal == attempt 02 snapshot (nothing appended since)", live == s2)
    seg = recs[s1.count(b"\n"):]
    types = [r["type"] for r in seg]
    with open(os.path.join(d2, "run_result.json"), encoding="utf-8") as f:
        res = json.load(f)
    with open(os.path.join(d2, "run_terminal.txt"), encoding="utf-8") as f:
        term = f.read()

    # proposals, typed inputs, authorizations
    props = [r["body"] for r in seg if r["type"] == "PROPOSAL"]
    auths = {r["body"]["proposal_id"]: r["body"] for r in seg if r["type"] == "AUTHORIZATION"}
    typed = [l[2:].strip() for l in term.splitlines() if l.startswith("> ")]
    chk("one typed input per proposal", len(typed) == len(props), f"{len(typed)} inputs / {len(props)} proposals")
    tokens = {p["proposal_id"]: "APPROVE " + p["proposal_id"][:12] for p in props}
    for pid in tokens:
        private.add(pid); private.add(pid[:12])
    plist = []
    for i, p in enumerate(props):
        pid = p["proposal_id"]
        derived = sha256_hex(jcs_bytes({k: v for k, v in p.items() if k != "proposal_id"})) == pid
        t = typed[i] if i < len(typed) else None
        cls = ("OWN_TOKEN" if t == tokens[pid] else
               "TOKEN_OF_EARLIER_PROPOSAL" if t in [tokens[q["proposal_id"]] for q in props[:i]] else
               "NOT_A_TOKEN" if t is not None else "MISSING")
        au = auths.get(pid)
        if au:
            private.add(au["auth_id"]); private.add("SL1I-" + au["auth_id"][:32])
        kill = [r["body"] for r in seg if r["type"] == "AUTHORIZATION_KILLED" and r["body"].get("proposal_id") == pid]
        dec = any(r["type"] == "DECLINED" and r["body"].get("proposal_id") == pid for r in seg)
        aref = [r["body"] for r in seg if r["type"] == "APPROVAL_REFUSED" and r["body"].get("proposal_id") == pid]
        intents = [r["body"] for r in seg if r["type"] == "SEND_INTENT" and r["body"].get("proposal_id") == pid]
        bar_superseded_ns = int(p["bar_t_ns"]) + 120 * 10 ** 9
        plist.append({"n": i + 1, "side": p["side"], "q": p["q"], "L": p["L"], "R": p["R"],
                      "created_utc": utc(p["created_ns"]), "decision_bar_utc": utc(p["bar_t_ns"]),
                      "bar_superseded_from_utc": utc(bar_superseded_ns), "quote_ask": p["quote"]["ask"],
                      "id_is_canonical_hash": derived, "typed_input_class": cls,
                      "authorization": bool(au), "approved_utc": utc(au["approved_ns"]) if au else None,
                      "approved_before_bar_superseded": (int(au["approved_ns"]) < bar_superseded_ns) if au else None,
                      "authorization_policy_digest_ok": (au["policy_digest"] == a.digest) if au else None,
                      "approval_refused": [x.get("why") for x in aref], "declined": dec,
                      "killed_failures": [f for k in kill for f in k.get("failures", [])],
                      "send_intents": len(intents)})
        chk(f"proposal {i + 1}: id is the canonical hash; BUY; adopted digest; terminal shows it",
            derived and p["side"] == "BUY" and p["policy_digest"] == a.digest and f"[IDENTITY] proposal {pid}" in term)

    # the single SEND_INTENT: correspondence and outcome
    intents = [r for r in seg if r["type"] == "SEND_INTENT"]
    all_intents = [r for r in recs if r["type"] == "SEND_INTENT"]
    chk("exactly one SEND_INTENT in the whole account journal, inside attempt 02", len(all_intents) == 1 == len(intents))
    boundary, outcome = "UNDETERMINED", {}
    if len(intents) == 1:
        si = intents[0]["body"]; coid = si["coid"]; private.add(coid)
        pid = si["proposal_id"]; au = auths.get(pid)
        p = next((x for x in props if x["proposal_id"] == pid), None)
        req = si["request"]
        chk("SEND_INTENT -> recorded proposal and its authorization", p is not None and au is not None and
            au["auth_id"] == si["auth_id"])
        chk("client order id == SL1I- + authorization id[:32]", au is not None and coid == "SL1I-" + au["auth_id"][:32])
        chk("request hash == canonical hash of the recorded request", si["request_sha256"] == sha256_hex(jcs_bytes(req)))
        chk("request terms == proposal terms (BTC/USD buy limit IOC q L)", p is not None and req.get("symbol") == "BTC/USD"
            and req.get("side") == "buy" and req.get("type") == "limit" and req.get("time_in_force") == "ioc"
            and req.get("qty") == p["q"] and req.get("limit_price") == p["L"] and req.get("client_order_id") == coid)
        after = [r for r in seg if r["seq"] > intents[0]["seq"] and r["body"].get("coid") == coid]
        at = [r["type"] for r in after]
        outcome = {"proposal_n": next((x["n"] for x in plist if p and x["q"] == p["q"] and x["L"] == p["L"]
                                       and x["created_utc"] == utc(p["created_ns"])), None),
                   "intent_utc": utc(si["t_intent_ns"]), "request_qty": req.get("qty"),
                   "request_limit": req.get("limit_price"), "request_tif": req.get("time_in_force"),
                   "records_for_this_order": at}
        gate = [r["body"].get("why") for r in after if r["type"] == "SEND_GATE_REFUSED"]
        ns = [r["body"].get("why") for r in after if r["type"] == "NOT_SENT"]
        rj = [r["body"] for r in after if r["type"] == "REJECTED"]
        if ns and not rj and not any(t in at for t in ("ORDER_ACK", "AMBIGUOUS")):
            why = ns[0] if isinstance(ns[0], list) else [ns[0]]
            outcome["not_sent_why"] = why; outcome["send_gate_refused_why"] = gate[0] if gate else None
            boundary = ("NOT_SENT_SEND_GATE_ZERO_BYTES" if gate else
                        "NOT_SENT_TRANSPORT_BEFORE_FIRST_BYTE" if any("transport failure before send" in w for w in why)
                        else "NOT_SENT_LATE_CHECK_BEFORE_TRANSPORT")
        elif rj and not ns and not any(t in at for t in ("ORDER_ACK", "AMBIGUOUS")):
            outcome["rejected"] = {"http": rj[0].get("http"), "code": rj[0].get("code"), "message": rj[0].get("message")}
            boundary = "REJECTED_BY_VENUE_AFTER_TRANSMISSION"
        else:
            boundary = "OTHER: " + ",".join(at)
        chk("the intent has exactly one definitive local or venue outcome", boundary.startswith(("NOT_SENT", "REJECTED")),
            boundary)

    clo = [r["body"] for r in seg if r["type"] == "CLOSURE"]
    bad = sorted({t for t in types if t in ("ORDER_ACK", "TERMINAL", "FILL", "FILLS_PENDING", "FILLS_UNVERIFIED",
                                              "FILLS_INVALID", "AMBIGUOUS", "LEDGER_HALT", "AUTHORITY_REFUSED")})
    chk("no ack, fill, ambiguity, halt or authority refusal in attempt 02", not bad, ",".join(bad) or "none")
    chk("attempt 02 binding check PASS", [r["body"].get("outcome") for r in seg if r["type"] == "ACCOUNT_BINDING_CHECK"] == ["PASS"])
    chk("closure: FLAT, operationally closed, no reconciliation failure, no ambiguous",
        len(clo) == 1 and clo[0].get("exposure_state") == "FLAT" and clo[0].get("operationally_closed") == "yes"
        and not clo[0].get("reconciliation_failures") and not clo[0].get("ambiguous"))
    chk("run_result: NO_ENTRY, filled 0/0, journal verified, types == recomputed",
        res.get("milestone") == "NO_ENTRY" and res.get("filled_buy_btc") == "0" and res.get("filled_exit_btc") == "0"
        and res.get("journal_verified") is True and res.get("journal_types") == [r["type"] for r in recs])
    chk("run_result policy digest == adopted", res.get("policy_digest") == a.digest)
    rsha = sha(os.path.realpath(a.report)); private.add(rsha)
    d11 = manifest(os.path.dirname(os.path.realpath(a.report)))
    chk("D11 report bytes == D11 manifest == attempt-02 recorded report hash",
        rsha == d11.get("preflight_report.json") == res.get("preflight_report_sha256"))

    log = []
    for e in res.get("log", []):
        log.append([x if not isinstance(x, str) or not any(s and s in x for s in private) else "[ID]" for x in e])
    facts = {"transmission_boundary": boundary, "send_intent": outcome, "proposals": plist,
             "attempt02_record_types": types, "run_log": log, "entry_attempts": res.get("entry_attempts")}
    return finish(a, checks, facts, private)


def finish(a, checks, facts, private):
    ok = bool(checks) and all(c["result"] == "PASS" for c in checks)
    ret = {"kind": "SL-PT-001 OFC-010 D13 ATTEMPT 02 DIAGNOSTIC (sanitized)", "offline": True,
           "implementation": "1f157ece60dc231979ee00f596b97c7dc17f2cc7", "adopted_digest": a.digest,
           "verdict": "DIAGNOSIS COMPLETE" if ok else "INTEGRITY FAIL", "checks": checks, **facts,
           "excluded": "proposal/authorization/client-order ids, approval tokens, D11 report hash, raw journal and "
                       "terminal text, account and binding data"}
    text = json.dumps(ret, indent=1, sort_keys=True)
    allowed = {a.digest, ret["implementation"]}
    leak = [s for s in private if s and s in text] + [h for h in re.findall(r"[0-9a-f]{32,}", text) if h not in allowed]
    leak += re.findall(r"APPROVE [0-9a-f]{12}|SL1I-[0-9a-f]+", text)
    if leak:
        print(f"REFUSED: {len(leak)} private value(s) would enter the return; nothing written"); return 1
    os.makedirs(a.out, exist_ok=False)
    data = (text + "\n").encode("utf-8")
    with open(os.path.join(a.out, "D13A2_DIAGNOSTIC_RETURN.json"), "wb") as f:
        f.write(data)
    with open(os.path.join(a.out, "SHA256SUMS_D13A2.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{hashlib.sha256(data).hexdigest()}  D13A2_DIAGNOSTIC_RETURN.json\n")
    for c in checks:
        print(f"{c['result']}  {c['check']}" + (f"  ({c['detail']})" if c["detail"] else ""))
    for p in facts.get("proposals", []):
        print(f"PROPOSAL {p['n']}: L {p['L']} created {p['created_utc']} bar {p['decision_bar_utc']} "
              f"(superseded from {p['bar_superseded_from_utc']}) typed {p['typed_input_class']} "
              f"approved {p['approved_utc']} killed {p['killed_failures']} declined {p['declined']} intents {p['send_intents']}")
    print(f"TRANSMISSION BOUNDARY: {facts.get('transmission_boundary')}")
    print(f"SEND_INTENT: {json.dumps(facts.get('send_intent'), sort_keys=True)}")
    print(ret["verdict"] + f"  return sha256 {hashlib.sha256(data).hexdigest()}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
