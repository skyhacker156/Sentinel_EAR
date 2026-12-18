"""MARKET-012 founder-local launcher (Windows PowerShell 5.1, Python 3.12, offline).

  py -3.12 -I -S market012_local.py [--archive DIR] [--detections FILE] [--boot 1000]

Verifies every file listed in MARKET-012.sha256 (this folder) before importing any project code, then runs the
frozen MARKET-012 protocol on the existing sealed archive and pinned MARKET-008 detections. Defaults follow the
MARKET-011 layout under %USERPROFILE%\\SentinelRuns. No network, credentials, broker access or orders.
"""
import argparse
import hashlib
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DETECTIONS = "5bb842a862ca1a6d352adb417882aa5f1c67f86cd34ae4067ce703ce5c79a7c9"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def verify_manifest():
    man = HERE / "MARKET-012.sha256"
    if not man.exists():
        raise SystemExit("STOP: MARKET-012.sha256 not found beside this script")
    data = man.read_bytes()
    for line in data.decode("ascii").splitlines():
        digest, name = line.split()
        p = HERE / name
        if not p.exists():
            raise SystemExit("STOP: missing file: " + name)
        b = p.read_bytes()
        # Exact bytes (GitHub ZIP), or the same text with Windows CRLF line endings (git checkout on Windows).
        if sha(b) != digest and sha(b.replace(b"\r\n", b"\n")) != digest:
            raise SystemExit("STOP: checksum mismatch: " + name)
    return sha(data.replace(b"\r\n", b"\n"))


def main(argv=None):
    if sys.version_info[:2] != (3, 12):
        raise SystemExit("Use py -3.12 -I -S market012_local.py")
    ap = argparse.ArgumentParser(description="MARKET-012 offline execution")
    base = Path.home() / "SentinelRuns"
    ap.add_argument("--archive", default=str(base / "MARKET004_20261217_tyqog0jj" / "archive"))
    ap.add_argument("--detections", default=None, help="MARKET-008 detections.json (default: search SentinelRuns)")
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args(argv)
    msha = verify_manifest()
    print("Manifest verified:", msha, flush=True)
    det = a.detections
    if det is None:
        for f in base.glob("MARKET008_E_*/detections.json"):
            if sha(f.read_bytes()) == DETECTIONS:
                det = str(f)
                break
        else:
            raise SystemExit("STOP: matching MARKET-008 detections.json not found under " + str(base))
    sys.path.insert(0, str(HERE))
    from market002 import m012_run
    out = tempfile.mkdtemp(prefix="MARKET012_", dir=str(base) if base.exists() else None)
    path, digest, _ = m012_run.run(a.archive, det, out, str(HERE / "reference" / "market011_local.py"),
                                   n_boot=a.boot, manifest_sha=msha, log=lambda s: print(s, flush=True))
    print("Complete:", path, "SHA256", digest, flush=True)


if __name__ == "__main__":
    main()
