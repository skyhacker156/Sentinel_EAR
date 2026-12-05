"""OFC-114 offline reproduction runner. Inputs are three existing, clean detached worktrees."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import zipfile

PINS = (
    ("0d6923d95a96b371e8dc38edd106cf784f15bf18", "e80c4235f4702a9bc1d99e7ff784fa59c0b78397"),
    ("ed4cd3f80a7323a7f5dc86ce49674e13637b7ec0", "a2d5bbac13d0d6a5ed26fae5a01a511887dae9f8"),
    ("03ef8328480668771580ff89d897c8b487e50091", "a461128d06cdcf2b76b528e24fa6b4bd95a83d2b"),
)
AREA = Path("experiments/sl-pt-001/state_collector/EAR-0025")
ARCHIVES = {
    "ofc107_claude_tools": "8a90519472b940e06e3744bbcf32c31f423a06baf81ec68eb489232ba786b200",
    "ofc105s_claude_f4_probes": "07de796c5e54b1bd5f76753b5b823afd306bd5235d980d65e40f11d681f6e353",
    "ofc108_claude_f5_probes": "6942310100ae5a9d418eca94fb16ceb9f77539d61c85109c10bee25e0774525c",
    "ofc110_f3_package": "e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d",
}
G = "ofc113_claude_f3_port_probe_test"
G_HASH = "157376080fed32d9a8ba368a2d49a3e3c07cea2771a92389afb569d4db38abfb"


def require(ok, message):
    if not ok:
        raise SystemExit("STOP: " + message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    require(len(sys.argv) == 4 and sys.version_info[:2] == (3, 12), "supply baseline, candidate and tools on Python 3.12")
    roots = [Path(x).resolve() for x in sys.argv[1:]]
    for root, (pin, tree) in zip(roots, PINS):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
        require(git("rev-parse", "HEAD") == pin and git("rev-parse", "HEAD^{tree}") == tree, "pin/tree mismatch")
        require(not git("status", "--porcelain", "--untracked-files=all"), "unclean worktree")
    artifacts = roots[2] / AREA
    require(digest(artifacts / (G + ".py")) == G_HASH, "G probe digest")
    out = Path(tempfile.mkdtemp(prefix="ofc114-")).resolve()
    print("Local evidence directory", out, flush=True)
    for name, expected in ARCHIVES.items():
        archive = artifacts / (name + ".zip")
        require(digest(archive) == expected, name + " archive digest")
        with zipfile.ZipFile(archive) as z:
            z.extractall(out)
    oracle = out / "ofc107_claude_tools"
    d = out / "ofc105s_claude_f4_probes"
    r = out / "ofc108_claude_f5_probes"
    ref = out / "ofc110_f3"
    for folder in (oracle, d, r, ref):
        for line in (folder / "SHA256SUMS").read_text().splitlines():
            checksum, name = line.split(maxsplit=1)
            require(digest(folder / name.strip().lstrip("*")) == checksum, "inner manifest " + name)
    # Keep only process necessities. Synthetic tests may generate local TLS keys.
    env = {k: v for k, v in os.environ.items() if k.upper() in {
        "PATH", "SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP", "TMPDIR", "LANG", "LC_ALL"}}
    home = out / "home"
    home.mkdir()
    env.update(HOME=str(home), USERPROFILE=str(home), ORACLE_DIR=str(oracle), PYTHONDONTWRITEBYTECODE="1")
    def run(label, cwd, args, *patterns):
        result = subprocess.run([sys.executable, "-B", *map(str, args)], cwd=cwd, env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        (out / (label + ".log")).write_bytes(result.stdout)
        output = result.stdout.decode(errors="replace")
        require(result.returncode == 0 and all(re.search(p, output) for p in patterns)
                and not re.search(r"(?m)^OK \(skipped=", output), label + " (inspect log)")
        print("PASS", label, flush=True)
    for idx, root in enumerate(roots[:2]):
        h = root / "harness"
        env["PYTHONPATH"] = os.pathsep.join(map(str, (h, h / "tests_i", oracle, d, r, ref, artifacts)))
        prefix = ("baseline-", "candidate-")[idx]
        def suite(label, count, *args):
            run(prefix + label, h, args, rf"Ran {count} tests? in", r"(?m)^OK\s*$")
        suite("intraday", (400, 408)[idx], "-m", "unittest", "discover", "-s", "tests_i")
        suite("legacy", 214, "-m", "unittest", "discover", "-s", "tests")
        suite("A", 16, oracle / "ofc103_claude_adversarial_test.py")
        suite("C", 12, oracle / "ofc105_claude_c8_adversarial_test.py")
        for label, count, selector, module in (
            ("D", 8, "F4Probe.test_D", "ofc105s_claude_f4_probe_test"),
            ("R1", 1, "F5Race.test_R1", "ofc105s_claude_f4_probe_test"),
            ("R2", 2, "F5.test_R2", "ofc108_claude_f5_probe_test")):
            suite(label, count, "-m", "unittest", "-k", selector, module)
        run(prefix + "engine", h, ["-I", oracle / "ofc103_p21_engine_route.py", ".", "3000",
                                  oracle / "ofc103_synthetic_asset.json"], "P21 ENGINE ROUTE PASS")
        run(prefix + "closure", h, [oracle / "ofc107_p21_closure_verifier_selftest.py"], "13/13")
        if idx:
            suite("G", 6, "-m", "unittest", "-k", "test_G", G)
            run("candidate-parity", h, [root / AREA / "ofc044/ofc112_parity.py"], "Ran 16 tests", "Ran 12 tests")
    run("historical", h, ["-I", oracle / "ofc041_run06_closure_verifier_selftest.py", "."], "11/11")
    run("oracle", h, ["-I", oracle / "ofc103_p21_oracle_selftest.py"], "15/15")
    run("reference", ref, ["-I", "test_f3.py"], "Ran 37 tests", r"(?m)^OK\s*$")
    print("OFC-114 OFFLINE REPRODUCTION COMPLETE", flush=True)


if __name__ == "__main__":
    main()
