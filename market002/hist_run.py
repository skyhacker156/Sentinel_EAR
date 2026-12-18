"""MARKET-004-I founder-local historical runner (retrospective exploratory only).

  py -3.12 -m market002.hist_run fetch  --date 2026-12-16 --archive DIR
  py -3.12 -m market002.hist_run replay --archive DIR --out DIR --ell 30|60

fetch needs APCA_API_KEY_ID / APCA_API_SECRET_KEY in the environment. replay never touches the network.
"""
import argparse
import hashlib
import json
import os
import platform
import time
from datetime import date

from . import hist, report
from .engine import Replay, S
from .ledger import verify_chain


def peak_rss_mb():
    try:
        if platform.system() == "Windows":
            import ctypes
            from ctypes import wintypes

            class PMC(ctypes.Structure):
                _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
                            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]
            pmc = PMC()
            pmc.cb = ctypes.sizeof(PMC)
            h = ctypes.windll.kernel32.GetCurrentProcess()
            ctypes.windll.psapi.GetProcessMemoryInfo(h, ctypes.byref(pmc), pmc.cb)
            return pmc.PeakWorkingSetSize / 2 ** 20
        import resource
        return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0
    except Exception:
        return None


def dir_bytes(p):
    return sum(os.path.getsize(os.path.join(p, n)) for n in os.listdir(p))


CLASSIFICATION = "RETROSPECTIVE_EXPLORATORY"
UNBOUND = ("resources",)          # observations of the run, not derivable from the sources


def derive(archive, ell_s):
    """Deterministically derive the ledger text and the semantic report from a sealed archive and ell."""
    if ell_s not in (30, 60):
        raise ValueError("ell_s must be 30 or 60")
    fx = hist.HistFixture(archive)
    rp = Replay(fx).run()
    text = rp.ledger.text()
    rep = report.session_report(rp)
    ell = ell_s * S
    rep["classification"] = CLASSIFICATION
    rep["assumptions"] = hist.ASSUMPTIONS
    rep["selected_ell_s"] = ell_s
    rep["binding"] = {"archive_seal": fx.archive_seal, "ledger_sha256": hashlib.sha256(text.encode()).hexdigest(),
                      "session_id": rep["session_id"]}
    rep["quote_cadence_fresh_share"] = hist.quote_cadence(rp)
    rep["eligible_share"] = hist.eligibility_share(rp)
    rep["gate"] = [report.comparative_report([rep], x + "-" + y, k, ell=ell)
                   for (x, y) in report.PAIRS for k in ("M", "SA")]
    return fx, rp, text, rep


def _canon(obj):
    return json.loads(json.dumps(obj, sort_keys=True, ensure_ascii=True, default=str))


def replay(archive, out, ell_s):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit("refusing: output directory is not empty: " + out)
    t0 = time.monotonic()
    fx, rp, text, rep = derive(archive, ell_s)
    t_all = time.monotonic() - t0
    with open(os.path.join(out, "ledger.jsonl"), "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    rep["resources"] = {"records": fx.n_records, "frames": len(fx.frames), "derive_s": round(t_all, 2),
                        "peak_rss_mb": peak_rss_mb(), "archive_bytes": dir_bytes(archive), "ledger_bytes": len(text),
                        "note": "unbound observations of this run; not verifiable from the sources"}
    with open(os.path.join(out, "report.json"), "w", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(rep, sort_keys=True, indent=1, ensure_ascii=True, default=str) + "\n")
    return rp, rep


def verify_binding(archive, out):
    """Re-derive everything from the sealed archive and the report's ell; return (ok, reasons).

    Checks: archive seal and file digests; ledger hash chain; ledger bytes identical to a fresh deterministic
    replay; fixed invariants (classification, retrospective, synthetic, assumptions, ell set and every gate row);
    and the full semantic report (everything except the unbound 'resources') equal to the re-derivation."""
    reasons = []
    try:
        m = hist.verify_archive(archive)
    except Exception as e:                                    # noqa: BLE001 - report any archive failure
        return False, ["archive: %s" % e]
    rep = json.load(open(os.path.join(out, "report.json"), encoding="ascii"))
    text = open(os.path.join(out, "ledger.jsonl"), encoding="ascii").read()
    if not verify_chain(text.splitlines()):
        reasons.append("ledger hash chain invalid")
    if rep.get("classification") != CLASSIFICATION:
        reasons.append("classification must be " + CLASSIFICATION)
    if rep.get("retrospective") is not True or rep.get("synthetic") is not False:
        reasons.append("historical reports must be retrospective=true, synthetic=false")
    if rep.get("assumptions") != hist.ASSUMPTIONS:
        reasons.append("declared assumptions altered")
    ell_s = rep.get("selected_ell_s")
    if ell_s not in (30, 60):
        reasons.append("selected_ell_s must be 30 or 60")
        return False, reasons
    if any(g.get("ell_s") != ell_s or g.get("status") != CLASSIFICATION for g in rep.get("gate", [])):
        reasons.append("gate rows inconsistent with selected latency or classification")
    if rep.get("archive_seal") != m["seal"] or rep.get("binding", {}).get("archive_seal") != m["seal"]:
        reasons.append("archive seal mismatch")
    _, _, text2, rep2 = derive(archive, ell_s)
    if text2 != text:
        reasons.append("ledger differs from deterministic re-derivation")
    a = {k: v for k, v in _canon(rep).items() if k not in UNBOUND}
    b = {k: v for k, v in _canon(rep2).items() if k not in UNBOUND}
    if a != b:
        diff = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        reasons.append("report fields differ from re-derivation: " + ",".join(diff))
    return not reasons, reasons


def main(argv=None):
    ap = argparse.ArgumentParser(description="MARKET-004-I historical IEX replay (retrospective exploratory)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--date", required=True)
    f.add_argument("--archive", required=True)
    r = sub.add_parser("replay")
    r.add_argument("--archive", required=True)
    r.add_argument("--out", required=True)
    r.add_argument("--ell", required=True, type=int, choices=(30, 60), help="latency for the gate (no default)")
    v = sub.add_parser("verify")
    v.add_argument("--archive", required=True)
    v.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "fetch":
        seal = hist.fetch_session(date.fromisoformat(a.date), a.archive)
        print("archive sealed:", seal, "bytes:", dir_bytes(a.archive))
    elif a.cmd == "replay":
        rp, rep = replay(a.archive, a.out, a.ell)
        print("classification :", rep["classification"])
        print("ledger sha256  :", rep["binding"]["ledger_sha256"])
        print("chain valid    :", verify_chain(rp.ledger.lines))
        print("resources      :", rep["resources"])
        print("fresh-quote share (B1):", rep["quote_cadence_fresh_share"])
        print("gate statuses  :", sorted({g["status"] for g in rep["gate"]}))
    else:
        ok, why = verify_binding(a.archive, a.out)
        print("binding valid  :", ok)
        for w in why:
            print("  -", w)
        return 0 if ok else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
