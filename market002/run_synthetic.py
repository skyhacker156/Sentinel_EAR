"""Run a synthetic fixture offline and write its ledger and session report.

Usage (Windows PowerShell 5.1, from the repository root):
    py -3.12 -m market002.run_synthetic --fixture example1 --out $env:TEMP\\m002_ex1

Offline only: no network, credentials or orders.
"""
import argparse
import hashlib
import json
import os

from . import fixtures as F
from . import m001, report
from .engine import Replay, at, hms
from .ledger import verify_chain

FIXTURES = {"example1": F.example1, "example2": F.example2, "example3": F.example3}


def main(argv=None):
    ap = argparse.ArgumentParser(description="MARKET-002-I synthetic replay (offline)")
    ap.add_argument("--fixture", choices=sorted(FIXTURES), required=True)
    ap.add_argument("--out", required=True, help="new or empty output directory")
    a = ap.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    if os.listdir(a.out):
        raise SystemExit("refusing: output directory is not empty: " + a.out)
    rp = Replay(FIXTURES[a.fixture]()).run()
    text = rp.ledger.text()
    with open(os.path.join(a.out, "ledger.jsonl"), "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    rep = report.session_report(rp)
    U, _ = m001.u_counts(rp, ("REMOVE", "RETAIN"), at(10, 5), at(10, 5, 15), at(10, 9, 15))
    rep["market001_U_scoring_interval_10:05:00-10:05:15"] = U
    rep["gated_comparative"] = [report.comparative_report([rep], x + "-" + y, k, ell=e)
                                for e in (30 * 10 ** 6, 60 * 10 ** 6) for (x, y) in report.PAIRS for k in ("M", "SA")]
    rep["synthetic_diagnostics"] = [report.synthetic_diagnostic([rep], x + "-" + y, k, ell=e)
                                    for e in (30 * 10 ** 6, 60 * 10 ** 6) for (x, y) in report.PAIRS for k in ("M", "SA")]
    with open(os.path.join(a.out, "report.json"), "w", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(rep, sort_keys=True, indent=1, ensure_ascii=True) + "\n")
    digest = hashlib.sha256(text.encode("ascii")).hexdigest()
    print("fixture        :", a.fixture)
    print("ledger lines   :", len(rp.ledger.lines))
    print("chain valid    :", verify_chain(rp.ledger.lines))
    print("ledger sha256  :", digest)
    print("MARKET-001 U   :", U)
    for arm, v in rep["arms"].items():
        print("%-8s decisions=%d resolved_M=%d mean_M=%s" % (arm, v["decisions"], v["resolved_M"], v["mean_M"]))
    print("O3 actual financial outcomes: none")
    print("gated comparative status:", sorted({g["status"] for g in rep["gated_comparative"]}))
    print("pending at fixture end:", rep["pending_at_end"], "(follow-up ended at", hms(rp.fx.end) + ")")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
