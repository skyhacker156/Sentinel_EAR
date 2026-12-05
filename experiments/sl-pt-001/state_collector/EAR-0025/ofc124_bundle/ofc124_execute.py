#!/usr/bin/env python3
"""OFC-124 offline independent-execution route (Claude-authored; for GPT or any non-author executor).

Input: the git bundle reassembled from sentinel_ofc124.bundle.b64.part* (see README.txt). No network is used.
Requires: git, Python 3.12 or 3.13, the openssl executable, loopback sockets.
Provenance: commits and trees are verified by git from the bundle, not from file listings.

    python3 -I -B ofc124_execute.py <path-to-sentinel_ofc124.bundle> <empty-work-dir>

Stages (each prints PASS or STOP; the final line is "OFC-124 INDEPENDENT EXECUTION COMPLETE"):
  A  runner b2bcd18 (digest-verified), applied unchanged except its interpreter guard, over 0d6923d / ed4cd3f /
     tools 03ef832: the same 23 stages the founder and Claude ran.
  B  N-1 candidate 4b40cb0: intraday 415, legacy 214, N-1/N-3 7, N-2 3, provenance-aware parity 16+12, G 6.
  C  reference v2.1 + self-test fix 92fabc1: matrix 39, self-test 5/5, diagnostic (verdict recorded).
"""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

BUNDLE_SHA256 = "481c7ba7a1f4bbd269cea414864f2d3d825549734791a9399e487a69429af79a"
PINS = {  # commit -> tree, all verified by git from the bundle
    "0d6923d95a96b371e8dc38edd106cf784f15bf18": "e80c4235f4702a9bc1d99e7ff784fa59c0b78397",
    "ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0": "a2d5bbac13d0d6a5ed26fae5a01a511887dae9f8",
    "03ef8328480668771580ff89d897c8b487e50091": "a461128d06cdcf2b76b528e24fa6b4bd95a83d2b",
    "b2bcd18ddbad41953ecd3c79b3b4b4e65cc8caf9": "eee8ebdd34bca61f81f99cad19eca6aecd7ac7a4",
    "4b40cb028743a782c8f4fd31397b7e9a2d5fbfcb": "b9cfa0e5354f6fc954a6525ceca5c45a0da33378",
    "92fabc1579357ebef5b833e9f7cd0d7acf1bb8e6": "1486996e16f4b3947283b6ff9dc395529ef5b021",
}
RUNNER_PATH = "experiments/sl-pt-001/state_collector/EAR-0025/ofc114/reproduce.py"
RUNNER_SHA256 = "83623403db0651cbe5f332b7f1166a691bf29446d57076778f78d724a4a424de"
GUARD_OLD = 'sys.version_info[:2] == (3, 12), "supply baseline, candidate and tools on Python 3.12"'
GUARD_NEW = 'sys.version_info[:2] in ((3, 12), (3, 13)), "supply baseline, candidate and tools on Python 3.12 or 3.13"'
AREA = Path("experiments/sl-pt-001/state_collector/EAR-0025")


def stop(msg):
    raise SystemExit("STOP: " + msg)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        stop(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout.strip()


def main():
    if len(sys.argv) != 3 or sys.version_info[:2] not in ((3, 12), (3, 13)):
        stop("usage: ofc124_execute.py <bundle> <empty-work-dir>, on Python 3.12 or 3.13")
    bundle, work = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    if sha(bundle) != BUNDLE_SHA256:
        stop("bundle digest")
    work.mkdir(parents=True, exist_ok=True)
    if any(work.iterdir()):
        stop("work directory not empty")
    print(f"python {sys.version.split()[0]}  git {git('--version')}", flush=True)
    repo = work / "repo"
    git("clone", "--quiet", "--no-checkout", str(bundle), str(repo))
    for commit, tree in PINS.items():
        if git("rev-parse", f"{commit}^{{commit}}", cwd=repo) != commit or git("rev-parse", f"{commit}^{{tree}}", cwd=repo) != tree:
            stop(f"pin {commit[:7]} commit/tree")
    print("PASS pins (6 commits and trees verified by git)", flush=True)
    wt = {}
    for name, commit in (("baseline", "0d6923d"), ("candidate", "ed4cd3f"), ("tools", "03ef832"),
                         ("runner", "b2bcd18"), ("n1", "4b40cb0"), ("ref21", "92fabc1")):
        wt[name] = work / name
        git("-c", "core.autocrlf=false", "worktree", "add", "--quiet", "--detach", str(wt[name]), commit, cwd=repo)

    # ---- A: runner, interpreter guard only
    runner = wt["runner"] / RUNNER_PATH
    if sha(runner) != RUNNER_SHA256:
        stop("runner digest")
    text = runner.read_text()
    if text.count(GUARD_OLD) != 1:
        stop("runner guard not found exactly once")
    variant = work / "reproduce_py312_313.py"
    variant.write_text(text.replace(GUARD_OLD, GUARD_NEW))
    print(f"runner variant sha256 {sha(variant)} (only change: interpreter guard accepts 3.13)", flush=True)
    r = subprocess.run([sys.executable, "-I", "-B", str(variant), str(wt["baseline"]), str(wt["candidate"]),
                        str(wt["tools"])], cwd=work)
    if r.returncode:
        stop("stage A runner")
    print("PASS A (23 runner stages)", flush=True)

    # ---- shared evidence tools for B and C, digest-checked by the runner manifest values
    ev = work / "evidence"
    ev.mkdir()
    art = wt["tools"] / AREA
    for name, digest in (("ofc107_claude_tools", "8a90519472b940e06e3744bbcf32c31f423a06baf81ec68eb489232ba786b200"),
                         ("ofc110_f3_package", "e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d")):
        if sha(art / f"{name}.zip") != digest:
            stop(name + " digest")
        with zipfile.ZipFile(art / f"{name}.zip") as z:
            z.extractall(ev)
    oracle, ref = ev / "ofc107_claude_tools", ev / "ofc110_f3"
    keep = {"PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL"}
    env = {k: v for k, v in os.environ.items() if k.upper() in keep}
    home = ev / "home"
    home.mkdir()
    env.update(HOME=str(home), USERPROFILE=str(home), ORACLE_DIR=str(oracle), PYTHONDONTWRITEBYTECODE="1")

    def run(label, cwd, args, *patterns, pythonpath=()):
        e = dict(env, PYTHONPATH=os.pathsep.join(map(str, pythonpath)))
        res = subprocess.run([sys.executable, "-B", *map(str, args)], cwd=cwd, env=e,
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (ev / f"{label}.log").write_bytes(res.stdout)
        out = res.stdout.decode(errors="replace")
        if res.returncode or not all(re.search(p, out) for p in patterns) or re.search(r"(?m)^OK \(skipped=", out):
            stop(label + " (inspect evidence log)")
        print("PASS", label, flush=True)
        return out

    ok = r"(?m)^OK\s*$"
    # ---- B: N-1 candidate (Claude-authored)
    h = wt["n1"] / "harness"
    pp = (h, h / "tests_i")
    run("n1-intraday", h, ["-m", "unittest", "discover", "-s", "tests_i"], r"Ran 415 tests", ok, pythonpath=pp)
    run("n1-legacy", h, ["-m", "unittest", "discover", "-s", "tests"], r"Ran 214 tests", ok, pythonpath=pp)
    run("n1-n1n3", h, ["-m", "unittest", "test_ofc115_n1_n3"], r"Ran 7 tests", ok, pythonpath=pp)
    run("n1-n2", h, [wt["n1"] / AREA / "ofc115/test_n2_adapter_conformance.py"], r"Ran 3 tests", ok,
        pythonpath=(h, ref))
    run("n1-parity", h, [wt["n1"] / AREA / "ofc115/ofc115_parity.py"], r"Ran 16 tests", r"Ran 12 tests",
        pythonpath=(h, h / "tests_i", oracle, ref))
    run("n1-G", h, ["-m", "unittest", "-k", "test_G", "ofc113_claude_f3_port_probe_test"], r"Ran 6 tests", ok,
        pythonpath=(h, h / "tests_i", oracle, art))
    # ---- C: reference v2.1 + self-test fix (Claude-authored)
    r21 = wt["ref21"] / AREA / "ofc117_f3"
    run("ref21-matrix", r21, ["-I", "test_f3.py"], r"Ran 39 tests", ok)
    run("ref21-selftest", r21, ["-I", "f05_selftest.py"], r"F05 SELFTEST PASS 5/5")
    diag = run("ref21-diagnostic", r21, ["-I", "f05_diagnostic.py"], r"F05 DIAGNOSIS: (IMMEDIATE|DELAYED)_REFUSAL")
    print("diagnostic verdict:", diag.strip().splitlines()[-1], flush=True)
    print(f"Evidence directory {ev}", flush=True)
    print("OFC-124 INDEPENDENT EXECUTION COMPLETE", flush=True)


if __name__ == "__main__":
    main()
