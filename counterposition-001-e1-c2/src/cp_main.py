"""Founder-local entry point. Usage: cp_main.py identity | preflight-E3 | preflight-E4 | acquire | evaluate

Exit codes: 0 stage finished (acquire: integrity PASS); 2 refused, nothing consumed; 10 acquisition finished
with NO CONCLUSION at A3; 11 stage consumed and VOID at A4. Acquire and evaluate can each start once.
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


def authorized_summary(base, digest, code):
    """The one read of the acquisition summary. The bytes that are hashed are the bytes that are parsed."""
    import cp_integrity as I
    import cp_report as R
    try:
        with open(os.path.join(base, "INTEGRITY_SUMMARY.json"), "rb") as f:
            data = f.read()
    except OSError:
        raise Refused("no completed acquisition")
    if hashlib.sha256(data).hexdigest() != digest:
        raise Refused("integrity summary is not the authorized one")
    try:
        s = R.conform(I.strict_json(data), "integrity_summary")
    except (ValueError, RecursionError):
        raise Refused("integrity summary is malformed")
    if s["terminal"] is not None or s["integrity"] is None or s["integrity"]["overall"] != "PASS" or \
            s["code_sha256"] != code or s["custody"] is None:
        raise Refused("acquisition did not end with integrity PASS under this code")
    return s


def preflight(base, stage, code):
    """Every condition that must hold before the stage may be consumed. Read-only.

    For E4 it returns the authorized summary. That object is the only source of the expected log digest from here on.
    """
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
        if not os.path.exists(p("E3.lock")):
            raise Refused("no completed acquisition")
        import cp_integrity as I
        s = authorized_summary(base, rec["INTEGRITY_SHA256"], code)
        try:
            log = I.read_log(p("REQUEST_LOG.jsonl"), s["custody"]["request_log_sha256"])
        except I.CustodyBroken:
            raise Refused("request log differs from the one recorded at E3; stop and report it (A4 if deliberate)")
        if not I.pages_match(p("raw"), log):
            raise Refused("a stored page differs from the one logged at E3; stop and report it (A4 if deliberate)")
        return s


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


def same_code(identity, code):
    try:
        return identity() == code
    except Refused:
        return False


def run_acquire(base, code, creds, get=None, sleep=None, identity=None):
    import time
    import cp_acquire as A
    import cp_calendar as K
    import cp_decide as D
    import cp_integrity as I
    import cp_report as R
    import probe
    identity = identity or code_identity
    preflight(base, "E3", code)
    if not same_code(identity, code):
        raise Refused("code changed since it was checked")
    consume(base, "E3", code)
    raw, log = os.path.join(base, "raw"), os.path.join(base, "REQUEST_LOG.jsonl")
    clock, ended, summary, custody = K.Clock(), "INTERNAL_ERROR", None, None
    try:
        os.makedirs(raw)
        ended = A.acquire(probe, creds, raw, log, clock, get, sleep or time.sleep)
        custody = I.log_custody(log)
        summary, _ = I.check(raw, I.read_log(log, custody["request_log_sha256"]) if custody else [], K.load_sessions(), clock)
    except BaseException:                      # includes Ctrl+C: the one acquisition is spent either way
        ended = "INTERNAL_ERROR" if ended == "COMPLETE" else ended
        summary = None
    last = I.log_custody(log)
    custody = custody or last
    ok = ended == "COMPLETE" and summary is not None and summary["overall"] == "PASS" and custody is not None
    # A failed acquisition is A3. A known deviation is A4, and it overrides both PASS and A3.
    deviations = ([] if same_code(identity, code) else ["CODE_CHANGED"]) + ([] if last == custody else ["CUSTODY_BROKEN"])
    terminal = D.decide(integrity_ok=ok, deviations=deviations) if deviations or not ok else None
    out = {"schema": "CP001-INTEGRITY-1", "version": C.VERSION, "code_sha256": code, "ended": ended,
           "integrity": summary, "custody": custody, "terminal": terminal}
    digest = publish(base, "INTEGRITY_SUMMARY.json", R.dumps(out, "integrity_summary"))
    return (11 if deviations else 0 if ok else 10), out, digest


def run_evaluate(base, code, origin="ALPACA_SIP", identity=None):
    import cp_calendar as K
    import cp_decide as D
    import cp_integrity as I
    import cp_report as R
    identity = identity or code_identity
    summary = preflight(base, "E4", code)      # authenticated once; never reopened
    custody = summary["custody"]
    consume(base, "E4", code)
    try:
        sessions, clock = K.load_sessions(), K.Clock()
        integrity, table = I.check(os.path.join(base, "raw"), I.read_log(os.path.join(base, "REQUEST_LOG.jsonl"),
                                                                            custody["request_log_sha256"]),
                                   sessions, clock)
        if integrity != summary["integrity"]:      # also covers a failed recheck: the authorized one is PASS
            raise I.CustodyBroken("inputs are not the ones that passed at E3")
        results, decision = R.evaluate(table, sessions)
        if not same_code(identity, code):
            results, decision = None, D.decide(deviations=["CODE_CHANGED"])
        data = R.dumps(R.assemble(decision, code, origin, integrity, results, custody))
    except I.CustodyBroken:                    # substituted, or gone, between the gate and the read
        decision = D.decide(deviations=["CUSTODY_BROKEN"])
        data = R.dumps(R.assemble(decision, code, origin, custody=custody))
    except BaseException:                      # no row matched, or the run broke: defective evaluator
        decision = D.decide(deviations=["EVALUATOR_DEFECT"])
        data = R.dumps(R.assemble(decision, code, origin))
    digest = publish(base, "REPORT.json", data)
    return (11 if decision["row"] == "A4" else 0), decision, digest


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
            print("RESULT: " + {0: "INTEGRITY PASS", 10: "NO CONCLUSION (A3). No second acquisition.",
                                11: "VOID (A4), known protocol deviation. No second acquisition."}[rc])
            if out["custody"]:
                print("REQUEST LOG SHA256: " + out["custody"]["request_log_sha256"])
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
