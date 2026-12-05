"""OFC-041 offline Run 06 closure verifier (Claude, prepared in parallel before Run 06; read-only, no network).

Verifies the founder's private Run 06 artifacts against the accepted pin's journal semantics and classifies the
outcome. It never contacts a broker, writes no files, and prints no account identifiers, venue order ids or coids.

    py -3.12 -I -B ofc041_run06_closure_verifier.py --harness <pin>\\harness --root <bound root>
        --report <Run 06 D11R report> --digest <D2R digest> [--report-sha256 <hex>] [--expect-hashes <json>]

Exit 0 = RUN06 VERIFIED (clean NO_ENTRY or ROUND_TRIP_COMPLETED). Exit 2 = RUN06 INCIDENT CLASSIFIED (evidence
printed; preserve, no recovery or rerun). Exit 1 = STOP (integrity not established; preserve everything).
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path

HISTORICAL = ("mode_a_run_2026-12-02T045215Z_7d753a", "mode_a_run_2026-12-02T045837Z_bae419",
              "mode_a_run_2026-12-03T033652Z_477526", "mode_a_run_2026-12-03T034954Z_b5ef43",
              "mode_a_run_2026-12-03T040008Z_9d8c1d")
RUN05 = HISTORICAL[-1]
NAMES = ("run_result.json", "run_terminal.txt", "journal_snapshot.jsonl")
FOLDER = re.compile(r"^mode_a_(run|smoke|recover)_(\d{4}-\d{2}-\d{2}T\d{6}Z)_[0-9a-f]{6}$")
OUTCOMES = ("NOT_SENT", "REJECTED", "TERMINAL", "AMBIGUOUS")


class Stop(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Stop(why)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def utc(ns):
    return datetime.fromtimestamp(int(ns) / 10**9, timezone.utc).isoformat(timespec="milliseconds")


def dec(x):
    """Exact decimal string when terminating, else the exact rational (never rounded)."""
    q = F(x); d = q.denominator
    for b in (2, 5):
        while d % b == 0:
            d //= b
    if d != 1:
        return str(q)
    s, n = "-" if q < 0 else "", abs(q)
    k = 0
    while n.denominator != 1:
        n *= 10; k += 1
    t = str(n.numerator).rjust(k + 1, "0")
    return s + (t[:-k] + "." + t[-k:] if k else t)


def stamp(name):
    m = FOLDER.match(name)
    need(m, f"unexpected folder name {name!r}")
    return m.group(2)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--harness", required=True)
    ap.add_argument("--root", required=True, type=Path)
    ap.add_argument("--report", required=True, type=Path)
    ap.add_argument("--digest", required=True)
    ap.add_argument("--report-sha256")
    ap.add_argument("--expect-hashes", help="JSON {file: sha256} as relayed on the founder console")
    ap.add_argument("--historical", default=",".join(HISTORICAL), help=argparse.SUPPRESS)  # self-test only
    a = ap.parse_args(argv)
    sys.path.insert(0, a.harness)
    from sl_pt_001i.journal import Journal, JournalError
    from sl_pt_001i.lifecycle import jcs_bytes, sha256_hex

    historical = tuple(a.historical.split(","))
    try:
        need(re.fullmatch("[0-9a-f]{64}", a.digest), "digest must be 64 lowercase hex")
        # 1. run history: exactly the historical runs plus one new run folder
        runs = sorted(p.name for p in a.root.iterdir() if p.is_dir() and p.name.startswith("mode_a_run_"))
        new = [n for n in runs if n not in historical]
        need(set(historical) <= set(runs) and len(new) == 1, f"run history: expected historical + 1 new, found new={new}")
        run = a.root / new[0]
        need(stamp(new[0]) > stamp(historical[-1]), "new run folder predates Run 05")
        # 2. artifacts and manifest
        hashes = {n: sha(run / n) for n in NAMES}
        manifest = (run / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        need(len(manifest) == 3 and set(manifest) == {f"{h}  {n}" for n, h in hashes.items()}, "run manifest mismatch")
        if a.expect_hashes:
            need(json.loads(a.expect_hashes) == hashes, "hashes differ from founder console")
        # 3. D15R precedence and journal continuity: the newest earlier snapshot must be a Run 06 D15R smoke
        prior = sorted((p for p in a.root.iterdir() if p.is_dir() and FOLDER.match(p.name)
                        and stamp(p.name) < stamp(new[0]) and (p / "journal_snapshot.jsonl").exists()),
                       key=lambda p: stamp(p.name))
        need(prior, "no prior journal snapshot")
        prefix_dir = prior[-1]
        need(prefix_dir.name.startswith("mode_a_smoke_") and stamp(prefix_dir.name) > stamp(historical[-1]),
             "newest prior snapshot is not a post-Run-05 D15R smoke")
        smoke_res = json.loads((prefix_dir / "smoke_result.json").read_bytes())
        need(smoke_res.get("policy_digest") == a.digest, "D15R smoke ran under a different digest")
        before = (prefix_dir / "journal_snapshot.jsonl").read_bytes()
        raw = (run / "journal_snapshot.jsonl").read_bytes()
        result = json.loads((run / "run_result.json").read_bytes())
        live = a.root / result["state_journal"] / "journal.jsonl"
        need(raw.startswith(before) and raw == live.read_bytes(), "journal continuity mismatch (prefix or live)")
        pj, jn = Journal(str(prefix_dir / "journal_snapshot.jsonl")), Journal(str(run / "journal_snapshot.jsonl"))
        delta = jn.records[len(pj.records):]
        need(delta, "empty Run 06 journal delta")
        # 4. result binds report, digest and journal
        rsha = sha(a.report)
        need(result["journal_verified"] is True and result["journal_types"] == [r["type"] for r in jn.records],
             "result journal mismatch")
        need(result["policy_digest"] == a.digest and result["preflight_report_sha256"] == rsha
             and (a.report_sha256 is None or a.report_sha256 == rsha), "D11R report or D2R digest mismatch")
        report = json.loads(a.report.read_bytes())
        need(report["proposed_policy"]["digest"] == a.digest
             and report["proposed_policy"]["fields"].get("proposal_bid_headroom_bps") == 20,
             "report digest or 20 bp headroom field mismatch")

        def rows(t):
            return [r["body"] for r in delta if r["type"] == t]

        need([r["outcome"] for r in rows("ACCOUNT_BINDING_CHECK")] == ["PASS"], "account binding not exactly one PASS")
        props = {p["proposal_id"]: p for p in rows("PROPOSAL")}
        auths = {x["auth_id"]: x for x in rows("AUTHORIZATION")}
        need(all(p["policy_digest"] == a.digest and p["symbol"] == "BTC/USD" and p["type"] == "limit"
                 and p["tif"] == "ioc" and p["mode"] == "OPERATIONAL_TEST" for p in props.values()),
             "proposal outside scope or digest")
        need(sum(p["side"] == "BUY" for p in props.values()) <= 1 and sum(p["side"] == "EXIT" for p in props.values()) <= 1,
             "more than one BUY or EXIT proposal")
        need(all(x["proposal_id"] in props and x["policy_digest"] == a.digest
                 and int(x["approved_ns"]) <= int(x["deadline_ns"]) for x in auths.values()),
             "authorization unmatched, wrong digest or past deadline")
        need(len({x["proposal_id"] for x in auths.values()}) == len(auths), "proposal authorized more than once")
        # 5. intents: immutable terms, single use, ordering, one definitive outcome each
        intents = rows("SEND_INTENT")
        by_coid = {}
        for i in intents:
            x, p, req = auths.get(i["auth_id"]), props.get(i["proposal_id"]), i["request"]
            need(x is not None and p is not None and x["proposal_id"] == p["proposal_id"], "intent without matched authorization")
            need(sha256_hex(jcs_bytes(req)) == i["request_sha256"], "request hash mismatch")
            need(F(req["qty"]) == F(p["q"]) and F(req["limit_price"]) == F(p["L"])
                 and req["side"] == ("buy" if p["side"] == "BUY" else "sell") and req["symbol"] == "BTC/USD"
                 and req["type"] == "limit" and req["time_in_force"] == "ioc", "request differs from approved terms")
            by_coid[i["coid"]] = p["side"]
        need(len({i["auth_id"] for i in intents}) == len(intents), "authorization used more than once")
        need(sum(s == "BUY" for s in by_coid.values()) <= 1, "more than one BUY intent (subsequent entry)")
        order = [(r["type"], r["body"]) for r in delta]
        buy_filled_at = next((k for k, (t, b) in enumerate(order) if t == "TERMINAL" and b["side"] == "BUY"
                              and F(b["filled_qty"]) > 0), None)
        for k, (t, b) in enumerate(order):
            if t == "SEND_INTENT" and by_coid[b["coid"]] == "EXIT":
                need(buy_filled_at is not None and k > buy_filled_at, "EXIT intent before a BUY fill")
        outcome = {c: [t for t, b in order if t in OUTCOMES and b.get("coid") == c] for c in by_coid}
        term = rows("TERMINAL")
        fb = sum((F(t["filled_qty"]) for t in term if t["side"] == "BUY"), F(0))
        fe = sum((F(t["filled_qty"]) for t in term if t["side"] == "EXIT"), F(0))
        need(F(result["filled_buy_btc"]) == fb and F(result["filled_exit_btc"]) == fe, "reported fills differ from journal")
        # 6. evidence (sanitized)
        prop_bid = {pid: F(p["quote"]["bid"]) for pid, p in props.items()}
        kills = []
        for k in rows("AUTHORIZATION_KILLED"):
            e = {"failures": k["failures"]}
            q = k.get("refreshed_quote")
            if q:
                pb = prop_bid.get(k["proposal_id"])
                e.update(refreshed_bid=dec(q["bid"]), refreshed_ask=dec(q["ask"]),
                         quote_age_at_check_ms=(int(k["checked_ns"]) - int(q["t_ns"])) / 1e6,
                         bid_move_bp=None if pb is None else float((F(q["bid"]) / pb - 1) * 10_000))
            for f in ("minimum_send_bid", "minimum_bid_for_modeled_exit"):
                if f in k:
                    e[f] = dec(k[f])
            kills.append(e)
        rc = rows("ROUND_CLOSED")
        c = result["closure"]
        evidence = {
            "run_folder": new[0], "d15r_prefix": prefix_dir.name, "milestone": result["milestone"],
            "proposals": [{"side": p["side"], "q": p["q"], "L": p["L"], "R": p["R"],
                           "proposal_bid": p["quote"]["bid"], "created_utc": utc(p["created_ns"]),
                           "decision_bar_utc": utc(p["bar_t_ns"])} for p in props.values()],
            "approvals": [{"approved_utc": utc(x["approved_ns"]), "deadline_utc": utc(x["deadline_ns"])} for x in auths.values()],
            "declined": len(rows("DECLINED")), "approval_refused": [r["why"] for r in rows("APPROVAL_REFUSED")],
            "authorization_killed": kills, "send_intents": [by_coid[i["coid"]] for i in intents],
            "send_gate_refused": [r["why"] for r in rows("SEND_GATE_REFUSED")],
            "outcomes": {by_coid[c_]: o for c_, o in outcome.items()},
            "terminals": [{"side": t["side"], "status": t["status"], "outcome": t["outcome"], "filled_qty": t["filled_qty"]} for t in term],
            "filled_buy_btc": str(fb), "filled_exit_btc": str(fe),
            "modeled_ledger_pnl_fees_pending": [r["pnl"] for r in rc], "residual_btc": [r["residual_btc"] for r in rc],
            "closure": {k_: c.get(k_) for k_ in ("exposure_state", "execution_sequence", "operationally_closed",
                                                 "reconciliation_failures", "ambiguous", "accounting_final")},
            "log": result.get("log"),
        }
        print("RUN06 hashes:", json.dumps(hashes, sort_keys=True))
        print("RUN06 evidence:", json.dumps(evidence, sort_keys=True, default=str))
        print("RUN06 INTEGRITY VERIFIED: manifest; D15R prefix and live journal continuity; chains; report, digest and"
              " 20 bp; binding PASS; immutable request terms; single-use authorizations; no subsequent entry")
        # 7. classification
        clean_close = (c["exposure_state"] == "FLAT" and c["operationally_closed"] == "yes" and not c["ambiguous"]
                       and not c["reconciliation_failures"])
        recs = rows("RECONCILE")
        if result["milestone"] == "NO_ENTRY":
            need(not intents and fb == fe == 0 and clean_close, "NO_ENTRY not clean: intent, fill or open closure")
            print("RUN06 VERIFIED: NO_ENTRY; zero intents; zero fills; exact flat")
            return 0
        if result["milestone"] == "ROUND_TRIP_COMPLETED":
            need(sorted(by_coid.values()) == ["BUY", "EXIT"] and fb > 0 and fe > 0 and clean_close and len(rc) == 1
                 and recs and recs[-1]["ok"] == "yes"
                 and all(o == ["TERMINAL"] for o in outcome.values()), "ROUND_TRIP_COMPLETED not supported by journal")
            print("RUN06 VERIFIED: ROUND_TRIP_COMPLETED; one BUY and one EXIT, each TERMINAL; exact flat; reconciled;"
                  " fees pending (accounting not final)")
            return 0
        print(f"RUN06 INCIDENT CLASSIFIED: {result['milestone']}; exposure {c['exposure_state']}; preserve evidence;"
              " no recovery, rerun or resend without a separate written release")
        return 2
    except (Stop, JournalError, OSError, ValueError, KeyError, TypeError) as e:
        print(f"STOP: Run 06 closure not established: {type(e).__name__}: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
