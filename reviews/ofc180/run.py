"""OFC-177 pinned regression + independent controls runner, Python 3.12.
Run in a fresh detached candidate checkout. Setup uses Git objects already fetched.
No real credentials or state. Loopback-only audit guard for regression subprocesses;
C and independent tests additionally prohibit socket creation themselves.
"""
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import zipfile

PIN = "b4a9233d82a95e88a57b4c71674df6db783125f3"
TREE = "c2ffb0e5002c49ac2c510b3464835d470afa4754"
TOOLS = "03ef8328480668771580ff89d897c8b487e50091"
REF = "c1cab91e678f6426691bb63e89eedb41c00279ae"
PROBE = "3434702771a7e49acb156bb1aead9248949a7a7d"
CONTROL = "00d4e7290dc0f7c644f5b108162bd204398959f4"
A = "experiments/sl-pt-001/state_collector/EAR-0025"

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def main():
    require(sys.version_info[:2] == (3, 12), "Python 3.12 required")
    require(len(sys.argv) == 3, "usage: runner.py REPO NEW_EVIDENCE_DIRECTORY")
    repo = Path(sys.argv[1]).resolve()
    out = Path(sys.argv[2]).resolve()
    require(repo not in out.parents and repo != out, "evidence outside checkout")
    out.mkdir(parents=True, exist_ok=False)
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args])
    def text(*args):
        return git(*args).decode().strip()
    def blob(pin, path, expected=None):
        oid = text("rev-parse", pin + ":" + path)
        if expected:
            require(oid == expected, "unexpected blob: " + path)
        raw = git("cat-file", "blob", oid)
        require(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == oid,
                "Git object digest mismatch")
        return raw
    def identity():
        require(text("rev-parse", "HEAD") == PIN, "candidate mismatch")
        require(text("rev-parse", "HEAD^{tree}") == TREE, "tree mismatch")
        require(not text("status", "--porcelain", "--untracked-files=all"), "dirty candidate")
    identity()
    require(text("rev-parse", TOOLS + "^{tree}") == "a461128d06cdcf2b76b528e24fa6b4bd95a83d2b", "tools tree mismatch")
    print("PASS exact candidate and tools tree", flush=True)
    ev = out / "inputs"
    ev.mkdir()
    def unpack(raw, folder):
        folder.mkdir()
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for member in z.infolist():
                target = (folder / member.filename).resolve()
                require(target.is_relative_to(folder.resolve()), "unsafe archive path")
                require(not ((member.external_attr >> 16) & 0o170000 == 0o120000), "archive symlink")
            z.extractall(folder)
    oracle_raw = base64.b64decode(blob(TOOLS, A+"/ofc107_claude_tools.zip.b64",
                    "8beef1ec118db9ff3e6bcfa5794ffc5aa9163919"))
    ref_raw = base64.b64decode(blob(REF, A+"/ofc110_f3_package.zip.b64"))
    require(sha(ref_raw) == "e505563f9dd4850aac95fc3c6f19bc41fa206108fe57a8aa2df2e8b88bb3ed6d",
            "reference archive hash mismatch")
    unpack(oracle_raw, ev/"oracle")
    unpack(ref_raw, ev/"reference")
    def containing(root, filename):
        found = list(root.rglob(filename))
        require(len(found) == 1, "missing or ambiguous archive member " + filename)
        return found[0].parent
    oracle = containing(ev/"oracle", "ofc103_claude_adversarial_test.py")
    ref = containing(ev/"reference", "deadline_get.py")
    g = ev / "ofc113_claude_f3_port_probe_test.py"
    g.write_bytes(blob(TOOLS, A+"/"+g.name))
    probe = ev / "probe.py"
    probe.write_bytes(blob(PROBE, "OFC128_GPT_N1_PROBE.py",
                          "5ee4e8b3642ae2eef2c8463698d939187d0f7bfc"))
    control = ev / "independent_controls.py"
    control.write_bytes(blob(CONTROL, "reviews/ofc177/independent_controls.py"))
    guard = out / "guard"
    guard.mkdir()
    (guard/"sitecustomize.py").write_text('''
import sys
import os
LOOP = {"127.0.0.1", "::1", "localhost"}
def guard(event, args):
    if event in {"socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr", "socket.getnameinfo"}:
        host = args[0]
        if isinstance(host, tuple):
            host = host[0]
        if host is not None and host not in LOOP:
            raise PermissionError("OFC180 non-loopback resolution denied")
    elif event in {"socket.connect", "socket.bind"}:
        address = args[1]
        if not isinstance(address, tuple) or address[0] not in LOOP:
            raise PermissionError("OFC180 non-loopback socket denied")
    elif event == "socket.sendto":
        address = args[-1]
        if not isinstance(address, tuple) or address[0] not in LOOP:
            raise PermissionError("OFC180 non-loopback datagram denied")
sys.addaudithook(guard)
os.environ["OFC180_GUARD_ACTIVE"] = "1"
''', encoding="utf-8")
    h = repo/"harness"
    ti = h/"tests_i"
    a = repo/A
    c = a/"ofc164"
    stages = [
        ("intraday", [ti], ["-m", "unittest", "discover", "-s", "tests_i"], [415]),
        ("legacy", [ti], ["-m", "unittest", "discover", "-s", "tests"], [214]),
        ("n1n3", [ti], ["-m", "unittest", "test_ofc115_n1_n3"], [7]),
        ("n2", [ref], [str(a/"ofc115/test_n2_adapter_conformance.py")], [3]),
        ("parity", [ti,oracle,ref], [str(a/"ofc115/ofc115_parity.py")], [16,12]),
        ("G", [ti,oracle,ev], ["-m","unittest","-k","test_G","ofc113_claude_f3_port_probe_test"], [6]),
        ("probe", [ti], [str(probe)], [3]),
        ("A", [ti,ref], [str(a/"ofc132/test_a_integration.py")], [21]),
        ("B", [ti,ref], [str(a/"ofc138/test_b_gated_d11r.py")], [17]),
        ("C", [ti,c], [str(c/"test_p21_paper.py")], [31]),
        ("independent", [ti,c], [str(control)], [6]),
    ]
    # Fail fast on independently designed challenges before any broad regression.
    stages.insert(0, stages.pop())
    old = ev/"ofc178_check.py"
    old.write_bytes(blob("f58e0366101bb1239c1733dc5c25a662f9d75535", "reviews/ofc178/check.py"))
    stages[:0] = [
        ("ofc178", [ti,c], [str(old)], []),
        ("boundaries", [ti,c], [str(Path(__file__).with_name("boundaries.py").resolve())], [1]),
        ("renewal", [ti,c], ["-m","unittest","test_p21_paper.Inventory.test_G3_projected_renewal_eligibility"], [1]),
    ]
    logs = out/"logs"
    logs.mkdir()
    result = {"candidate": PIN, "tree": TREE, "python": sys.version,
              "oracle_archive_sha256": sha(oracle_raw), "reference_archive_sha256": sha(ref_raw),
              "independent_control_sha256": sha(control.read_bytes()), "stages": []}
    for label, paths, args, expected in stages:
        home = out/"isolated"/label
        home.mkdir(parents=True)
        tmp = home/"tmp"
        tmp.mkdir()
        env = {k:v for k,v in os.environ.items() if k.upper() in
               {"SYSTEMROOT","WINDIR","COMSPEC","PATH","PATHEXT","SYSTEMDRIVE","OS","PROCESSOR_ARCHITECTURE"}}
        env.update(HOME=str(home), USERPROFILE=str(home), LOCALAPPDATA=str(home/"local"),
                   APPDATA=str(home/"roaming"), TEMP=str(tmp), TMP=str(tmp), TMPDIR=str(tmp),
                   PYTHONPATH=os.pathsep.join(str(p) for p in [guard,h,*paths]),
                   PYTHONNOUSERSITE="1", PYTHONDONTWRITEBYTECODE="1",
                   GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, ORACLE_DIR=str(oracle))
        require(not any("APCA" in k.upper() or "ALPACA" in k.upper() for k in env), "credential environment")
        check = subprocess.run([sys.executable,"-B","-c",
            "import os,socket; assert os.environ.get('OFC180_GUARD_ACTIVE')=='1'; "
            "s=socket.socket(); exec('try:\\n s.connect((\\'192.0.2.1\\',9))\\nexcept PermissionError:\\n pass\\nelse:\\n raise AssertionError(\\'guard failed\\')'); s.close()"],
            cwd=h, env=env, capture_output=True)
        require(check.returncode == 0, "network guard self-check failed: "+label)
        cmd = [sys.executable, "-B", *args]
        run = subprocess.run(cmd, cwd=h, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = logs/(label+".log")
        log.write_bytes(run.stdout)
        body = run.stdout.decode("utf-8", errors="replace")
        counts = [int(n) for n in re.findall(r"Ran (\d+) tests? in", body)]
        ok = run.returncode == 0 and counts == expected and not re.search(r"\bskipped=|expected failures=|unexpected successes=", body)
        record = {"stage":label,"command":cmd,"exit":run.returncode,"counts":counts,"expected":expected,
                  "sha256":sha(run.stdout),"pass":ok}
        result["stages"].append(record)
        (out/"summary.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(("PASS" if ok else "FAIL")+" "+label+" "+str(counts)+" exit="+str(run.returncode)+" sha256="+record["sha256"], flush=True)
        if not ok:
            print("STOP; see "+str(log), flush=True)
            return 2
    identity()
    print("OFC180 OFFLINE VERIFICATION PASS (745 author-suite reruns + 6 independent controls)", flush=True)
    print("Evidence: "+str(out), flush=True)
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        print("OFC180 HOLD: "+str(e), file=sys.stderr)
        sys.exit(2)
