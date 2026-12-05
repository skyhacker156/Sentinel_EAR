"""EAR-0025 (CX-02, Founder decision FD-2): private authenticated account continuity.

Adopted policy exception (verbatim scope): Sentinel may persist ONE versioned HMAC-SHA-256 commitment to the
authenticated paper account identifier in the Founder's OS-protected local state registry, solely to bind the
accepted D11 report and the one registered paper state root to that same account at GENESIS, subsequent
invocations and recovery. The key is random and stored separately. Missing, mismatched or unreadable binding
withholds authority. The raw identifier stays in memory; key, commitment and registry stay outside logs, exported
evidence and version control. Public evidence may record only the binding check OUTCOME.

Layout (the "authority domain"), outside any repository:
    <home>/key/binding.key        32 random bytes                         (separate directory from the registry)
    <home>/registry/registry.json {"version": 1, "paper": {"root", "commitment"}, "retired_roots": [...],
                                   "d11_receipts": {"<report sha256>": "<commitment>"}}
    <home>/authority.lock         exclusive execution authority (one invocation, one root, at a time)
<home> = %LOCALAPPDATA%\\SentinelEAR on Windows, else ~/.local/share/sentinel_ear. There is NO environment
override: the CLI always uses this one domain. (`home=` arguments exist for offline tests only.)

OS protection actually provided:
- Windows: %LOCALAPPDATA% lies in the user profile (C:\\Users\\<user>\\AppData\\Local), whose NTFS ACL grants
  access to that user, SYSTEM and Administrators only, and is not roamed. Python cannot set NTFS ACLs without
  extra packages, so FOUNDER_COMMANDS.md adds a one-time `icacls` step that removes inheritance and grants only
  the current user. The key is NOT encrypted at rest (no DPAPI): an administrator or SYSTEM process can read it.
- POSIX: directories 0700, files 0600, created with those modes.
Messages from this module never contain the identifier, the key or the commitment.
"""
import hashlib, hmac, json, os, secrets, sys

VERSION = 1
DOMAIN = b"sentinel-ear/v1/alpaca-paper-account-id\x00"


class BindingRefused(Exception):
    def __init__(self, failures):
        super().__init__("; ".join(failures)); self.failures = failures


def default_home():
    if sys.platform.startswith("win"):
        base = os.environ.get("LOCALAPPDATA")
        if not base:
            raise BindingRefused(["LOCALAPPDATA is not set: the private authority domain is unavailable"])
        return os.path.join(base, "SentinelEAR")
    return os.path.join(os.path.expanduser("~"), ".local", "share", "sentinel_ear")


def _paths(home):
    return {"key": os.path.join(home, "key", "binding.key"),
            "registry": os.path.join(home, "registry", "registry.json"),
            "lock": os.path.join(home, "authority.lock")}


def _mkdir_private(d):
    os.makedirs(d, mode=0o700, exist_ok=True)
    if not sys.platform.startswith("win"):
        os.chmod(d, 0o700)


def _write_private(path, data, exclusive=False):
    _mkdir_private(os.path.dirname(path))
    flags = os.O_WRONLY | os.O_CREAT | (os.O_EXCL if exclusive else os.O_TRUNC) | getattr(os, "O_BINARY", 0)
    tmp = path if exclusive else path + ".tmp"
    fd = os.open(tmp, flags, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    if not exclusive:
        os.replace(tmp, path)


def load_key(home, create=False):
    p = _paths(home)["key"]
    if not os.path.exists(p):
        if not create:
            raise BindingRefused(["private binding key missing: run the D11 pre-flight on this machine first"])
        _write_private(p, secrets.token_bytes(32), exclusive=True)
    try:
        with open(p, "rb") as f:
            k = f.read()
    except OSError:
        raise BindingRefused(["private binding key unreadable"]) from None
    if len(k) != 32:
        raise BindingRefused(["private binding key malformed"])
    return k


def commitment(key, account_id):
    if not isinstance(account_id, str) or not account_id.strip():
        raise BindingRefused(["authenticated account identifier unavailable from the broker"])
    return hmac.new(key, DOMAIN + account_id.strip().encode("utf-8"), hashlib.sha256).hexdigest()


def load_registry(home):
    p = _paths(home)["registry"]
    if not os.path.exists(p):
        return {"version": VERSION, "paper": None, "retired_roots": [], "d11_receipts": {}}
    try:
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
    except (OSError, ValueError):
        raise BindingRefused(["private registry unreadable"]) from None
    if not isinstance(r, dict) or r.get("version") != VERSION or not isinstance(r.get("d11_receipts"), dict) \
            or not isinstance(r.get("retired_roots"), list) or not (r.get("paper") is None or isinstance(r.get("paper"), dict)):
        raise BindingRefused(["private registry malformed or of an unknown version"])
    return r


def save_registry(home, reg):
    _write_private(_paths(home)["registry"], json.dumps(reg, sort_keys=True).encode("utf-8"))


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def record_d11_receipt(home, report_path, account_id):
    """Called by the live D11 pre-flight after its report is written: binds THAT report file to the account."""
    key = load_key(home, create=True)
    reg = load_registry(home)
    c = commitment(key, account_id)
    paper = reg.get("paper")
    if paper and paper.get("commitment") != c:
        raise BindingRefused(["D11 account differs from the account bound to the registered state root"])
    reg["d11_receipts"][file_sha256(report_path)] = c
    save_registry(home, reg)
    return True


def _norm(p):
    return os.path.normcase(os.path.realpath(p))


def acquire_authority(home):
    p = _paths(home)["lock"]
    _mkdir_private(home)
    try:
        fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        raise BindingRefused(["execution authority is held by another invocation (authority.lock). If you are SURE "
                              "no Sentinel process is running, delete authority.lock in the private domain"]) from None
    with os.fdopen(fd, "w") as f:
        f.write(f"pid {os.getpid()}\n")
    return p


def release_authority(path):
    try:
        os.remove(path)
    except (FileNotFoundError, TypeError):
        pass


def bind_execution(home, state_root, report_path, account_id):
    """GENESIS and every later invocation: the accepted D11 report, the registered root and the live account must
    carry the same commitment. First use (no registered root) registers this root under the D11 commitment.
    Returns a verifier(acct) -> failures used before recovery and at every pre-send."""
    key = load_key(home)
    reg = load_registry(home)
    c = commitment(key, account_id)
    f = []
    rc = reg["d11_receipts"].get(file_sha256(report_path)) if report_path else None
    if rc is None:
        f.append("accepted D11 report has no private binding receipt on this machine")
    elif not hmac.compare_digest(rc, c):
        f.append("accepted D11 report was produced on a different account than the broker account now in use")
    if any(_norm(r) == _norm(state_root) for r in reg["retired_roots"]):
        f.append("this state root was retired by a handover and cannot regain authority")
    paper = reg.get("paper")
    if paper:
        if not hmac.compare_digest(str(paper.get("commitment", "")), c):
            f.append("broker account differs from the account bound to the registered state root")
        if _norm(paper.get("root", "")) != _norm(state_root):
            f.append("another paper state root is registered: use it, or perform a governed handover")
    if f:
        raise BindingRefused(f)
    if not paper:
        reg["paper"] = {"root": os.path.realpath(state_root), "commitment": c}
        save_registry(home, reg)

    def verifier(acct):
        try:
            cc = commitment(key, (acct or {}).get("id") if isinstance(acct, dict) else None)
        except BindingRefused as e:
            return e.failures
        return [] if hmac.compare_digest(cc, c) else ["broker account differs from the bound account (CX-02)"]
    return verifier


def unresolved_in_journal(records):
    """Handover precondition: no unresolved order (intent without a terminal, not-sent or rejected record), no halt."""
    closed = {r["body"]["coid"] for r in records if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    out = sorted({r["body"]["coid"] for r in records if r["type"] == "SEND_INTENT"} - closed)
    if any(r["type"] == "LEDGER_HALT" for r in records):
        out.append("LEDGER_HALT")
    return out


def handover(home, old_root, new_root, confirm, state_subdir="sl_pt_001i_state_paper"):
    """Governed handover of the registered paper state root. Requires: the authority lock (no active invocation),
    the registered root equal to old_root, an intact old journal with nothing unresolved, a new root with no state,
    and the typed confirmation "HANDOVER". The journal is copied byte for byte (continuity and anchors move with
    it); the old root is retired permanently. The account binding is unchanged."""
    from .journal import Journal
    if confirm != "HANDOVER":
        raise BindingRefused(["handover not confirmed (type HANDOVER)"])
    lock = acquire_authority(home)
    try:
        reg = load_registry(home)
        paper = reg.get("paper")
        if not paper or _norm(paper["root"]) != _norm(old_root):
            raise BindingRefused(["old root is not the registered paper state root"])
        src = os.path.join(os.path.realpath(old_root), state_subdir, "journal.jsonl")
        dst_dir = os.path.join(os.path.realpath(new_root), state_subdir)
        if not os.path.exists(src):
            raise BindingRefused(["old root has no journal to hand over"])
        if os.path.exists(dst_dir) and os.listdir(dst_dir):
            raise BindingRefused(["new root already holds state"])
        j = Journal(src)                                         # verifies the hash chain
        u = unresolved_in_journal(j.records)
        if u:
            raise BindingRefused([f"old root has unresolved state ({len(u)} item(s)): resolve before handover"])
        j.append("HANDOVER_OUT", {"to_root": os.path.realpath(new_root)})
        os.makedirs(dst_dir, exist_ok=True)
        with open(src, "rb") as a, open(os.path.join(dst_dir, "journal.jsonl"), "wb") as b:
            b.write(a.read()); b.flush(); os.fsync(b.fileno())
        Journal(os.path.join(dst_dir, "journal.jsonl")).append("HANDOVER_IN", {"from_root": os.path.realpath(old_root)})
        reg["retired_roots"].append(os.path.realpath(old_root))
        reg["paper"]["root"] = os.path.realpath(new_root)
        save_registry(home, reg)
        return True
    finally:
        release_authority(lock)


def main(argv=None):
    """python -m sl_pt_001i.binding handover --from OLD_ROOT --to NEW_ROOT   (Founder-governed; offline, no broker)
    python -m sl_pt_001i.binding status                                     (prints outcomes only, never values)"""
    import argparse
    ap = argparse.ArgumentParser(prog="sl_pt_001i.binding")
    ap.add_argument("command", choices=("handover", "status"))
    ap.add_argument("--from", dest="old")
    ap.add_argument("--to", dest="new")
    a = ap.parse_args(argv)
    home = default_home()
    try:
        if a.command == "status":
            reg = load_registry(home)
            print(f"key present: {'yes' if os.path.exists(_paths(home)['key']) else 'no'}; "
                  f"registered root: {(reg.get('paper') or {}).get('root', 'none')}; d11 receipts: {len(reg['d11_receipts'])}; "
                  f"retired roots: {len(reg['retired_roots'])}; authority held: "
                  f"{'yes' if os.path.exists(_paths(home)['lock']) else 'no'}")
            return 0
        if not a.old or not a.new:
            raise BindingRefused(["handover needs --from and --to"])
        handover(home, a.old, a.new, input("Type HANDOVER to move the registered paper state root > ").strip())
        print("HANDOVER COMPLETE: old root retired; the account binding is unchanged")
        return 0
    except BindingRefused as e:
        print("refused: " + "; ".join(e.failures))
        return 2


if __name__ == "__main__":
    sys.exit(main())


def check_renewal_binding(home, prior_report, account_id):
    """Read-only FD-2 check. An existing registered account anchors first renewal."""
    c = commitment(load_key(home), account_id)
    registry = load_registry(home)
    paper = registry["paper"]
    if paper and not hmac.compare_digest(paper.get("commitment", ""), c):
        raise BindingRefused(["registered account mismatch"])
    if prior_report is None:
        if not paper:
            raise BindingRefused(["renewal has no existing binding"])
    else:
        previous = registry["d11_receipts"].get(file_sha256(prior_report), "")
        if not hmac.compare_digest(previous, c):
            raise BindingRefused(["prior report receipt mismatch"])
