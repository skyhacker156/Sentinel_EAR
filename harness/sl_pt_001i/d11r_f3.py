"""FD-B-1 (OFC-137/138/139): separately gated, GET-only D11R with the sealed F-3 asset GET. Prepared OFFLINE.

Trust model (OFC-139 B-G2). The release is a MANUAL, operator-trusted gate, not cryptographic founder
authorization: the operator types the SHA-256 that the founder published for one exact release record, and this
code checks the record bytes against it, its exact form, and that it names this exact clean commit. The one-run
marker is scoped to that release digest and to this private FD-2 domain. Stronger enforcement (founder signature,
global one-run) would need a separately adopted trust anchor; none is invented here. Records are used byte-exact as
published: no reserialization, no retry (a failed run consumes its release).

Policy identity (OFC-139 B-G1). The operative proposal is the adopted P2.1 EnvelopePolicy: p21.freeze(account cash,
equity, sealed raw asset). Feasibility uses the P2.1 D11R predicates of OfflineEnvelopeEngine.check_feasibility
(propose_entry; R <= min(cash, R7); q*L <= R8; equity >= R12 gate; fresh valid quote). The legacy run_check
proposal is kept only as legacy_proposed_policy (non-operative). Provenance binds to the P2.1 digest.

Effects of one released run: private domain releases/<release sha256>.consumed (before any I/O) and
f3_provenance/<provenance sha256>.json + <raw sha256>.raw (on a validated sealed GET); registry d11_receipts += 1
(existing FD-2 receipt, only on PREFLIGHT_PASS); out folder preflight_report.json. The existing FD-2 authority lock
is held for the whole run (no concurrent invocation). Credentials come only from the existing preflight path.
"""
import hashlib
import json
import os
import re
import subprocess
import time
from fractions import Fraction
from pathlib import Path

from . import binding as BD
from . import f3_provenance_live as PV
from . import f3_transport, paper_pair as pair
from .lifecycle import Quote, S, propose_entry
from .p21 import freeze, normalize_asset

GATE, SCOPE = "FD-B-2", "D11R_READ_ONLY_ONE_RUN"
RELEASE_KEYS = {"gate", "scope", "candidate_commit", "issued_utc"}
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
ISSUED = re.compile(r"20[0-9]{2}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]Z")
CHECK = "F-3 sealed asset GET: provenance, binding and agreement with preflight asset"
CHECK_P21 = "P2.1 EnvelopePolicy D11R feasibility (adopted policy identity)"
NS = 10**9
_now = time.time_ns           # wall clock for run_check and the P2.1 feasibility instant (tests substitute it)


def refuse(why):
    raise SystemExit(f"refused: {why} (F-3 D11R pathway is offline-only until an FD-B-2 release)")


class Fail(Exception):
    """A bounded, public-safe failure label. Any other exception is reported only as 'internal error'."""


def code_commit(harness_dir):
    def git(*a):
        r = subprocess.run(["git", "-C", str(harness_dir), *a], capture_output=True, text=True)
        if r.returncode:
            refuse("cannot establish the running commit")
        return r.stdout.strip()
    if git("status", "--porcelain", "--untracked-files=no"):
        refuse("running checkout has modified tracked files")
    return git("rev-parse", "HEAD")


def _unique(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("duplicate key")
    return out


def check_release(path, typed_sha256, running_commit, *, with_pair=False):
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
        rec = json.loads(data, object_pairs_hook=_unique)
    except ValueError:
        refuse("release record is not JSON with unique keys")
    if not isinstance(rec, dict) or set(rec) not in (RELEASE_KEYS, RELEASE_KEYS | pair.KEYS) or rec["gate"] != GATE or rec["scope"] != SCOPE:
        refuse("release record is not an FD-B-2 one-run D11R release")
    if not isinstance(rec["issued_utc"], str) or not ISSUED.fullmatch(rec["issued_utc"]):
        refuse("release issued_utc is not YYYY-MM-DDTHH:MM:SSZ")
    if not isinstance(rec["candidate_commit"], str) or not HEX40.fullmatch(rec["candidate_commit"]) \
            or rec["candidate_commit"] != running_commit():
        refuse("release names a different commit than the running checkout")
    try:
        symbol, asset_id = pair.released(rec)
    except ValueError as exc:
        refuse(str(exc))
    return (typed_sha256, symbol, asset_id) if with_pair else typed_sha256


def consume_release(home, release_sha256):
    d = Path(home) / "releases"
    d.mkdir(parents=True, exist_ok=True)
    try:
        with open(d / f"{release_sha256}.consumed", "x", encoding="ascii") as f:
            f.write(f"consumed {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
    except FileExistsError:
        refuse("this FD-B-2 release was already used (one run per release)")


class QuoteTap:
    """Pass-through over the GET-only transport: keeps run_check's own latest-quote body in memory (no request)."""

    def __init__(self, transport):
        self._t, self.quote_body = transport, None

    def get(self, url, headers=None):
        r = self._t.get(url, headers)
        if "/latest/quotes" in url and r.cls == "OK":
            self.quote_body = r.body
        return r

    def __getattr__(self, name):
        return getattr(self._t, name)


def _recompute(rep):
    rep["failed"] = [c["check"] for c in rep["checks"] if c["result"] == "FAIL"]
    rep["verdict"] = "PREFLIGHT_PASS" if not rep["failed"] else "PREFLIGHT_FAIL"


def _check(rep, name, ok, detail):
    rep["checks"].append({"check": name, "result": "PASS" if ok else "FAIL", "detail": detail, "required": "yes"})


def operative_p21(rep, tap, now_ns, raw, *, symbol=pair.BTC, asset_id=""):
    """Adopted P2.1 policy and D11R feasibility from the same sealed raw asset. Returns (policy, proposal)."""
    acct = rep["data"].get("account") or {}
    if "cash" not in acct or "equity" not in acct:
        raise Fail("account cash/equity unavailable")
    try:
        policy = freeze(acct["cash"], acct["equity"], raw, symbol=symbol, asset_id=asset_id)
    except ValueError:
        raise Fail("asset metadata outside the adopted P2.1 envelope (CAP) or invalid") from None
    from .preflight import _quotes
    qt = _quotes(tap.quote_body).get(symbol)
    if not qt:
        raise Fail("no selected quote from the preflight quote response")
    quote = Quote(Fraction(str(qt["bid"])), Fraction(str(qt["ask"])), qt["t_ns"], symbol)
    if not 0 < quote.bid < quote.ask or not 0 <= now_ns - quote.t_ns <= policy.freshness_s * NS:
        raise Fail("feasibility quote invalid or stale")
    bar = now_ns // (60 * NS) * 60 * NS - 60 * NS                     # last completed minute (run_check's window)
    cash, equity = Fraction(acct["cash"]), Fraction(acct["equity"])
    p = propose_entry("OPERATIONAL_TEST", quote, bar, now_ns, cash, policy)
    if policy.max_order_size and p.q > Fraction(policy.max_order_size):
        raise Fail("quantity exceeds selected asset maximum")
    if p.R > min(cash, policy.max_buy_reservation) or p.q * p.L > policy.max_btc_notional \
            or equity < policy.equity_buy_gate:
        raise Fail("feasibility cash or R7/R8/R12 failure")
    return policy, p


def sealed_observation(rep, credential_headers, home, prior_report, account_id, tap, clock, *, symbol=pair.BTC, asset_id=""):
    proj, ok, detail, ok21, detail21 = None, False, "not attempted", False, "not attempted"
    policy = p = None
    try:
        bound = True
        try:
            BD.check_renewal_binding(home, prior_report, account_id)
        except BD.BindingRefused:
            bound = False
        call = time.monotonic_ns()
        stop = PV.engine_stop(call, 0)
        try:
            result = f3_transport.alpaca_asset_get(credential_headers, stop, symbol=symbol)
        except (f3_transport.Refused, f3_transport.DeadlineExceeded, f3_transport.TransportFailure) as e:
            raise Fail(f"sealed GET {type(e).__name__}") from None
        recv_mono, recv_utc = time.monotonic_ns(), time.time_ns()
        if recv_mono >= stop:
            raise Fail("engine receipt at or after the deadline")
        try:
            policy, p = operative_p21(rep, tap, clock(), result.body, symbol=symbol, asset_id=asset_id)   # B-140-1: sampled after sealed receipt
            ok21, detail21 = True, {"policy_digest": policy.digest(), "q_btc": S(p.q), "L": S(p.L),
                                    "reservation_usd": S(p.R)}
        except Fail as e:
            detail21 = str(e)
            raise
        if not bound:
            raise Fail("live account binding not verified")
        try:
            record = PV.provenance_record(result, stage="D11R", side="BUY", proposal_id="",
                                          engine_call_mono_ns=call, approval_stop_mono_ns=0,
                                          approval_deadline_utc_ns=0, engine_received_mono_ns=recv_mono,
                                          engine_received_utc_ns=recv_utc, binding_verified=True,
                                          policy_digest=policy.digest(), symbol=symbol)
            fields = normalize_asset(result.body, policy)
            public, _ = PV.public_observation(record, fields, 0)        # journal_seq 0: report, no journal
            PV.verify_pair(public, record, result.body, normalize=lambda b: normalize_asset(b, policy), journal_seq=0, symbol=symbol,
                           expect={"stage": "D11R", "side": "BUY", "proposal_id": "", "policy_digest": policy.digest()})
        except ValueError:
            raise Fail("provenance validation failed") from None
        asset = rep["data"].get("asset") or {}          # second, separately parsed reading (validate_asset)
        if asset_id and (asset.get("id") != asset_id or asset.get("symbol") != symbol):
            raise Fail("preflight identity disagrees with release")
        if not all(k in asset and Fraction(str(asset[k])) == Fraction(fields[k])
                   for k in ("min_order_size", "min_trade_increment", "price_increment")):
            raise Fail("sealed asset GET disagrees with the preflight asset response")
        store = Path(home) / "f3_provenance"
        store.mkdir(parents=True, exist_ok=True)
        (store / f"{public['provenance_sha256']}.json").write_bytes(PV.canon(record))
        (store / f"{record['body_sha256']}.raw").write_bytes(result.body)
        proj, ok, detail = public, True, {"provenance_sha256": public["provenance_sha256"]}
    except Fail as e:
        detail = str(e)
    except Exception:  # noqa: BLE001 - no private exception text in the public report
        detail = "internal error (details withheld)"
    _check(rep, CHECK, ok, detail)
    _check(rep, CHECK_P21, ok21, detail21)
    rep["legacy_proposed_policy"] = dict(rep.get("proposed_policy") or {}, status="LEGACY - not operative under --p21")
    rep["proposed_policy"] = ({"kind": "P21_ENVELOPE_POLICY", "status": "PROPOSED - P2.1 EnvelopePolicy; requires "
                               "Founder adoption (D2R) before any order", "digest": policy.digest(),
                               "fields": policy.fields(), "d11r_proposal": {"q_btc": S(p.q), "L": S(p.L),
                                                                          "reservation_usd": S(p.R)}}
                              if ok21 else None)
    for c in rep["checks"]:                                         # legacy sizing is not the operative policy
        if c["check"] == "Mode A size fits proposed R7/R8":
            c.update(result="INFO", required="no", detail={"legacy": c["detail"], "superseded_by": CHECK_P21})
    ready = rep["data"].get("execution_readiness")
    if isinstance(ready, dict):
        ready.update(policy_digest=policy.digest() if ok21 else None,
                     minimum_exitable_size_btc=S(p.q) if ok21 else None)
        for c in rep["checks"]:
            if c["check"] == "execution-readiness evidence present":
                missing = [m for m in c["detail"].get("missing", [])
                           if m not in ("policy_digest", "minimum_exitable_size_btc")]
                missing += [k for k in ("policy_digest", "minimum_exitable_size_btc") if not ready[k]]
                c.update(result="PASS" if not missing else "FAIL", detail={"evidence": ready, "missing": missing})
    rep["data"]["f3_d11r"] = {"s11_public_projection": proj, "kind": "F3_D11R_OPERATIONAL_V1" if proj else None}
    _recompute(rep)
    return rep


def run_gated(args):
    """preflight check --live-read-only --p21: the whole released run, under the existing FD-2 authority lock."""
    from . import preflight as PF
    if args.command != "check" or not args.live_read_only or args.minimum_profile or args.proposal_bid_headroom_bps:
        refuse("--p21 is only 'check --live-read-only' without sizing options")
    harness = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    release, symbol, asset_id = check_release(args.release_record, args.release_sha256, lambda: code_commit(harness), with_pair=True)
    home = BD.default_home()
    try:
        lock = BD.acquire_authority(home)
    except BD.BindingRefused:
        refuse("another Sentinel invocation holds the private authority lock")
    try:
        consume_release(home, release)                               # before credentials and any I/O
        t, now_ns, source, probe = PF.build_transport(args)          # existing credential path
        tap = QuoteTap(t)
        d = PF._out_dir(args.out, "check", now_ns)
        sink = []
        rep = PF.run_check(tap, now_ns, probe, clock=_now, account_sink=sink, symbol=symbol)
        rep["clock_skew"] = PF.clock_skew(tap.responses)
        rep["source"] = source
        sealed_observation(rep, dict(t._cred), home, args.prior_report, sink[0] if sink else None, tap, _now, symbol=symbol, asset_id=asset_id)
        PF.write_artifacts(d, {"preflight_report.json": rep})
        print(f"{rep['verdict']}  source={source}  folder={d}")
        code = 0
        if rep["verdict"] == "PREFLIGHT_PASS":
            try:
                BD.record_d11_receipt(home, os.path.join(d, "preflight_report.json"), sink[0] if sink else None)
                print("  account binding receipt: RECORDED (private domain; outcome only)")
            except BD.BindingRefused:
                print("  account binding receipt: REFUSED")
                code = 3
        else:
            code = 2
        sink.clear()
        for c in rep["checks"]:
            print(f"  {c['result']:<4} {c['check']}")
        return code
    finally:
        BD.release_authority(lock)
