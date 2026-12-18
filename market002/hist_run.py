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


def replay(archive, out, ell_s):
    os.makedirs(out, exist_ok=True)
    if os.listdir(out):
        raise SystemExit("refusing: output directory is not empty: " + out)
    t0 = time.monotonic()
    fx = hist.HistFixture(archive)
    t_load = time.monotonic() - t0
    rp = Replay(fx).run()
    t_run = time.monotonic() - t0 - t_load
    text = rp.ledger.text()
    with open(os.path.join(out, "ledger.jsonl"), "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    rep = report.session_report(rp)
    ell = ell_s * S
    rep["classification"] = "RETROSPECTIVE_EXPLORATORY"
    rep["assumptions"] = hist.ASSUMPTIONS
    rep["selected_ell_s"] = ell_s
    rep["binding"] = {"archive_seal": fx.archive_seal, "ledger_sha256": hashlib.sha256(text.encode()).hexdigest(),
                      "session_id": rep["session_id"]}
    rep["quote_cadence_fresh_share"] = hist.quote_cadence(rp)
    rep["eligible_share"] = hist.eligibility_share(rp)
    rep["gate"] = [report.comparative_report([rep], x + "-" + y, k, ell=ell)
                   for (x, y) in report.PAIRS for k in ("M", "SA")]
    rep["resources"] = {"records": fx.n_records, "frames": len(fx.frames), "load_s": round(t_load, 2),
                        "replay_s": round(t_run, 2), "peak_rss_mb": peak_rss_mb(),
                        "archive_bytes": dir_bytes(archive), "ledger_bytes": len(text)}
    with open(os.path.join(out, "report.json"), "w", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(rep, sort_keys=True, indent=1, ensure_ascii=True, default=str) + "\n")
    return rp, rep


def verify_binding(archive, out):
    """Recompute the archive seal, ledger hash, chain and session id; compare with report.json."""
    m = hist.verify_archive(archive)
    rep = json.load(open(os.path.join(out, "report.json"), encoding="ascii"))
    text = open(os.path.join(out, "ledger.jsonl"), encoding="ascii").read()
    lines = text.splitlines()
    last = json.loads(lines[-1])["hash"]
    sid = hashlib.sha256((rep["et_date"] + "|" + last).encode("ascii")).hexdigest()
    ok = (verify_chain(lines) and m["seal"] == rep["binding"]["archive_seal"]
          and json.loads(lines[0])["header_seed"] == m["seal"]
          and hashlib.sha256(text.encode()).hexdigest() == rep["binding"]["ledger_sha256"]
          and sid == rep["session_id"] == rep["binding"]["session_id"])
    return ok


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
        print("binding valid  :", verify_binding(a.archive, a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
