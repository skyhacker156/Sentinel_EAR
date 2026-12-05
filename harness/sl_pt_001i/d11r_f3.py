"""FD-B-1 (OFC-137/OFC-138): separately gated, GET-only D11R with the sealed F-3 asset GET. Prepared OFFLINE.

A run requires a distinct founder release (FD-B-2): a release record whose SHA-256 the operator types, naming this
exact clean commit, consumed once in the private FD-2 domain BEFORE any credential load or broker I/O. Without it,
preflight --p21 refuses ("offline-only"). No order capability exists on this path: the existing GET-only
ReadOnlyTransport performs the unchanged preflight reads, and the sealed f3_transport performs one fixed-origin
GET of /v2/assets/BTC%2FUSD. Credentials come only from the existing preflight credential path, at runtime.

Effects of one released run (and no others):
  private domain   releases/<release sha256>.consumed                 (before any I/O; one run per release)
                   f3_provenance/<provenance sha256>.json, <raw sha256>.raw   (private record and raw body)
                   registry d11_receipts += 1                           (existing FD-2 receipt; only on PASS)
  out folder       preflight_report.json with data.f3_d11r = S-11 public projection (no private field)
"""
import hashlib
import json
import re
import subprocess
import time
from fractions import Fraction
from pathlib import Path

from . import binding as BD
from . import f3_provenance_live as PV
from . import f3_transport
from .p21 import normalize_asset

GATE, SCOPE = "FD-B-2", "D11R_READ_ONLY_ONE_RUN"
RELEASE_KEYS = {"gate", "scope", "candidate_commit", "issued_utc"}
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
CHECK = "F-3 sealed asset GET: provenance, binding and agreement with preflight asset"


def refuse(why):
    raise SystemExit(f"refused: {why} (F-3 D11R pathway is offline-only until an FD-B-2 release)")


def code_commit(harness_dir):
    """Exact commit of the running checkout; tracked tree must be clean."""
    def git(*a):
        r = subprocess.run(["git", "-C", str(harness_dir), *a], capture_output=True, text=True)
        if r.returncode:
            refuse("cannot establish the running commit")
        return r.stdout.strip()
    if git("status", "--porcelain", "--untracked-files=no"):
        refuse("running checkout has modified tracked files")
    return git("rev-parse", "HEAD")


def check_release(path, typed_sha256, running_commit):
    """running_commit: zero-argument callable, evaluated only after the record itself is valid."""
    if not path or not typed_sha256:
        refuse("no FD-B-2 release record and typed SHA-256 supplied")
    if not HEX64.fullmatch(typed_sha256):
        refuse("typed release SHA-256 malformed")
    try:
        data = Path(path).read_bytes()
    except OSError:
        refuse("release record unreadable")
    if hashlib.sha256(data).hexdigest() != typed_sha256:
        refuse("release record does not match the typed SHA-256")
    try:
        rec = json.loads(data)
    except ValueError:
        refuse("release record is not JSON")
    if not isinstance(rec, dict) or set(rec) != RELEASE_KEYS or rec["gate"] != GATE or rec["scope"] != SCOPE:
        refuse("release record is not an FD-B-2 one-run D11R release")
    if not isinstance(rec["candidate_commit"], str) or not HEX40.fullmatch(rec["candidate_commit"]) \
            or rec["candidate_commit"] != running_commit():
        refuse("release names a different commit than the running checkout")
    return typed_sha256


def consume_release(home, release_sha256):
    d = Path(home) / "releases"
    d.mkdir(parents=True, exist_ok=True)
    try:
        with open(d / f"{release_sha256}.consumed", "x", encoding="ascii") as f:
            f.write(f"consumed {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    except FileExistsError:
        refuse("this FD-B-2 release was already used (one run per release)")


def _recompute(rep):
    rep["failed"] = [c["check"] for c in rep["checks"] if c["result"] == "FAIL"]
    rep["verdict"] = "PREFLIGHT_PASS" if not rep["failed"] else "PREFLIGHT_FAIL"


def sealed_observation(rep, credential_headers, home, prior_report, account_id):
    """Runs after the unchanged run_check. Adds one required check and data.f3_d11r (public projection)."""
    detail, public = "not attempted", None
    try:
        policy = (rep.get("proposed_policy") or {}).get("digest")
        if not policy:
            raise ValueError("no proposed policy digest (account/asset checks failed)")
        try:
            BD.check_renewal_binding(home, prior_report, account_id)
            bound = True
        except BD.BindingRefused:
            bound = False
        call = time.monotonic_ns()
        stop = PV.engine_stop(call, 0)
        result = f3_transport.alpaca_asset_get(credential_headers, stop)
        recv_mono, recv_utc = time.monotonic_ns(), time.time_ns()
        if recv_mono >= stop:
            raise ValueError("engine receipt at or after the deadline")
        record = PV.provenance_record(result, stage="D11R", side="BUY", proposal_id="", engine_call_mono_ns=call,
                                      approval_stop_mono_ns=0, approval_deadline_utc_ns=0,
                                      engine_received_mono_ns=recv_mono, engine_received_utc_ns=recv_utc,
                                      binding_verified=bound, policy_digest=policy)
        fields = normalize_asset(result.body)
        public, _ = PV.public_observation(record, fields, 0)       # journal_seq 0: preflight report, no journal
        PV.verify_pair(public, record, result.body, normalize=normalize_asset, journal_seq=0,
                       expect={"stage": "D11R", "side": "BUY", "proposal_id": "", "policy_digest": policy})
        asset = rep["data"].get("asset") or {}
        agree = all(k in asset and Fraction(str(asset[k])) == Fraction(fields[k])
                    for k in ("min_order_size", "min_trade_increment", "price_increment"))
        if not agree:
            raise ValueError("sealed asset GET disagrees with the preflight asset response")
        store = Path(home) / "f3_provenance"
        store.mkdir(parents=True, exist_ok=True)
        (store / f"{public['provenance_sha256']}.json").write_bytes(PV.canon(record))
        (store / f"{record['body_sha256']}.raw").write_bytes(result.body)
        ok, detail = True, {"provenance_sha256": public["provenance_sha256"], "tls_version": record["tls_version"]}
    except Exception as e:  # noqa: BLE001 - any failure is a required FAIL, never a silent pass
        ok, detail, public = False, f"{type(e).__name__}: {e}", None
    rep["checks"].append({"check": CHECK, "result": "PASS" if ok else "FAIL", "detail": detail, "required": "yes"})
    rep["data"]["f3_d11r"] = {"s11_public_projection": public, "kind": "F3_D11R_OPERATIONAL_V1" if public else None}
    _recompute(rep)
    return rep

