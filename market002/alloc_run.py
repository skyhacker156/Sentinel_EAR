"""MARKET-005-I founder-local runner: allocation policies A-D on the EXISTING sealed archive.

  py -3.12 -m market002.alloc_run run --archive DIR --out DIR --expect-seal HEX --expect-ledger HEX

Never touches the network, credentials or any broker. Order of operations:
  1. verify the archive's file digests and seal; the seal must equal --expect-seal;
  2. replay policy A with the policy-parameterized step; its ledger must equal --expect-ledger byte for byte
     (SHA-256). If either check fails, GATE.json records STOP and no alternative policy is run or released;
  3. only then replay B, C and D and write results.json and RESULTS.md (retrospective exploratory only).
Outputs (ledgers and results) stay in --out on the founder machine; raw market data is never written there.
"""
import argparse
import gc
import hashlib
import json
import os
import sys
import time

from . import alloc, alloc_report, hist
from .hist_run import peak_rss_mb
from .ledger import verify_chain

STOP, PASS = "STOP", "PASS"


def _write(out, name, text):
    with open(os.path.join(out, name), "w", encoding="ascii", newline="\n") as f:
        f.write(text)


def _json(obj):
    return json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=True, default=str) + "\n"


def run(archive, out, expect_seal, expect_ledger, n_reseeds=1000, log=print):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit("refusing: output directory is not empty: " + out)
    t0 = time.monotonic()
    gate = {"classification": alloc_report.CLASSIFICATION, "expected_seal": expect_seal,
            "expected_ledger_sha256": expect_ledger}
    try:
        m = hist.verify_archive(archive)
    except Exception as e:                                          # noqa: BLE001 - any archive failure stops
        gate.update(status=STOP, reason="archive verification failed: %s" % e)
        _write(out, "GATE.json", _json(gate))
        return gate, None
    gate["archive_seal"] = m["seal"]
    if m["seal"] != expect_seal:
        gate.update(status=STOP, reason="archive seal differs from the expected seal")
        _write(out, "GATE.json", _json(gate))
        return gate, None
    fx = hist.HistFixture(archive)
    log("archive verified; records %d; replaying policy A" % fx.n_records)
    rp = alloc.AllocReplay(fx, "A").run()
    text = rp.ledger.text()
    sha = hashlib.sha256(text.encode("ascii")).hexdigest()
    gate.update(arm_a_ledger_sha256=sha, arm_a_chain_valid=verify_chain(rp.ledger.lines),
                arm_a_alerts=len(rp.alerts))
    if sha != expect_ledger:
        gate.update(status=STOP, reason="policy A ledger does not reproduce the reference ledger byte for byte; "
                                        "no alternative results released")
        _write(out, "GATE.json", _json(gate))
        return gate, None
    gate.update(status=PASS, reason="archive seal and policy A ledger reproduced byte for byte")
    _write(out, "GATE.json", _json(gate))
    _write(out, "ledger_A.jsonl", text)
    results = {"classification": alloc_report.CLASSIFICATION, "gate": gate, "rules": alloc.RULES,
               "windows": {k: [alloc.hms(a), alloc.hms(b)] for k, (a, b) in alloc_report.windows(fx).items()},
               "slots_per_observer": {p: {w: alloc.slots(fx, p, None if w == "full_session" else ab)
                                          for w, ab in alloc_report.windows(fx).items()} for p in alloc.POLICIES},
               "c_draws": {str(k): alloc.hms(t) for k, t in sorted(alloc.c_draws(fx).items())},
               "policies": {}}
    for pol in alloc.POLICIES:
        if pol != "A":
            log("replaying policy %s" % pol)
            rp = alloc.AllocReplay(fx, pol).run()
            _write(out, "ledger_%s.jsonl" % pol, rp.ledger.text())
        log("analyzing policy %s" % pol)
        results["policies"][pol] = alloc_report.analyze_policy(rp, pol, n_reseeds)
        del rp
        gc.collect()
    results["resources"] = {"records": fx.n_records, "seconds": round(time.monotonic() - t0, 1),
                            "peak_rss_mb": peak_rss_mb(), "note": "unbound observations of this run"}
    _write(out, "results.json", _json(results))
    _write(out, "RESULTS.md", summary_md(results))
    return gate, results


def summary_md(res):
    L = ["# MARKET-005-I results (RETROSPECTIVE_EXPLORATORY)", "",
         "Gate: **%s** - %s" % (res["gate"]["status"], res["gate"]["reason"]),
         "Policy A ledger SHA-256: `%s`" % res["gate"]["arm_a_ledger_sha256"], "",
         "Interpretation is descriptive wherever the missingness tolerance fails. Policy D is diagnostic only.",
         "Fill rows are percentile-fill sensitivity, not mathematical bounds.", ""]
    for w in ("matched_1030_1530", "full_session"):
        L += ["## %s" % w, "",
              "| Policy | Observer | Alerts/slots | Util. | Pairs | Sel bp | Plc bp | Delta raw | Delta both-leg comp. "
              "| Miss gap pp | Interpretation |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        for pol, pr in res["policies"].items():
            for arm, ob in pr["observers"].items():
                u = ob["utilization"][w]
                c = ob["windows"][w]["30"]
                L.append("| %s | %s | %s/%s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                    pol, arm, u["alerts"], u["slots"], u["realized_utilization"], c["raw"]["n_pairs"],
                    c["raw"]["mean_M_selected_bp"], c["raw"]["mean_M_placebo_bp"], c["raw"]["delta_bp"],
                    c["composition_both_legs"]["delta_bp"], c["missingness"]["gap_pp"],
                    c["interpretation"].split(":")[0]))
        L.append("")
    L += ["Latency 30 s, outcome M. Full detail (60 s, SA-free M diagnostics, spread restrictions, leave-outs, "
          "same-symbol controls, unsupported symbols and combinations, reseeds, overlap) is in results.json.", ""]
    return "\n".join(L)


def main(argv=None):
    if sys.version_info < (3, 12):
        raise SystemExit("Python 3.12 or later is required")
    ap = argparse.ArgumentParser(description="MARKET-005-I allocation policies A-D (retrospective exploratory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--archive", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--expect-seal", required=True)
    r.add_argument("--expect-ledger", required=True)
    r.add_argument("--reseeds", type=int, default=1000)
    a = ap.parse_args(argv)
    gate, res = run(a.archive, a.out, a.expect_seal.lower(), a.expect_ledger.lower(), a.reseeds)
    print("gate           :", gate["status"], "-", gate["reason"])
    if gate["status"] != PASS:
        return 3
    print("policy A ledger:", gate["arm_a_ledger_sha256"])
    print("results        :", os.path.join(a.out, "RESULTS.md"))
    print("resources      :", res["resources"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
