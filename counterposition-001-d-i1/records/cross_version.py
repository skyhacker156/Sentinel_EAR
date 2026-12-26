"""Can Version C run on Version D's paperwork, or after it, or the reverse? Offline, on the real code and its real identity check.
Usage: python -I -B records/cross_version.py <E1-C2 folder> <D-I1 folder>. No key, no request: only the read-only gates are called."""
import hashlib
import os
import subprocess
import sys
import tempfile

SRC = {"C": os.path.abspath(sys.argv[1]), "D": os.path.abspath(sys.argv[2])}
CODE = {k: hashlib.sha256(open(os.path.join(p, "FROZEN_CODE.sha256"), "rb").read()).hexdigest() for k, p in SRC.items()}
bad = 0


def gate(who, stage, record_for=None, files=()):
    with tempfile.TemporaryDirectory() as home:
        base = os.path.join(home, "SentinelRuns", "MARKET_COUNTERPOSITION_001")
        os.makedirs(base)
        if record_for:
            rec = {"STAGE": stage, "CODE_SHA256": CODE[record_for], "E2_PASS_COMMIT": "2" * 40, "FOUNDER_DISPATCH": "SYNTHETIC",
                   "ENG_HOLDOUT_ADJUDICATION_COMMIT": "3" * 40}
            if stage == "E4":
                rec["INTEGRITY_SHA256"] = "4" * 64
            with open(os.path.join(base, stage + "_AUTHORIZATION.txt"), "w") as f:
                f.write("".join("%s=%s\n" % kv for kv in rec.items()))
        for n in files:
            open(os.path.join(base, n), "w").close()
        env = {"USERPROFILE": home, "HOME": home, "PATH": os.environ.get("PATH", "")}
        r = subprocess.run([sys.executable, "-I", "-B", os.path.join(SRC[who], "src", "cp_main.py"), "preflight-" + stage],
                           env=env, capture_output=True, text=True)
        return r.returncode, r.stdout.strip()


def expect(title, got, rc, text):
    global bad
    ok = got[0] == rc and text in got[1]
    bad += not ok
    print("%-4s %-58s exit %d  %s" % ("ok" if ok else "FAIL", title, *got))


for who, other in (("C", "D"), ("D", "C")):
    expect("%s, no record" % who, gate(who, "E3"), 2, "record is missing")
    expect("%s acquires on %s's record" % (who, other), gate(who, "E3", other), 2, "names different code")
    expect("%s evaluates on %s's record" % (who, other), gate(who, "E4", other), 2, "names different code")
    expect("%s acquires after %s has started, even with its own record" % (who, other), gate(who, "E3", who, ["E3.lock"]), 2, "no second one")
    expect("%s evaluates after %s has, even with its own record" % (who, other), gate(who, "E4", who, ["E3.lock", "E4.lock"]), 2, "no second one")
expect("D, own record, clean folder (control)", gate("D", "E3", "D"), 0, "PREFLIGHT OK")
expect("C, own record, clean folder (known limit)", gate("C", "E3", "C"), 0, "PREFLIGHT OK")
print("%d unexpected" % bad)
sys.exit(bool(bad))
