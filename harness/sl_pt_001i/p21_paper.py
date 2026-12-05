"""FD-C (OFC-163/OFC-164): default-refusing P2.1 Alpaca PAPER composition. Developed OFFLINE; no release embedded.

Three separately released commands, each one-use, each refused before credentials or any I/O without its record:
    smoke  D15R  GET-only: one P2.1 proposal from fresh sealed metadata, then DECLINED. No POST object is constructed
                 (mode_a.readonly_broker over the GET-only ReadOnlyTransport) and the engine's send gate stays closed.
    stepf  Step F GET-only: fresh STEP_F feasibility under the exact adopted policy, exported as the operational
                 renewal P21_D11_TIER2_F3_OPERATIONAL_V1 (FD-C-2) and receipted under the existing FD-2 binding.
    run    D13   order-capable: exactly one manually approved BUY (one attempt) and its manually approved EXIT(s), then
                 the operational closure P21_F3_OPERATIONAL_CLOSURE_V1 (FD-C-3). Requires a verified, fresh Step F
                 renewal; D13 never renews implicitly and stale or changed evidence refuses.

FD-C-1 boundary: P21PaperEngine admits exactly AlpacaPaperBroker and the sealed paper asset adapter. The synthetic
classes keep StubBroker-only admission; f3_operational (FD-A-1) and d11r_f3 (FD-B) are unchanged. No automatic
retry or submission (every order needs typed approval), no recovery execution (recovery stays refused), no
subsequent entry or top-up. Fees: the paper FILL activity carries no fee field, so fees are recorded as UNVERIFIED
evidence (never invented) and prevent closure certification, not a risk-reducing exit.
"""
import argparse
import contextlib
import dataclasses
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from . import binding as BD
from . import f3_provenance_live as PV
from . import f3_transport
from .f3_fixture import F3FixtureEngine
from .journal import Journal
from .ledger import Ledger
from .lifecycle import GovernanceRefusal, NS, S, propose_entry, Quote
from .mode_a import _AUTHORITY_LOCKS, acquire_lock, release_lock, state_dir_for
from .order_transport import AlpacaPaperBroker, PaperOrderTransport
from .p21 import EnvelopePolicy, freeze, normalize_asset

GATES = {"smoke": ("FD-D15R", "D15R_SMOKE_NON_SUBMITTING"),
         "stepf": ("FD-STEP-F", "STEP_F_RENEWAL_GET_ONLY"),
         "run": ("FD-D13", "D13_ONE_ROUND_TRIP")}
RELEASE_KEYS = {"gate", "scope", "candidate_commit", "policy_digest", "d11r_report_sha256", "experiment_id",
                "issued_utc", "expires_utc"}
OP_KIND = "P21_F3_OPERATIONAL_V1"
RENEWAL_KIND = "P21_D11_TIER2_F3_OPERATIONAL_V1"
CLOSURE_KIND = "P21_F3_OPERATIONAL_CLOSURE_V1"
RENEWAL_FILE, CLOSURE_FILE, ASSET_FILE, SUMS = ("P21_STEP_F_RENEWAL.json", "P21_OPERATIONAL_CLOSURE.json",
                                                "BTCUSD_asset.raw", "SHA256SUMS")
RENEWAL_MAX_AGE_S = 1800      # author-proposed staleness bound for Step F evidence at D13 start (reviewable)
HEX40, HEX64 = re.compile(r"[0-9a-f]{40}"), re.compile(r"[0-9a-f]{64}")
UTC = re.compile(r"20[0-9]{2}-(0[1-9]|1[0-2])-(0[1-9]|[12][0-9]|3[01])T([01][0-9]|2[0-3]):[0-5][0-9]:[0-5][0-9]Z")
EXPERIMENT = re.compile(r"[A-Z0-9][A-Z0-9-]{2,39}")
ACCOUNT_PUBLIC = ("status", "crypto_status", "currency", "multiplier", "shorting_enabled", "trading_blocked",
                  "account_blocked")
_now = time.time_ns


def refuse(why):
    raise SystemExit(f"refused: {why} (P2.1 paper execution is default-refused without its separate release)")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def _unique(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise ValueError("duplicate key")
    return out


def _utc_ns(text):
    return int(time.mktime(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ")) - time.timezone) * NS


# ---------------------------------------------------------------- release gate (before credentials or any I/O)
def code_identity(harness_dir):
    def git(*a):
        r = subprocess.run(["git", "-C", str(harness_dir), *a], capture_output=True, text=True)
        if r.returncode:
            refuse("cannot establish the running commit")
        return r.stdout.strip()
    if git("status", "--porcelain", "--untracked-files=no"):
        refuse("running checkout has modified tracked files")
    return git("rev-parse", "HEAD"), git("rev-parse", "HEAD^{tree}")


def check_release(command, path, typed_sha256, running_commit, now_ns):
    """Manual, operator-trusted record (OFC-139 trust model); scoped to one command; returns (record, sha256)."""
    gate, scope = GATES[command]
    if not path or not typed_sha256:
        refuse(f"no {gate} release record and typed SHA-256 supplied")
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
    if not isinstance(rec, dict) or set(rec) != RELEASE_KEYS or rec["gate"] != gate or rec["scope"] != scope:
        refuse(f"release record is not a {gate} {scope} release")
    if not all(isinstance(rec[k], str) for k in RELEASE_KEYS) or not all(UTC.fullmatch(rec[k]) for k in
                                                                          ("issued_utc", "expires_utc")):
        refuse("release times are not YYYY-MM-DDTHH:MM:SSZ")
    if not (HEX64.fullmatch(rec["policy_digest"]) and HEX64.fullmatch(rec["d11r_report_sha256"])
            and EXPERIMENT.fullmatch(rec["experiment_id"])):
        refuse("release policy, report or experiment identity malformed")
    if not _utc_ns(rec["issued_utc"]) <= now_ns < _utc_ns(rec["expires_utc"]):
        refuse("release is not yet valid or has expired")
    if not HEX40.fullmatch(rec["candidate_commit"]) or rec["candidate_commit"] != running_commit():
        refuse("release names a different commit than the running checkout")
    return rec, typed_sha256


def consume_release(home, release_sha256):
    d = Path(home) / "releases"
    d.mkdir(parents=True, exist_ok=True)
    try:
        with open(d / f"{release_sha256}.consumed", "x", encoding="ascii") as f:
            f.write("consumed\n")
    except FileExistsError:
        refuse("this release was already used (one run per release)")


# ---------------------------------------------------------------- adopted policy (D2R), exact
def policy_from_fields(fields):
    kw = {}
    for f in dataclasses.fields(EnvelopePolicy):
        v = fields["entry_minimum_upper" if f.name == "min_order_size" else f.name]
        kw[f.name] = Fraction(v) if isinstance(f.default, Fraction) else int(v) if type(f.default) is int else v
    pol = EnvelopePolicy(**kw)
    require(pol.fields() == fields, "adopted policy fields do not round-trip exactly")
    return pol


def adopted_policy(report_path, typed_digest, release):
    data = Path(report_path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == release["d11r_report_sha256"], "D11R report is not the released one")
    rep = json.loads(data)
    pp = rep.get("proposed_policy") or {}
    require(rep.get("verdict") == "PREFLIGHT_PASS" and pp.get("kind") == "P21_ENVELOPE_POLICY",
            "D11R report is not a passing P2.1 report")
    require(typed_digest == release["policy_digest"] == pp.get("digest"), "typed digest differs from adopted policy")
    pol = policy_from_fields(pp["fields"])
    require(pol.digest() == typed_digest, "adopted policy digest does not reproduce")
    return pol


# ---------------------------------------------------------------- engine (FD-C-1 seam: one broker type, one adapter)
class PaperSealedAdapter:
    """The sealed F-3 asset GET (f3_transport, unchanged). `getter` exists for offline injection only."""

    def __init__(self, credential_headers, getter=None):
        self._headers = dict(credential_headers)
        self._get = getter or f3_transport.alpaca_asset_get
        self.calls = 0

    def __repr__(self):
        return "PaperSealedAdapter(<credentials withheld>)"

    def get(self, stop):
        self.calls += 1
        return self._get(self._headers, stop)


def is_order_capable(broker):
    return isinstance(getattr(getattr(broker, "c", None), "transport", None), PaperOrderTransport) or \
        isinstance(getattr(getattr(getattr(broker, "c", None), "transport", None), "__self__", None),
                   PaperOrderTransport)


class P21PaperEngine(F3FixtureEngine):
    BROKERS = (AlpacaPaperBroker,)
    ADAPTERS = (PaperSealedAdapter,)
    OBS_SOURCE = PV.SOURCE
    PROV, F3_TAG, F3_KIND, OBS_KEY = PV, "F3_OPERATIONAL", OP_KIND, "f3_operational"

    def __init__(self, *args, scope, **kwargs):
        if scope not in GATES:
            raise GovernanceRefusal(["unknown P2.1 paper scope"])
        super().__init__(*args, d11r=False, execution_fixture=False, **kwargs)
        self.scope, self.send_released, self.renewal = scope, False, None

    def _read_asset(self, deadline, evidence):
        st = evidence["stage"]
        allowed = ((st == "STEP_F" and self.scope == "stepf")
                   or (st == "proposal" and (self.scope == "smoke" or self.renewed))
                   or (st == "send" and self.scope == "run" and self.send_released and self.renewed))
        if not allowed:
            raise ValueError(f"stage {st} not authorized under {self.scope}")
        if not self._binding_ok():
            raise ValueError("account binding refused")
        self.response = self.adapter.get(deadline)
        return self.response.body

    def _p21_offline(self):           # lifecycle's observation-bound send admission: the D13 composition only
        return (not self.recovery and self.scope == "run" and self.send_released and self.renewed
                and is_order_capable(self.broker))

    def renew(self, *a, **k):
        raise GovernanceRefusal(["no implicit renewal: Step F is a separate GET-only release (FD-C-2)"])

    def _fee_evidence_failures(self, fills, coid):
        noted = {r["body"]["fill_id"] for r in self.journal.of_type("OP_FEE_UNVERIFIED")}
        for row in fills:
            if isinstance(row, dict) and row.get("client_order_id") == coid and row.get("id") not in noted:
                noted.add(row.get("id"))
                self.journal.append("OP_FEE_UNVERIFIED", {"coid": coid, "fill_id": str(row.get("id")),
                                    "evidence": "paper FILL activity has no fee field; ledger uses gross fill"})
        return []

    def experiment_start(self):
        marks = [r["seq"] for r in self.journal.records if r["type"] == "P21_PAPER_EXPERIMENT"
                 and r["body"]["scope"] == "D13_ONE_ROUND_TRIP"]
        return marks[0] if marks else None

    def entry_used(self):
        start = self.experiment_start()
        if start is None:
            return False
        buys = {r["body"]["coid"] for r in self.journal.records[start:]
                if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"}
        return any(r["type"] == "FILL" and r["body"]["coid"] in buys for r in self.journal.records[start:])

    def _proposal(self, side):
        if side == "BUY" and self.entry_used():
            self.journal.append("P21_PROPOSAL_REFUSED", {"side": "BUY", "failures": ["single round trip"]})
            raise GovernanceRefusal(["single round trip: an entry already filled; no subsequent entry or top-up"])
        return super()._proposal(side)

    def mark(self, scope, release, release_sha256, extra=None):
        self.journal.append("P21_PAPER_EXPERIMENT", dict({"scope": scope, "experiment_id": release["experiment_id"],
                            "release_sha256": release_sha256, "candidate_commit": release["candidate_commit"],
                            "policy_digest": self.policy.digest()}, **(extra or {})))

    def accept_renewal(self, folder, release, now_ns):
        """D13 entry condition: a verified, fresh, same-experiment Step F renewal matching the live ledger."""
        doc = verify_renewal(folder, max_age_ns=RENEWAL_MAX_AGE_S * NS, now_ns=now_ns,
                             provenance=self.provenance_dir)
        require(doc["release"]["experiment_id"] == release["experiment_id"], "renewal belongs to another experiment")
        require(doc["policy"]["digest"] == self.policy.digest() == release["policy_digest"], "renewal policy differs")
        require(doc["d11r_report_sha256"] == release["d11r_report_sha256"], "renewal D11R basis differs")
        require(Fraction(doc["account"]["cash"]) == self.ledger.cash and self.ledger.held_btc == 0
                and self.position_state() == "FLAT", "account state changed since Step F: stale renewal refused")
        self.renewal, self.renewed = doc, True
        return doc


@contextlib.contextmanager
def paper_invocation(scope, policy, broker, market, state_root, binding_report, credential_headers, *, home,
                     monotonic, getter=None):
    """Order reused from f3_operational.f3_invocation: account read, authority lock, binding, state lock, resume."""
    if scope not in GATES or type(broker) is not AlpacaPaperBroker or type(policy) is not EnvelopePolicy:
        raise GovernanceRefusal(["P2.1 paper composition requires the paper broker and the adopted policy"])
    if (scope == "run") != is_order_capable(broker):
        raise GovernanceRefusal(["only D13 may hold an order-capable broker; smoke and Step F are GET-only"])
    adapter = PaperSealedAdapter(credential_headers, getter)
    authority = state_lock = None
    try:
        acct = broker.get_account()
        account_id = acct.get("id") if isinstance(acct, dict) else None
        authority = BD.acquire_authority(home)
        verifier = BD.bind_execution(home, state_root, binding_report, account_id)
        d = state_dir_for(state_root, "paper")          # the one account-bound journal (no migration)
        state_lock = acquire_lock(d)
        _AUTHORITY_LOCKS[state_lock] = authority
        private = Path(d) / "f3_operational_provenance"
        private.mkdir(mode=0o700, exist_ok=True)
        engine = P21PaperEngine(Ledger(Fraction(0)), Journal(os.path.join(d, "journal.jsonl")), broker, policy,
                                market, adapter=adapter, binding_check=lambda: not verifier(broker.get_account()),
                                monotonic=monotonic, provenance_dir=private, scope=scope)
        engine._receipt = (home, binding_report, account_id)
        engine.journal.append("ACCOUNT_BINDING_CHECK", {"outcome": "PASS"})
        engine.resume_authority()
    except BD.BindingRefused as e:
        _release(state_lock, authority)
        raise GovernanceRefusal(e.failures + ["(CX-02 private account binding)"]) from None
    except BaseException:
        _release(state_lock, authority)
        raise
    try:
        yield engine, account_id
    finally:
        _release(state_lock, authority)


def _release(state_lock, authority):
    if state_lock:
        release_lock(state_lock)
    else:
        BD.release_authority(authority)


# ---------------------------------------------------------------- FD-C-2 operational renewal export / reader
def _write(folder, files):
    folder.mkdir(parents=True)
    sums = []
    for name, data in files.items():
        (folder / name).write_bytes(data)
        sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
    (folder / SUMS).write_text("".join(sorted(sums)), encoding="ascii")
    return folder


def _read(folder, name):
    sums = {}
    for line in (folder / SUMS).read_text(encoding="ascii").splitlines():
        digest, fname = line.split("  ", 1)
        sums[fname] = digest
    data = (folder / name).read_bytes()
    require(sums.get(name) == hashlib.sha256(data).hexdigest(), f"{name} does not match {SUMS}")
    return data, sums


def export_renewal(engine, acct, release, release_sha256, candidate, out):
    """From the actual captured Step F records only (no fabricated rows)."""
    J = engine.journal.records
    feas = [r for r in J if r["type"] == "P21_FEASIBILITY" and r["body"]["stage"] == "STEP_F"][-1]
    obs = engine.observations[feas["body"]["observation_digest"]]
    meta = next(r for r in J if r["type"] == "P21_METADATA" and r["body"]["observation_digest"] == obs["observation_digest"])
    rec = [r for r in J if r["type"] == "RECONCILE"][-1]
    raw = engine.raw_assets[obs["raw_sha256"]]
    b, pol = feas["body"], engine.policy
    doc = {"kind": RENEWAL_KIND, "source": PV.SOURCE, "candidate": candidate,
           "policy": {"digest": pol.digest(), "fields": pol.fields()},
           "d11r_report_sha256": release["d11r_report_sha256"],
           "release": {"sha256": release_sha256, "experiment_id": release["experiment_id"]},
           "stage": "STEP_F", "side": "BUY",
           "observation": {"observation_digest": obs["observation_digest"], "raw_sha256": obs["raw_sha256"],
                           "fields": obs["observation"]["fields"],
                           "start_utc_ns": obs["start_utc_ns"], "received_utc_ns": obs["received_utc_ns"],
                           "s11_public": obs["observation"][engine.OBS_KEY]["public"]},
           "quote": b["quote"], "bar_t_ns": b["bar_t_ns"], "created_ns": b["created_ns"],
           "account": dict({k: S(Fraction(str(acct[k]))) for k in ("cash", "equity")},
                           **{k: str(acct.get(k)) for k in ACCOUNT_PUBLIC}),
           "exposure": {"held_btc": S(engine.ledger.held_btc), "position_state": engine.position_state(),
                        "open_orders": "0", "reconcile_ok": rec["body"]["ok"]},
           "binding": {"verified": "yes"},
           "journal": {"metadata_seq": meta["seq"], "feasibility_seq": feas["seq"], "reconcile_seq": rec["seq"],
                       "head_seq": J[-1]["seq"], "head_hash": J[-1]["hash"]},
           "feasibility": {"q": b["q"], "L": b["L"], "R": b["R"], "account_cash": b["account_cash"],
                           "account_equity": b["account_equity"], "result": "PASS"}}
    data = jcs_bytes(doc) + b"\n"
    folder = _write(Path(out), {RENEWAL_FILE: data, ASSET_FILE: raw})
    verify_renewal(folder, provenance=engine.provenance_dir)          # the reader must accept what was written
    return folder / RENEWAL_FILE


def verify_renewal(folder, *, max_age_ns=None, now_ns=None, provenance=None):
    """Independent recomputation: policy (freeze), sizing (propose_entry), freshness, risk gates, S11 linkage."""
    folder = Path(folder)
    data, _ = _read(folder, RENEWAL_FILE)
    raw, _ = _read(folder, ASSET_FILE)
    doc = json.loads(data, object_pairs_hook=_unique)
    require(doc.get("kind") == RENEWAL_KIND and doc.get("source") == PV.SOURCE, "not an operational renewal")
    acct, ob, fz, ex = doc["account"], doc["observation"], doc["feasibility"], doc["exposure"]
    require(set(acct) == {"cash", "equity", *ACCOUNT_PUBLIC}, "account projection is not the public-safe set")
    require(acct["status"] == "ACTIVE" and acct["crypto_status"] == "ACTIVE" and acct["shorting_enabled"] == "False"
            and acct["trading_blocked"] == "False" and acct["account_blocked"] == "False"
            and acct["multiplier"] == "1", "account not eligible")
    pol = freeze(acct["cash"], acct["equity"], raw)
    require(pol.digest() == doc["policy"]["digest"] and pol.fields() == doc["policy"]["fields"],
            "policy does not reproduce from the captured account and asset")
    require(hashlib.sha256(raw).hexdigest() == ob["raw_sha256"] == ob["s11_public"]["raw_sha256"], "raw asset unlinked")
    require(normalize_asset(raw, pol) == ob["fields"] == ob["s11_public"]["fields"], "asset fields unlinked")
    q = doc["quote"]
    quote = Quote(Fraction(q["bid"]), Fraction(q["ask"]), int(q["t_ns"]))
    created = int(doc["created_ns"])
    require(0 < quote.bid < quote.ask and 0 <= created - quote.t_ns <= pol.freshness_s * NS, "quote invalid or stale")
    require(0 <= created - int(ob["received_utc_ns"]) <= pol.metadata_age_s * NS, "metadata stale at feasibility")
    p = propose_entry("OPERATIONAL_TEST", quote, int(doc["bar_t_ns"]), created, Fraction(acct["cash"]), pol)
    require((S(p.q), S(p.L), S(p.R)) == (fz["q"], fz["L"], fz["R"]), "sizing does not reproduce")
    require(p.R <= min(Fraction(acct["cash"]), pol.max_buy_reservation) and p.q * p.L <= pol.max_btc_notional
            and Fraction(acct["equity"]) >= pol.equity_buy_gate and fz["result"] == "PASS", "risk gate failure")
    require(ex == {"held_btc": "0", "position_state": "FLAT", "open_orders": "0", "reconcile_ok": "yes"}
            and doc["binding"] == {"verified": "yes"}, "not flat, reconciled and bound at Step F")
    if provenance is not None:
        record = json.loads((Path(provenance) / (ob["s11_public"]["provenance_sha256"] + ".json")).read_bytes())
        PV.verify_pair(ob["s11_public"], record, raw, normalize=normalize_asset,
                       journal_seq=ob["s11_public"]["journal_seq"],
                       expect={"stage": "STEP_F", "side": "BUY", "policy_digest": pol.digest(), "proposal_id": ""})
    if max_age_ns is not None:
        require(0 <= now_ns - int(ob["received_utc_ns"]) <= max_age_ns, "Step F renewal is stale")
    return doc


# ---------------------------------------------------------------- FD-C-3 operational closure export / reader
def derive_closure(records, start_seq):
    """Classification from the journal alone (used by the exporter and, independently, by the reader)."""
    R = [r for r in records if r["seq"] >= start_seq]
    intents = {r["body"]["coid"]: r["body"] for r in R if r["type"] == "SEND_INTENT"}
    terminal = {r["body"]["coid"]: r["body"] for r in R if r["type"] == "TERMINAL"}
    fills = [r["body"] for r in R if r["type"] == "FILL" and r["body"]["coid"] in intents]
    fee_unverified = {r["body"]["fill_id"] for r in R if r["type"] == "OP_FEE_UNVERIFIED"}
    net = {"buy": Fraction(0), "sell": Fraction(0)}
    for f in fills:
        net[intents[f["coid"]]["request"]["side"]] += Fraction(f["qty"])
    held = net["buy"] - net["sell"]
    unresolved = sorted(set(intents) - set(terminal)) + [r["type"] for r in R if r["type"] in
                                                           ("LEDGER_HALT", "FILLS_INVALID", "FILLS_UNVERIFIED")]
    recs = [r for r in R if r["type"] == "RECONCILE"]
    last_fill = max([r["seq"] for r in R if r["type"] == "FILL"], default=-1)
    reconciled = bool(recs) and recs[-1]["seq"] > last_fill and recs[-1]["body"]["ok"] == "yes" \
        and Fraction(recs[-1]["body"]["ledger"]["held_btc"]) == held
    residual = [r["body"] for r in R if r["type"] == "P21_RESIDUAL"]
    if net["buy"] == 0 and not unresolved:
        cls = "NO_ENTRY"
    elif unresolved or not reconciled or not residual:
        cls = "UNRESOLVED"
    elif held == 0 and residual[-1]["state"] == "EXACT_ZERO":
        cls = "ROUND_TRIP_COMPLETED_FLAT"
    else:
        cls = "RESIDUAL"
    reasons = ([] if cls == "ROUND_TRIP_COMPLETED_FLAT" else [f"classification {cls}"]) + \
        (["fee evidence unverified for fill(s)"] if any(f["fill_id"] in fee_unverified for f in fills) else [])
    return {"classification": cls, "held_btc": S(held), "bought_btc": S(net["buy"]), "sold_btc": S(net["sell"]),
            "unresolved": unresolved, "reconciled_after_last_fill": "yes" if reconciled else "no",
            "residual_state": residual[-1]["state"] if residual else "UNAVAILABLE",
            "certified": "yes" if not reasons else "no", "certification_blockers": reasons}


def export_closure(engine, release, release_sha256, candidate, out):
    J, start = engine.journal.records, engine.experiment_start()
    require(start is not None, "no D13 experiment in this journal")
    R = [r for r in J if r["seq"] >= start]
    auths = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "AUTHORIZATION"}
    props = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "PROPOSAL"}
    orders = []
    for r in R:
        if r["type"] != "SEND_INTENT":
            continue
        b, c = r["body"], r["body"]["coid"]
        term = next((t["body"] for t in R if t["type"] == "TERMINAL" and t["body"]["coid"] == c), None)
        a = auths.get(b["proposal_id"], {})
        orders.append({"coid": c, "proposal_id": b["proposal_id"], "intent_seq": r["seq"],
                       "request_sha256": b["request_sha256"], "side": b["request"]["side"],
                       "qty": b["request"]["qty"], "limit_price": b["request"]["limit_price"],
                       "t_intent_ns": b["t_intent_ns"],
                       "approved": a or "UNAVAILABLE",
                       "proposal_quote": props.get(b["proposal_id"], {}).get("quote"),
                       "terminal": {k: term[k] for k in ("status", "outcome", "filled_qty")} if term else "UNRESOLVED",
                       "fills": [{"fill_id": f["body"]["fill_id"], "qty": f["body"]["qty"], "price": f["body"]["price"],
                                  "seq": f["seq"], "fee": "UNVERIFIED"}
                                 for f in R if f["type"] == "FILL" and f["body"]["coid"] == c]})
    events = [{"seq": r["seq"], "type": r["type"]} for r in R if r["type"] in (
        "AMBIGUOUS", "AMBIGUOUS_QUERY", "AMBIGUOUS_RESOLVED", "LEDGER_HALT", "STATE_DRIFT_SINCE_LAST_RECONCILE",
        "SEND_GATE_REFUSED", "APPROVAL_REFUSED", "DECLINED", "NOT_SENT", "REJECTED", "FILLS_INVALID",
        "FILLS_UNVERIFIED", "FILLS_PENDING", "P21_PROPOSAL_REFUSED", "AUTHORITY_REFUSED")]
    doc = {"kind": CLOSURE_KIND, "source": PV.SOURCE, "candidate": candidate,
           "policy_digest": engine.policy.digest(), "d11r_report_sha256": release["d11r_report_sha256"],
           "renewal_sha256": hashlib.sha256(jcs_bytes(engine.renewal) + b"\n").hexdigest() if engine.renewal else None,
           "release": {"sha256": release_sha256, "experiment_id": release["experiment_id"]},
           "journal": {"anchor_seq": start, "head_seq": J[-1]["seq"], "head_hash": J[-1]["hash"],
                       "anchor_hash": J[start]["hash"]},
           "orders": orders, "events": events, "outcome": derive_closure(J, start)}
    data = jcs_bytes(doc) + b"\n"
    journal_bytes = Path(engine.journal.path).read_bytes()
    folder = _write(Path(out), {CLOSURE_FILE: data, "journal.jsonl": journal_bytes})
    verify_closure(folder)
    return folder / CLOSURE_FILE


def verify_closure(folder):
    folder = Path(folder)
    data, _ = _read(folder, CLOSURE_FILE)
    jdata, _ = _read(folder, "journal.jsonl")
    doc = json.loads(data, object_pairs_hook=_unique)
    require(doc.get("kind") == CLOSURE_KIND, "not an operational closure")
    tmp = folder / ".verify_journal.jsonl"
    try:
        tmp.write_bytes(jdata)
        j = Journal(str(tmp))
        require(j.verify(), "journal hash chain broken")
        records = j.records
    finally:
        tmp.unlink()
    start = doc["journal"]["anchor_seq"]
    require(records[start]["hash"] == doc["journal"]["anchor_hash"] and records[start]["type"] == "P21_PAPER_EXPERIMENT"
            and records[-1]["hash"] == doc["journal"]["head_hash"], "journal anchor or head differs")
    require(records[start]["body"]["experiment_id"] == doc["release"]["experiment_id"], "experiment differs")
    require(derive_closure(records, start) == doc["outcome"], "closure outcome does not re-derive from the journal")
    for o in doc["orders"]:
        intent = records[o["intent_seq"]]
        require(intent["type"] == "SEND_INTENT" and intent["body"]["coid"] == o["coid"]
                and sha256_hex(jcs_bytes(intent["body"]["request"])) == o["request_sha256"], "order not in journal")
    return doc


# ---------------------------------------------------------------- CLI (each command refused without its release)
def main(argv=None):
    from . import preflight as PRE
    from .live_market import LiveMarket
    from .mode_a import readonly_broker
    from .transport import ReadOnlyTransport
    ap = argparse.ArgumentParser(prog="sl_pt_001i.p21_paper")
    ap.add_argument("command", choices=tuple(GATES))
    ap.add_argument("--release-record")
    ap.add_argument("--release-sha256")
    ap.add_argument("--adopt-policy-digest", required=True)
    ap.add_argument("--d11r-report", required=True, help="the accepted D11R report (D2R basis)")
    ap.add_argument("--journal-dir", required=True, help="the registered paper state root (outside the repository)")
    ap.add_argument("--out", required=True, help="new evidence folder (outside the repository)")
    ap.add_argument("--renewal", help="run only: the Step F renewal folder")
    args = ap.parse_args(argv)
    harness = Path(__file__).resolve().parent.parent
    rec, sha = check_release(args.command, args.release_record, args.release_sha256,
                             lambda: code_identity(harness)[0], _now())
    if (args.command == "run") != bool(args.renewal):
        refuse("--renewal is required for run and only for run")
    try:
        policy = adopted_policy(args.d11r_report, args.adopt_policy_digest, rec)
    except (OSError, ValueError, KeyError) as e:
        refuse(f"adopted policy: {e}")
    home = BD.default_home()
    consume_release(home, sha)                                       # before credentials and any I/O
    key, sec = os.environ.get(PRE.ENV_KEY), os.environ.get(PRE.ENV_SECRET)
    if not key or not sec:
        refuse(f"set {PRE.ENV_KEY} and {PRE.ENV_SECRET} in this shell (never printed)")
    cred = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
    market = LiveMarket(ReadOnlyTransport())
    if args.command == "run":
        from .order_transport import paper_broker                   # the ONLY order-capable construction
        broker, _ = paper_broker(cred)
    else:
        broker = readonly_broker(ReadOnlyTransport(cred))
    binding_report = (Path(args.renewal) / RENEWAL_FILE) if args.command == "run" else args.d11r_report
    candidate = dict(zip(("commit", "tree"), code_identity(harness)))
    return execute(args.command, policy, broker, market, args.journal_dir, str(binding_report), cred, rec, sha,
                   candidate, Path(args.out), home=home, renewal=args.renewal, read_input=input, write=print)


def execute(command, policy, broker, market, state_root, binding_report, cred, rec, sha, candidate, out, *, home,
            renewal=None, read_input, write, monotonic=time.monotonic_ns, getter=None):
    scope = GATES[command][1]
    try:
        with paper_invocation(command, policy, broker, market, state_root, binding_report, cred, home=home,
                              monotonic=monotonic, getter=getter) as (eng, account_id):
            if command == "smoke":
                eng.mark(scope, rec, sha)
                p = eng._proposal("BUY")
                eng.record_proposal(p)
                write(f"D15R SMOKE proposal {p.proposal_id[:12]} BUY q={S(p.q)} L={S(p.L)} R={S(p.R)} "
                      f"(non-submitting: declined whatever is typed)")
                read_input("type anything: ")
                eng.decline(p)
                write("SMOKE_DECLINED")
                return 0
            if command == "stepf":
                eng.mark(scope, rec, sha)
                acct = broker.get_account()
                eng.check_feasibility("STEP_F", acct["cash"], acct["equity"])
                eng.reconcile()                                      # fresh broker reconciliation, journaled
                path = export_renewal(eng, acct, rec, sha, candidate, out)
                BD.check_renewal_binding(home, binding_report, account_id)
                BD.record_d11_receipt(home, str(path), account_id)
                write(f"STEP_F_RENEWAL_EXPORTED  folder={out}")
                return 0
            eng.accept_renewal(renewal, rec, eng.clock())
            eng.send_released = True
            eng.mark(scope, rec, sha, {"renewal_sha256": hashlib.sha256(
                (Path(renewal) / RENEWAL_FILE).read_bytes()).hexdigest()})

            def approve(p):
                write(f"PROPOSAL {p.side} {p.proposal_id[:12]} q={S(p.q)} L={S(p.L)} R={S(p.R)} "
                      f"-- type APPROVE {p.proposal_id[:12]} to approve; anything else declines")
                return read_input("> ")
            res = eng.run(approve, max_entry_attempts=1)
            path = export_closure(eng, rec, sha, candidate, out)
            outcome = json.loads(path.read_bytes())["outcome"]
            write(f"{outcome['classification']}  certified={outcome['certified']}  folder={out}")
            return 0
    except GovernanceRefusal as e:
        raise SystemExit("refused: " + "; ".join(e.failures)) from None


if __name__ == "__main__":
    sys.exit(main())
