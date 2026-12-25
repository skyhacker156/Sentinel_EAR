"""Founder-local entry point. Usage: cp_main.py identity | preflight-E3 | preflight-E4 | acquire | evaluate

Exit codes: 0 stage finished (acquire: integrity PASS); 2 refused, nothing consumed; 10 stage finished with
NO CONCLUSION at A3; 11 stage consumed and VOID. Acquire and evaluate can each start once.
"""
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, os.path.join(ROOT, "vendor")]

import cp_const as C  # noqa: E402

MANIFEST = "FROZEN_CODE.sha256"
FOLDER = "MARKET_COUNTERPOSITION_001"
MIN_FREE = 2 * 10**9
HEX64, HEX40 = r"[0-9a-f]{64}", r"[0-9a-f]{40}"
AUTH = {
    "E3": {"STAGE": "E3", "CODE_SHA256": HEX64, "E2_PASS_COMMIT": HEX40, "FOUNDER_DISPATCH": r"[A-Za-z0-9._-]{8,80}",
           "ENG_HOLDOUT_ADJUDICATION_COMMIT": HEX40},
    "E4": {"STAGE": "E4", "CODE_SHA256": HEX64, "E2_PASS_COMMIT": HEX40, "FOUNDER_DISPATCH": r"[A-Za-z0-9._-]{8,80}",
           "ENG_HOLDOUT_ADJUDICATION_COMMIT": HEX40, "INTEGRITY_SHA256": HEX64},
}


class Refused(Exception):
    """Raised only before a stage is consumed."""


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def code_identity(root=ROOT):
    """Hash of the manifest, after every listed file matched and no unlisted file sits beside the code."""
    path = os.path.join(root, MANIFEST)
    listed = set()
    try:
        with open(path, encoding="ascii") as f:
            for line in f:
                want, name = line.rstrip("\n").split("  ")
                listed.add(name)
                if sha(os.path.join(root, *name.split("/"))) != want:
                    raise Refused("checksum mismatch: " + name)
    except (OSError, ValueError):
        raise Refused("code manifest unreadable or a listed file is missing")
    for sub in ("src", "vendor", "data"):
        for name in os.listdir(os.path.join(root, sub)):
            if sub + "/" + name not in listed:
                raise Refused("unlisted file: %s/%s" % (sub, name))
    return sha(path)


def check_environment():
    if sys.version_info[:2] != C.PYTHON or sys.maxsize < 2**32:
        raise Refused("64-bit Python %d.%d required" % C.PYTHON)
    for name, want in (("numpy", C.NUMPY), ("tzdata", C.TZDATA)):
        try:
            have = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            have = "none"
        if have != want:
            raise Refused("%s %s required, found %s" % (name, want, have))
    import cp_calendar as K
    import numpy as np
    r = np.random.default_rng(C.SEED).integers(0, 2, size=(C.DRAWS, 37), dtype=np.int64)
    if hashlib.sha256(r.astype("<i8").tobytes()).hexdigest() != RNG_GOLDEN:
        raise Refused("random stream differs from the frozen one")
    K.load_sessions()
    if K.Clock().epoch("2026-07-01", 9, 30) != 1782912600 or K.Clock().epoch("2026-11-30", 9, 30) != 1796049000:
        raise Refused("time zone data differ from the frozen ones")


RNG_GOLDEN = "e85684cc51d4ac0aa2cd85b67cd2899680dcc8823c306a854a96728fcbc84f30"


def base_dir():
    home = os.environ.get("USERPROFILE") or os.environ.get("HOME")
    if not home:
        raise Refused("no home folder")
    return os.path.join(home, "SentinelRuns", FOLDER)


def authorization(base, stage, code):
    """A founder-made record. It locks the stage by default; it is not a signature."""
    path = os.path.join(base, stage + "_AUTHORIZATION.txt")
    try:
        with open(path, "rb") as f:
            lines = f.read().decode("ascii").split("\n")
        pairs = [line.strip().split("=", 1) for line in lines if line.strip()]
        rec = dict(pairs)
    except (OSError, UnicodeDecodeError, ValueError):
        raise Refused(stage + " authorization record is missing or not plain ASCII KEY=VALUE")
    want = AUTH[stage]
    if len(rec) != len(pairs) or set(rec) != set(want) or \
            not all(re.fullmatch(p, rec[k]) for k, p in want.items()):
        raise Refused(stage + " authorization record is incomplete or malformed")
    if rec["CODE_SHA256"] != code:
        raise Refused(stage + " authorization names different code")
    return rec


def preflight(base, stage, code):
    """Every condition that must hold before the stage may be consumed. Read-only."""
    p = lambda name: os.path.join(base, name)  # noqa: E731
    rec = authorization(base, stage, code)
    if stage == "E3":
        for name in ("E3.lock", "raw", "REQUEST_LOG.jsonl", "INTEGRITY_SUMMARY.json", "E4.lock", "REPORT.json"):
            if os.path.lexists(p(name)):
                raise Refused("an acquisition already exists; there is no second one")
        if shutil.disk_usage(base).free < MIN_FREE:
            raise Refused("less than 2 GB free")
    else:
        for name in ("E4.lock", "REPORT.json"):
            if os.path.lexists(p(name)):
                raise Refused("an evaluation already exists; there is no second one")
        if not os.path.exists(p("E3.lock")) or not os.path.exists(p("INTEGRITY_SUMMARY.json")):
            raise Refused("no completed acquisition")
        if sha(p("INTEGRITY_SUMMARY.json")) != rec["INTEGRITY_SHA256"]:
            raise Refused("integrity summary is not the authorized one")
        with open(p("INTEGRITY_SUMMARY.json"), encoding="ascii") as f:
            s = json.load(f)
        if s["integrity"] is None or s["integrity"]["overall"] != "PASS" or s["code_sha256"] != code:
            raise Refused("acquisition integrity did not pass under this code")
    return rec


def consume(base, stage, code):
    """Atomic and permanent. The file is created only if absent, before any request or outcome."""
    try:
        fd = os.open(os.path.join(base, stage + ".lock"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        raise Refused(stage + " was already started; there is no second run")
    with os.fdopen(fd, "w", encoding="ascii") as f:
        f.write("%s\n%s\n" % (code, dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))
        f.flush()
        os.fsync(f.fileno())


def publish(base, name, data):
    """Write the sanitized file, then its digest. Never overwrites."""
    with open(os.path.join(base, name), "xb") as f:
        f.write(data)
    digest = hashlib.sha256(data).hexdigest()
    with open(os.path.join(base, name.replace(".json", ".sha256")), "x", encoding="ascii", newline="\n") as f:
        f.write("%s  %s\n" % (digest, name))
    return digest


def credentials(env=None):
    env = os.environ if env is None else env
    pair = (env.pop("APCA_API_KEY_ID", ""), env.pop("APCA_API_SECRET_KEY", ""))
    if not all(re.fullmatch(r"[A-Za-z0-9/+=_-]{8,128}", x) for x in pair):
        raise Refused("credentials are missing or malformed; nothing was sent")
    return pair


def run_acquire(base, code, creds, get=None, sleep=None):
    import time
    import cp_acquire as A
    import cp_calendar as K
    import cp_decide as D
    import cp_integrity as I
    import cp_report as R
    import probe
    preflight(base, "E3", code)
    consume(base, "E3", code)
    raw, log = os.path.join(base, "raw"), os.path.join(base, "REQUEST_LOG.jsonl")
    clock, ended, summary = K.Clock(), "INTERNAL_ERROR", None
    try:
        os.makedirs(raw)
        ended = A.acquire(probe, creds, raw, log, clock, get, sleep or time.sleep)
        summary, _ = I.check(raw, I.read_log(log) if os.path.exists(log) else [], K.load_sessions(), clock)
    except BaseException:                      # includes Ctrl+C: the one acquisition is spent either way
        ended = "INTERNAL_ERROR" if ended == "COMPLETE" else ended
        summary = None
    ok = ended == "COMPLETE" and summary is not None and summary["overall"] == "PASS"
    out = {"schema": "CP001-INTEGRITY-1", "version": C.VERSION, "code_sha256": code, "ended": ended,
           "integrity": summary, "terminal": None if ok else D.decide(integrity_ok=False)}
    digest = publish(base, "INTEGRITY_SUMMARY.json", R.dumps(out, "integrity_summary"))
    return (0 if ok else 10), out, digest


def run_evaluate(base, code, origin="ALPACA_SIP", identity=code_identity):
    import cp_calendar as K
    import cp_decide as D
    import cp_integrity as I
    import cp_report as R
    preflight(base, "E4", code)
    consume(base, "E4", code)
    try:
        sessions, clock = K.load_sessions(), K.Clock()
        integrity, table = I.check(os.path.join(base, "raw"), I.read_log(os.path.join(base, "REQUEST_LOG.jsonl")),
                                   sessions, clock)
        if table is None:
            results, decision = None, D.decide(integrity_ok=False)
        else:
            results, decision = R.evaluate(table, sessions)
        try:
            same = identity() == code
        except Refused:
            same = False
        if not same:
            results, decision = None, D.decide(deviations=["CODE_CHANGED"])
        data = R.dumps(R.assemble(decision, code, origin, integrity, results))
    except BaseException:                      # no row matched, or the run broke: defective evaluator
        decision = D.decide(deviations=["EVALUATOR_DEFECT"])
        data = R.dumps(R.assemble(decision, code, origin))
    digest = publish(base, "REPORT.json", data)
    return {"A3": 10, "A4": 11}.get(decision["row"], 0), decision, digest


def main(argv):
    try:
        if len(argv) != 2 or argv[1] not in ("identity", "preflight-E3", "preflight-E4", "acquire", "evaluate"):
            raise Refused("unknown command")
        code = code_identity()
        check_environment()
        if argv[1] == "identity":
            print("CODE_SHA256=" + code)
            return 0
        base = base_dir()
        if argv[1].startswith("preflight-"):
            preflight(base, argv[1][-2:], code)
            print("PREFLIGHT OK")
            return 0
        if argv[1] == "acquire":
            rc, out, digest = run_acquire(base, code, credentials())
            print("ENDED: " + out["ended"])
            print("INTEGRITY: " + ("PASS" if rc == 0 else "FAIL - NO CONCLUSION (A3). No second acquisition."))
        else:
            rc, decision, digest = run_evaluate(base, code)
            print("ROW %(row)s | %(class)s | %(label)s | cost: %(cost_label)s" % decision)
        print("SHA256: " + digest)
        return rc
    except Refused as e:
        print("REFUSED: %s" % e)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
