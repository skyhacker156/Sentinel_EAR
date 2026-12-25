"""The C1-V substitution on a given version. Usage: python -I -B records/substitution.py <package folder>
Acquisition A (131 requests) is authorized. Acquisition B replaces it at a chosen moment. Synthetic, offline."""
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import urllib.parse

ROOT = os.path.abspath(sys.argv[1])
sys.path[:0] = [os.path.join(ROOT, "src"), os.path.join(ROOT, "vendor")]
import cp_calendar as K  # noqa: E402
import cp_main as M  # noqa: E402

CODE, SUMMARY = "1" * 64, "INTEGRITY_SUMMARY.json"
CLOCK, MONTH = K.Clock(), {}
for d in K.load_sessions():
    MONTH.setdefault(d[:7], []).append(K.iso(CLOCK.epoch(d, 9, 30)))


def acquire(pages, volume):
    base = tempfile.mkdtemp()

    def get(url, creds):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlsplit(url).query))
        rows, i = MONTH[q["start"][:7]], int(q.get("page_token", "0"))
        size = -(-len(rows) // pages)
        bars = [{"t": t, "o": 7, "h": 8, "l": 6, "c": 7, "v": volume} for t in rows[i * size:(i + 1) * size]]
        return 200, json.dumps({"bars": {"SPY": bars}, "next_page_token": str(i + 1) if i + 1 < pages else None}).encode(), {}, 0.0
    permit(base, "E3")
    M.run_acquire(base, CODE, ("K" * 10, "S" * 10), get, lambda s: None, lambda: CODE)
    permit(base, "E4", hashlib.sha256(open(os.path.join(base, SUMMARY), "rb").read()).hexdigest())
    return base


def permit(base, stage, digest=None):
    rec = {"STAGE": stage, "CODE_SHA256": CODE, "E2_PASS_COMMIT": "2" * 40, "FOUNDER_DISPATCH": "SYNTHETIC",
           "ENG_HOLDOUT_ADJUDICATION_COMMIT": "3" * 40}
    if digest:
        rec["INTEGRITY_SHA256"] = digest
    with open(os.path.join(base, stage + "_AUTHORIZATION.txt"), "w") as f:
        f.write("\n".join("%s=%s" % kv for kv in rec.items()))


def replace(a, b, names, fired=None):
    if fired is not None:
        fired.append(1)
    for n in names:
        p, q = os.path.join(a, n), os.path.join(b, n)
        if os.path.isdir(q):
            shutil.rmtree(p)
            shutil.copytree(q, p)
        else:
            shutil.copy(q, p)


def attempt(b_args, moment, names=("raw", "REQUEST_LOG.jsonl", SUMMARY)):
    a, b, reads, fired = acquire(1, 11), acquire(*b_args), [], []
    real_preflight, real_consume = M.preflight, M.consume

    def opener(path, mode="r", *args, **kw):
        if os.path.basename(str(path)) != SUMMARY or "r" not in mode:
            return io.open(path, mode, *args, **kw)
        with io.open(path, "rb") as f:
            data = f.read()
        reads.append(1)
        if moment == "after summary read %d" % len(reads):
            replace(a, b, names, fired)
        return io.BytesIO(data) if "b" in mode else io.StringIO(data.decode("ascii"))

    def preflight(*args):
        out = real_preflight(*args)
        if moment == "after the gate":
            replace(a, b, names, fired)
        return out

    def consume(*args):
        real_consume(*args)
        if moment == "after the lock":
            replace(a, b, names, fired)
    M.open, M.preflight, M.consume = opener, preflight, consume
    if moment == "before the gate":
        replace(a, b, names, fired)
    try:
        rc, d, _ = M.run_evaluate(a, CODE, "SYNTHETIC", lambda: CODE)
        rep = json.load(io.open(os.path.join(a, "REPORT.json")))
        n = rep["integrity"]["counts"]["requests"] if rep["integrity"] else None
        text = "exit %d, %s %s %s, requests counted: %s" % (rc, d["row"], d["class"], d["cause"], n)
    except M.Refused as e:
        text = "REFUSED (%s)" % e
    finally:
        del M.open
        M.preflight, M.consume = real_preflight, real_consume
    spent = os.path.exists(os.path.join(a, "E4.lock"))
    shutil.rmtree(a), shutil.rmtree(b)
    if moment != "never" and not fired:
        return "cannot happen: the summary was read %d time(s) and the authorized inputs were used" % len(reads)
    return "%s; lock spent: %s; summary reads: %d" % (text, "yes" if spent else "no", len(reads))


if __name__ == "__main__":
    for title, b_args in (("131 to 262 requests", (2, 12)), ("131 to 131 requests", (1, 12))):
        for moment in ("before the gate", "after summary read 1", "after summary read 2", "after the gate", "after the lock"):
            print("%s | %-20s | %s" % (title, moment, attempt(b_args, moment)))
    print("none               | control              |", attempt((1, 11), "never"))
