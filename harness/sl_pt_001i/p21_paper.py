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
subsequent entry or top-up. Fees (OFC-167 X1): Alpaca documents that the crypto fee is charged on the credited asset
(BUY: BTC, SELL: USD) and that CFEE activities post end of day. A venue shortfall within f_res of the credited amount
is resynced from the venue reading as OP_FEE_PENDING (unattributed, never a guessed fee); exits are sized on that
venue-reconciled quantity; while any shortfall is unattributed the outcome is EXITED_PENDING_ATTRIBUTION, never flat;
certification needs positive, attributable fee evidence (none is collected here). Anything else fails closed.
FD-C-4 (OFC-170): D13 carries an entry deadline (issued + 5 min) and a risk-reducing exit deadline (+ 20 min), each
checked at the final transport boundary; a further EXIT after a terminally resolved one is a new, manually approved
proposal on freshly reconciled inventory. FD-C-5: 300 s Step F handoff plus fresh PRE_START; commit and tree pinned.
FD-AUTH-1 (OFC-199): `start` (FD-D13S) is the same D13 round trip under ONE separately released human START: no
per-order prompt; each AUTHORIZATION is recorded as machine-issued under "SINGLE_START:<release sha256>" (never as a
human approval); the START record binds a reservation cap (never widens policy) and a verified NO_ENTRY predecessor
closure in the same journal (history read, never changed); latency is exported as P21_LATENCY.json. The manual `run`
path is unchanged.
MVA-001: `trip` (FD-TRIP) is the repeatable D13 round trip: identity, predecessor, cap and session come from the release, never
from code; every order needs typed founder approval. `dispose` (FD-DISPOSE) is GET-only: it records the founder's disposition of
a flat account's unresolved history. `run` and `start` keep their spent one-trip locks.
"""
import argparse
import contextlib
import dataclasses
import hashlib
import json
import hmac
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
from . import reality, paper_pair as pair
from .f3_fixture import F3FixtureEngine
from .journal import Journal, JournalError
from .ledger import Ledger
from .broker import BrokerReadError
from .lifecycle import (DAY_NS, GovernanceRefusal, NS, S, propose_entry, Quote, ceil_to, first_contact_quantity,
                        reservation_for)
from .mode_a import _AUTHORITY_LOCKS, acquire_lock, release_lock, state_dir_for
from .order_transport import AlpacaPaperBroker, PaperOrderTransport
from .p21 import EQUITY_FLOOR, EnvelopePolicy, freeze, normalize_asset

GATES = {"smoke": ("FD-D15R", "D15R_SMOKE_NON_SUBMITTING"),
         "stepf": ("FD-STEP-F", "STEP_F_RENEWAL_GET_ONLY"),
         "run": ("FD-D13", "D13_ONE_ROUND_TRIP"),
         "start": ("FD-D13S", "D13S_SINGLE_START_ROUND_TRIP"),
         "trip": ("FD-TRIP", "D13T_MANUAL_TRIP"),                    # MVA-001
         "dispose": ("FD-DISPOSE", "TRIP_DISPOSITION_GET_ONLY")}      # FD-AUTH-1 (OFC-199): one human START
ORDER_COMMANDS = ("run", "start", "trip")
D13_SCOPES = ("D13_ONE_ROUND_TRIP", "D13S_SINGLE_START_ROUND_TRIP", "D13T_MANUAL_TRIP")
CLOSED = ("NO_ENTRY", "ROUND_TRIP_COMPLETED_FLAT", "EXITED_PENDING_ATTRIBUTION")      # MVA-001: venue BTC exactly zero, reconciled
REREADS, REREAD_WAIT_S, REREAD_DEADLINE_S = 5, 10, 60                                 # MVA-001 D2
START_KEYS = {"predecessor_closure_sha256", "max_buy_reservation_usd", "entry_limit_headroom_bps",
              "session_transition", "session_end_utc"}
# OFC-218 (supersedes the OFC-203 binding): the ONE authorized predecessor of the ONE RT03 single-START successor is
# the exact RT02 single-START attempt (FD-D13S release 920ed3c7..., closed NO_ENTRY: IOC canceled, zero fill).
# OFC-203 history: RT02 itself was bound to the OFC-197 manual closure 962e94dc... / release 3332fc3d...
# OFC-237 (supersedes the OFC-218 binding): the ONE RT04 successor is bound to the exact RT03 single-START attempt
# (FD-D13S release 3e583c71..., closed NO_ENTRY unsent: authorization killed by the exhausted seq3 session, R19).
# History: RT03 was bound to RT02 closure 2f973d44... / release 920ed3c7...
AUTHORIZED_PREDECESSOR_CLOSURE = "82c23a83c7da76e25e65f10da839c6c802de063991ae7e645199c48a97d53ce1"
AUTHORIZED_PREDECESSOR_RELEASE = "3e583c71cdedaa123bbf7708e669045296963f7046d27c5a7edbad48100dc7c9"
AUTHORIZED_PREDECESSOR_SCOPE = "D13S_SINGLE_START_ROUND_TRIP"
AUTHORIZED_PRIOR_STARTS = 2              # RT02 and RT03: the only START attempts that may precede RT04 (no chaining)
# FD-MKT-1 (OFC-218): fixed, release-scoped BUY limit headroom, START only. L = ceil(ask * (1 + 5 bp)) at proposal, with
# fail-closed validation that L >= the fresh send ask. No repricing, no entry retry; EXIT pricing unchanged.
ENTRY_HEADROOM_BPS = "5"
# OFC-220: release admission binds the ONE RT03 experiment identity exactly, and the FD-C-7R $15 START reservation
# ceiling (a START cap may be lower, never higher; it never widens policy).
AUTHORIZED_EXPERIMENT_ID = "SLPT001-P21-RT04"
MAX_START_RESERVATION = Fraction("15.00")
# FD-SESSION-1 (OFC-237): ONE explicitly governed new research session for RT04, opened by the released START itself
# (never by exhaustion, never reusable). Session boundary: session_end = entry_deadline + the adopted R17 entry cutoff
# (D2R entry_cutoff_s = 1800 s), so R17 is unweakened and closes entries exactly at the FD-C-4 entry deadline; the
# session is bounded (issued + 2100 s), not indefinite. R19 3/session and rolling 6/24 h, R20 and history unchanged.
SESSION_TRANSITION = "FD-SESSION-1"
TRIP_SESSION = "FD-MVA-001"             # MVA-001 D4: each trip's release opens its session, only after the previous one ended
SESSIONS = {"start": SESSION_TRANSITION, "trip": TRIP_SESSION}
SESSION_R17_CUTOFF_S = 1800
RESERVATION = re.compile(r"(0|[1-9][0-9]{0,3})\.[0-9]{2}")
LATENCY_KIND, LATENCY_FILE = "P21_EXECUTION_LATENCY_V1", "P21_LATENCY.json"
RELEASE_KEYS = {"gate", "scope", "candidate_commit", "policy_digest", "d11r_report_sha256", "experiment_id",
                "issued_utc", "expires_utc"}
OP_KIND = "P21_F3_OPERATIONAL_V1"
RENEWAL_KIND = "P21_D11_TIER2_F3_OPERATIONAL_V1"
CLOSURE_KIND = "P21_F3_OPERATIONAL_CLOSURE_V1"
RENEWAL_FILE, CLOSURE_FILE, ASSET_FILE, SUMS = ("P21_STEP_F_RENEWAL.json", "P21_OPERATIONAL_CLOSURE.json",
                                                "BTCUSD_asset.raw", "SHA256SUMS")
D13_DEADLINE_KEYS = {"entry_deadline_utc", "exit_deadline_utc"}
ENTRY_WINDOW_S, EXIT_WINDOW_S = 300, 1200      # FD-C-4 (OFC-170): adopted governance durations
HANDOFF_S = 300                                # FD-C-5 (OFC-170): adopted Step F -> D13 handoff, with PRE_START
# OFC-167 X3 (superseded by FD-C-5 below): no handoff interval was adopted. D13 admission uses the existing 15 s quote/metadata limit
# (policy.freshness_s) measured from the renewal's own evidence times, plus a fresh PRE_START feasibility at START.
# A longer founder-adopted handoff interval would replace only this bound (see the OFC-167 return).
AFTER_RENEWAL_FORBIDDEN = {"SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "AUTHORIZATION", "P21_PAPER_EXPERIMENT",
                           "P21_FEASIBILITY", "LEDGER_HALT", "AMBIGUOUS"}
EVENT_TYPES = ("AMBIGUOUS", "AMBIGUOUS_QUERY", "AMBIGUOUS_RESOLVED", "LEDGER_HALT", "STATE_DRIFT_SINCE_LAST_RECONCILE",
               "SEND_GATE_REFUSED", "APPROVAL_REFUSED", "AUTHORIZATION_KILLED", "DECLINED", "NOT_SENT", "REJECTED",
               "FILLS_INVALID", "FILLS_UNVERIFIED", "FILLS_PENDING", "P21_PROPOSAL_REFUSED", "OP_DEADLINE",
               "OP_FEE_PENDING", "P21_ATTEMPT_END")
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
    keys = RELEASE_KEYS | (D13_DEADLINE_KEYS if command in ORDER_COMMANDS else set()) | \
        (START_KEYS if command in SESSIONS else {"predecessor_closure_sha256"} if command == "dispose" else set())
    if isinstance(rec, dict) and pair.KEYS.intersection(rec):
        if command not in ("stepf", "trip"):
            refuse("selected pair only allowed for Step F and manual trip")
        try:
            pair.released(rec)
        except ValueError as exc:
            refuse(str(exc))
        keys |= pair.KEYS
    if not isinstance(rec, dict) or set(rec) != keys or rec["gate"] != gate or rec["scope"] != scope:
        refuse(f"release record is not a {gate} {scope} release")
    times = ("issued_utc", "expires_utc") + (tuple(sorted(D13_DEADLINE_KEYS)) if command in ORDER_COMMANDS else ())
    if not all(isinstance(rec[k], str) for k in keys) or not all(UTC.fullmatch(rec[k]) for k in times):
        refuse("release times are not YYYY-MM-DDTHH:MM:SSZ")
    if command == "start" and rec["predecessor_closure_sha256"] != AUTHORIZED_PREDECESSOR_CLOSURE:
        refuse("single START is authorized only after the exact authorized predecessor closure (OFC-237: RT03 NO_ENTRY)")
    if command in SESSIONS and (rec["session_transition"] != SESSIONS[command] or not UTC.fullmatch(rec["session_end_utc"])
                               or _utc_ns(rec["session_end_utc"]) != _utc_ns(rec["entry_deadline_utc"]) + SESSION_R17_CUTOFF_S * NS):
        refuse(f"FD-SESSION-1: session_transition must be \"{SESSIONS[command]}\" and session_end_utc = entry deadline + 1800 s")
    if command in SESSIONS and rec["entry_limit_headroom_bps"] != ENTRY_HEADROOM_BPS:
        refuse("FD-MKT-1 entry_limit_headroom_bps must be exactly \"5\"")
    if command == "dispose" and not HEX64.fullmatch(rec["predecessor_closure_sha256"]):
        refuse("predecessor closure digest malformed")
    if command in SESSIONS and not (HEX64.fullmatch(rec["predecessor_closure_sha256"])
                                   and RESERVATION.fullmatch(rec["max_buy_reservation_usd"])
                                   and Fraction(rec["max_buy_reservation_usd"]) > 0):
        refuse("single-START predecessor closure digest or reservation cap malformed")
    if command in SESSIONS and Fraction(rec["max_buy_reservation_usd"]) > MAX_START_RESERVATION:
        refuse("single-START reservation cap exceeds the FD-C-7R $15.00 ceiling")
    if command == "start" and rec["experiment_id"] != AUTHORIZED_EXPERIMENT_ID:
        refuse(f"single START is authorized only for experiment {AUTHORIZED_EXPERIMENT_ID}")
    if command in ORDER_COMMANDS and not (
            _utc_ns(rec["entry_deadline_utc"]) == _utc_ns(rec["issued_utc"]) + ENTRY_WINDOW_S * NS
            and _utc_ns(rec["exit_deadline_utc"]) == _utc_ns(rec["entry_deadline_utc"]) + EXIT_WINDOW_S * NS
            and rec["expires_utc"] == rec["exit_deadline_utc"]):
        refuse("D13 deadlines are not FD-C-4: entry = issued + 5 min, exit = entry + 20 min = expiry")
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
        if f.name in ("asset_id","max_order_size") and f.name not in fields:
            continue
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
    require((pol.symbol, pol.asset_id) == pair.released(release), "policy instrument differs from release")
    require(pol.digest() == typed_digest, "adopted policy digest does not reproduce")
    require(pol.equity_buy_gate >= EQUITY_FLOOR, "adopted policy equity floor is below $2700 (R12)")
    return pol


# ---------------------------------------------------------------- engine (FD-C-1 seam: one broker type, one adapter)
class PaperSealedAdapter:
    """The sealed F-3 asset GET (f3_transport, unchanged). `getter` exists for offline injection only."""

    def __init__(self, credential_headers, getter=None, *, symbol=pair.BTC):
        self.symbol = symbol
        self._headers = dict(credential_headers)
        self._get = getter or (lambda headers, stop: f3_transport.alpaca_asset_get(headers, stop, symbol=self.symbol))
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
        self.attempt_seq = None
        self.deadlines = {}              # FD-C-4: {"BUY": entry deadline, "EXIT": exit deadline} (UTC ns)
        self.start_approver = None       # FD-AUTH-1: set only under a released single START; never "founder"
        self.max_buy_r = None            # FD-AUTH-1: reservation cap bound by the START record (never widens)
        self.entry_headroom = None       # FD-MKT-1: BUY headroom fraction, set only under a released single START

    def _bound_pair(self, broker, policy):
        if type(broker) is not AlpacaPaperBroker or (broker.symbol, broker.asset_id) != (policy.symbol, policy.asset_id):
            raise GovernanceRefusal(["paper broker instrument mismatch"])
        return broker.symbol

    def _read_asset(self, deadline, evidence):
        if self.adapter.symbol != self.instrument:
            raise GovernanceRefusal(["asset endpoint mismatch"])
        st = evidence["stage"]
        allowed = ((st == "STEP_F" and self.scope == "stepf")
                   or (st == "PRE_START" and self.scope in ORDER_COMMANDS and self.renewed)
                   or (st == "proposal" and (self.scope == "smoke" or self.renewed))
                   or (st == "send" and self.scope in ORDER_COMMANDS and self.send_released and self.renewed))
        if not allowed:
            raise ValueError(f"stage {st} not authorized under {self.scope}")
        if not self._binding_ok():
            raise ValueError("account binding refused")
        self.response = self.adapter.get(deadline)
        return self.response.body

    def _p21_offline(self):           # lifecycle's observation-bound send admission: the D13 composition only
        return (not self.recovery and self.scope in ORDER_COMMANDS and self.send_released and self.renewed
                and is_order_capable(self.broker))

    def renew(self, *a, **k):
        raise GovernanceRefusal(["no implicit renewal: Step F is a separate GET-only release (FD-C-2)"])

    def _fee_evidence_failures(self, fills, coid):
        noted = {r["body"]["fill_id"] for r in self.journal.of_type("OP_FEE_UNVERIFIED")}
        for row in fills:
            if isinstance(row, dict) and row.get("client_order_id") == coid and row.get("id") not in noted:
                noted.add(row.get("id"))
                self.journal.append("OP_FEE_UNVERIFIED", {"symbol": self.instrument, "coid": coid, "fill_id": str(row.get("id")),
                                    "evidence": "paper FILL activity has no fee field; ledger uses gross fill"})
        return []

    def experiment_start(self):
        """First D13 attempt ever (mission-level single-entry scope); closures use their own attempt_seq."""
        marks = [r["seq"] for r in self.journal.records if r["type"] == "P21_PAPER_EXPERIMENT"
                 and r["body"]["scope"] in D13_SCOPES]
        return marks[0] if marks else None

    def _deadline_failures(self, side):
        if self.scope not in ORDER_COMMANDS:
            return []
        if side not in self.deadlines:
            return ["D13 deadlines not set"]
        if self.clock() >= self.deadlines[side]:
            return [f"FD-C-4 {'entry' if side == 'BUY' else 'exit'} deadline passed: no further {side} submission; "
                    "residual is reported for separate founder disposition"]
        return []

    def _unresolved_orders(self):
        R = self.journal.records[self.attempt_seq or 0:]
        closed = {r["body"]["coid"] for r in R if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
        return sorted({r["body"]["coid"] for r in R if r["type"] == "SEND_INTENT"} - closed) + sorted(self.ambiguous)

    def _intent_failures(self, side):    # FD-BEDROCK-2C: no native intent after an undisposed BREACH; one SELL intent per attempt (H5)
        breach = reality.undisposed_breach(self.journal.records)
        sold = {r["body"]["request"]["side"] for r in self.journal.records[self.attempt_seq or 0:] if r["type"] == "SEND_INTENT"} & {"sell"}
        return ["an undisposed BREACH is on record"] * breach + ["one SELL per trip: already used"] * bool(sold and side == "EXIT")

    def _metadata_failures(self):        # runs pre-intent, post-intent and inside the transport send gate
        f = super()._metadata_failures()
        if (self.broker.symbol,self.broker.asset_id) != (self.instrument,self.policy.asset_id):
            f.append("selected instrument changed before send")
        side = (self.send_observation or {}).get("side", "BUY")
        g = self._deadline_failures(side)
        if g and not any(r["type"] == "OP_DEADLINE" and r["body"]["side"] == side
                         for r in self.journal.records[self.attempt_seq or 0:]):
            self.journal.append("OP_DEADLINE", {"side": side, "why": g})
        return f + g

    def _observe(self):                  # BD-002: reads only; a failed or malformed reading is a refusal, never a zero
        t0, unsettled = self.clock(), bool(self._unresolved_orders() or self.ledger.open_reservations() or self.ledger.halted)
        try:
            a, b = ((self.broker.get_account(), self.broker.get_positions(), self.broker.list_open_orders()) for _ in (1, 2))
        except BrokerReadError as e:
            return reality.Refusal((f"broker read failed: {e}",))
        bad = self.identity_failures(b[0])
        if self.policy.asset_id:
            bad += raw_eligibility_failures(a[0]) + raw_eligibility_failures(b[0])
        return reality.Refusal(tuple(bad)) if bad else reality.observe(a, b, unsettled, t0, self.clock(), symbol=self.instrument, asset_id=self.policy.asset_id)

    def resume_authority(self):          # BD-002 restart guard, fail-closed (RT04-X recovery has its own start bounds)
        o, age = None if self.recovery else self._observe(), self.policy.freshness_s * NS
        bad = () if self.recovery else reality.restart_failures(self.journal.records, o, self.clock(), age)
        if self.scope == "dispose":          # MVA-001: history is what the founder disposes of; the account itself must read flat
            bad = reality.unusable(o, self.clock(), age) or (("account is not flat",) if o.btc else ())
        if bad:
            self.journal.append("AUTHORITY_REFUSED", {"failures": list(bad)})
            raise GovernanceRefusal(list(bad))
        super().resume_authority()

    def _broker_state_failures(self):
        """BD-002: the kernel's verdict, both sides journaled every time. A BOUNDED difference is accepted once, by that one record."""
        o, p = self._observe(), reality.alpaca_paper(self.policy)
        try:
            e = reality.from_journal(self.journal.records[self.invocation_start:])
            require((e.usd, e.btc) == (self.ledger.cash, self.ledger.held_btc), "ledger differs from its journal")
        except ValueError as x:
            e, o = None, reality.Refusal((str(x),))
        age = self.policy.freshness_s * NS
        v = reality.reconcile(e, o, p, self.clock(), age)
        stop = min(self.clock() + REREAD_DEADLINE_S * NS, self.deadlines.get("EXIT", 0))
        for n in range(REREADS if self.scope == "trip" else 0):      # MVA-001 D2: reads only; the last timely verdict is recorded
            if not reality.delayed(v, e, o, self.journal.records, p, self.clock(), age) or self.clock() + REREAD_WAIT_S * NS >= stop:
                break
            self.journal.append("REALITY_PENDING", {"reread": n + 1, "observed": {"usd": S(o.usd), "btc": S(o.btc)}})
            self.market.sleep(REREAD_WAIT_S)
            o2 = self._observe() if self.clock() < stop else None
            v2 = reality.reconcile(e, o2, p, self.clock(), age)
            if self.clock() >= stop:             # C1: woke late or read late: the last timely verdict, a BREACH, stands
                break
            o, v = o2, v2
        self.reality = v, e, o, p
        self.journal.append("REALITY_CHECKPOINT", reality.record(v, e, o, p))
        if v.status == "BOUNDED":
            self.ledger.resync(o.usd, o.btc, "observed balances; unattributed difference (BD-002)")
            self.journal.append("OP_FEE_PENDING", {"btc": S(v.btc), "usd": S(v.usd), "basis": "UNATTRIBUTED difference, not a fee (BD-002)"})
            if self._round_open_cash is None and e.sold_gross:         # R20: the round already closed at gross proceeds
                self.realized.append((self.clock(), -v.usd))
                self.journal.append("ROUND_CLOSED", {"t_ns": str(self.clock()), "pnl": S(-v.usd), "residual_btc": S(o.btc)})
        return list(v.reasons)

    def _entry_lock_seq(self):           # MVA-001 D1: one entry per trip; run and start stay locked by any entry ever
        return self.attempt_seq if self.scope == "trip" and self.attempt_seq is not None else 0

    def entry_used(self):
        start = self._entry_lock_seq() or self.experiment_start()
        if start is None:
            return False
        buys = {r["body"]["coid"] for r in self.journal.records[start:]
                if r["type"] == "SEND_INTENT" and r["body"]["request"]["side"] == "buy"}
        return any(r["type"] == "FILL" and r["body"]["coid"] in buys for r in self.journal.records[start:])

    def approve(self, p, typed, approver="founder"):
        """Under a single START the authorization is recorded as machine-issued under that START's release digest;
        no human per-order approval is claimed. The manual path is unchanged."""
        return super().approve(p, typed, self.start_approver if self.start_approver is not None else approver)

    def _proposal(self, side):
        if side == "BUY" and self.max_buy_r is not None:
            p = self._proposal_inner(side)
            if self.entry_headroom is not None:
                p = self._marketable_entry(p)
            if p.R > self.max_buy_r:
                f = [f"reservation {S(p.R)} exceeds the START cap {S(self.max_buy_r)}"]
                self.journal.append("P21_PROPOSAL_REFUSED", {"side": "BUY", "failures": f})
                raise GovernanceRefusal(f)
            return p
        return self._proposal_inner(side)

    def _marketable_entry(self, p):
        """FD-MKT-1: re-derive the BUY from the SAME proposal quote with the fixed release headroom, before the proposal
        is recorded: L = ceil(ask * (1 + h)), q and R by the existing first-contact sizing and reservation rule; R7/R8
        re-checked here and the START cap checked by the caller. q never rises with L (only buy_cost_floor / L moves)."""
        L = ceil_to(p.quote.ask * (1 + self.entry_headroom), self.policy.price_increment)
        q = first_contact_quantity(p.quote, L, self.policy)
        p = dataclasses.replace(p, L=L, q=q, R=reservation_for(q, L, self.policy))
        f = []
        if p.R > min(self.ledger.cash_available, self.policy.max_buy_reservation):
            f.append("proposal reservation exceeds cash or R7")
        if p.q * p.L > self.policy.max_btc_notional:
            f.append("proposal notional exceeds R8")
        if f:
            self.journal.append("P21_PROPOSAL_REFUSED", {"side": "BUY", "failures": f, "proposal": p.body()})
            raise GovernanceRefusal(f)
        return p

    def _rule_failures(self, p, a, quote, now):
        """FD-MKT-1 fail-closed marketability: under the single START, a BUY whose limit is below the fresh send ask is
        refused before SEND_INTENT (nothing reserved or sent; no repricing; no further entry)."""
        f = super()._rule_failures(p, a, quote, now)
        if self.policy.max_order_size and p.q > Fraction(self.policy.max_order_size):
            f.append("quantity exceeds selected asset maximum")
        if p.side == "BUY" and self.entry_headroom is not None and not quote.ask <= p.L:
            f.append(f"FD-MKT-1 BUY limit {S(p.L)} below fresh ask {S(quote.ask)}: nonmarketable, not sent")
        if p.side == "BUY" and self.scope == "trip":                  # MVA-001 D4: R17/R19/R20 from the durable journal at send
            f += readiness_failures(journal_capacity(self.journal.records), self.policy, {}, now)
        return f + self._intent_failures(p.side)

    def _proposal_inner(self, side):
        if side == "BUY" and self.entry_used():
            self.journal.append("P21_PROPOSAL_REFUSED", {"side": "BUY", "failures": ["single round trip"]})
            raise GovernanceRefusal(["single round trip: an entry already filled; no subsequent entry or top-up"])
        f = self._deadline_failures(side) + self._intent_failures(side)
        if self._unresolved_orders():     # FD-C-4: prior orders must be terminally resolved first (no blind resubmission)
            f.append("a prior order is not terminally resolved")
        if side == "EXIT":                # size a risk-reducing exit only on venue-reconciled sellable inventory
            f += [] if f else self._broker_state_failures()
        if f:
            self.journal.append("P21_PROPOSAL_REFUSED", {"side": side, "failures": f})
            raise GovernanceRefusal(f)
        p = super()._proposal(side)
        if side == "EXIT" and not self.recovery:          # BD-002: sized only from the reconciled observation
            x = reality.exit_plan(*self.reality[:3], p.quote.bid, 0, self.reality[3])
            if x != reality.ExitPlan(p.q, p.L):
                raise GovernanceRefusal(list(getattr(x, "reasons", ["EXIT differs from the reconciled plan"])))
        return p

    def mark(self, scope, release, release_sha256, extra=None):
        if self.policy.asset_id:
            extra = dict(extra or {}, symbol=self.instrument, asset_id=self.policy.asset_id)
        self.journal.append("P21_PAPER_EXPERIMENT", dict({"scope": scope, "experiment_id": release["experiment_id"],
                            "release_sha256": release_sha256, "candidate_commit": release["candidate_commit"],
                            "policy_digest": self.policy.digest(), "expires_utc": release["expires_utc"],
                            "d11r_report_sha256": release["d11r_report_sha256"]},
                                                         **(extra or {})))
        self.attempt_seq = self.journal.records[-1]["seq"]

    def accept_renewal(self, folder, release, candidate, now_ns):
        """D13 admission: a verified Step F renewal of this experiment, linked to THIS journal and its private
        provenance, not followed by any other attempt or trading record (one renewal, one attempt), fresh under the
        15 s evidence limit, and matching the live ledger. A fresh PRE_START feasibility follows (execute)."""
        doc = verify_renewal(folder, provenance=self.provenance_dir, journal=self.journal.records,
                             expected=expected_context(candidate, self.policy.digest(), release),
                             max_age_ns=HANDOFF_S * NS, now_ns=now_ns)
        require(doc["policy"]["digest"] == release["policy_digest"], "renewal policy differs from the release")
        later = [r["type"] for r in self.journal.records[doc["journal"]["head_seq"] + 1:]
                 if r["type"] in AFTER_RENEWAL_FORBIDDEN]
        require(not later, "renewal already used or superseded (one renewal per attempt): " + ",".join(sorted(set(later))))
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
    if (scope in ORDER_COMMANDS) != is_order_capable(broker):
        raise GovernanceRefusal(["only D13 may hold an order-capable broker; smoke and Step F are GET-only"])
    if (broker.symbol, broker.asset_id) != (policy.symbol,policy.asset_id) or getattr(market,"symbol",pair.BTC) != policy.symbol:
        raise GovernanceRefusal(["broker, market and policy disagree"])
    adapter = PaperSealedAdapter(credential_headers, getter, symbol=policy.symbol)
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
    """From the actual captured Step F records of THIS attempt only (no fabricated rows)."""
    J, start = engine.journal.records, engine.attempt_seq
    feas = [r for r in J[start:] if r["type"] == "P21_FEASIBILITY" and r["body"]["stage"] == "STEP_F"][-1]
    obs = engine.observations[feas["body"]["observation_digest"]]
    meta = next(r for r in J[start:] if r["type"] == "P21_METADATA"
                and r["body"]["observation_digest"] == obs["observation_digest"])
    rec = [r for r in J[start:] if r["type"] == "RECONCILE"][-1]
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
           "journal": {"stepf_marker_seq": start, "metadata_seq": meta["seq"], "feasibility_seq": feas["seq"],
                       "reconcile_seq": rec["seq"], "head_seq": J[-1]["seq"], "head_hash": J[-1]["hash"]},
           "feasibility": {"q": b["q"], "L": b["L"], "R": b["R"], "account_cash": b["account_cash"],
                           "account_equity": b["account_equity"], "result": "PASS"}}
    data = jcs_bytes(doc) + b"\n"
    folder = _write(Path(out), {RENEWAL_FILE: data, pair.asset_file(pol.symbol): raw})
    verify_renewal(folder, provenance=engine.provenance_dir, journal=J,
                   expected=expected_context(candidate, pol.digest(), release))
    return folder / RENEWAL_FILE


RAW_TEXT = {"status": "ACTIVE", "crypto_status": "ACTIVE", "currency": "USD"}
RAW_FALSE = ("trading_blocked", "account_blocked", "shorting_enabled")
PROJECTED = dict(RAW_TEXT, multiplier="1", trading_blocked="False", account_blocked="False", shorting_enabled="False")


def raw_eligibility_failures(acct):
    """OFC-179: the adopted raw-account predicates (preflight.validate_account and the run_check multiplier/shorting
    check) on the fresh broker response itself, without coercion: exact text for status, crypto_status and currency
    (USD); JSON false by identity for the three flags; multiplier the text "1" or the integer 1 (bool excluded).
    Missing or malformed values fail."""
    if not isinstance(acct, dict):
        return ["account body not an object"]
    f = [k for k, want in RAW_TEXT.items() if type(acct.get(k)) is not str or acct.get(k) != want]
    f += [k for k in RAW_FALSE if acct.get(k) is not False]
    m = acct.get("multiplier")
    if not (m == "1" and type(m) is str or type(m) is int and m == 1):
        f.append("multiplier")
    return sorted(f)


def projected_eligibility_failures(proj):
    """Renewal reader: validates only the canonical projected strings written after the raw check passed. It makes
    no claim about raw JSON types (a projection cannot carry them)."""
    if not isinstance(proj, dict):
        return ["projection not an object"]
    return sorted(k for k, want in PROJECTED.items() if proj.get(k) != want)


def expected_context(candidate, policy_digest, release):
    """FD-C-5: the context a consumer pins independently (exact commit AND tree, policy, basis, experiment)."""
    return {"commit": candidate["commit"], "tree": candidate["tree"], "policy_digest": policy_digest,
            "d11r_report_sha256": release["d11r_report_sha256"], "experiment_id": release["experiment_id"],
            "stage": "STEP_F", "side": "BUY"}


def _renewal_journal_failures(doc, J):
    """Every referenced record must exist in the local journal, in order, with the exported values."""
    j, ob = doc["journal"], doc["observation"]
    try:
        mk, md, fs, rc, hd = (J[int(j[k])] for k in ("stepf_marker_seq", "metadata_seq", "feasibility_seq",
                                                     "reconcile_seq", "head_seq"))
    except (IndexError, KeyError, TypeError, ValueError):
        return ["renewal references records absent from the local journal"]
    f = []
    if not (mk["seq"] < md["seq"] < fs["seq"] < rc["seq"] <= hd["seq"]) or hd["hash"] != j["head_hash"]:
        f.append("renewal journal order or head differs")
    if doc["policy"]["fields"].get("asset_id") and any(
            mk["body"].get(k) != doc["policy"]["fields"][k] for k in pair.KEYS):
        f.append("renewal instrument differs from marker")
    if not (mk["type"] == "P21_PAPER_EXPERIMENT" and mk["body"]["scope"] == "STEP_F_RENEWAL_GET_ONLY"
            and mk["body"]["experiment_id"] == doc["release"]["experiment_id"]
            and mk["body"]["release_sha256"] == doc["release"]["sha256"]
            and mk["body"]["candidate_commit"] == doc["candidate"]["commit"]
            and mk["body"].get("candidate_tree") == doc["candidate"]["tree"]
            and mk["body"]["policy_digest"] == doc["policy"]["digest"]
            and mk["body"].get("d11r_report_sha256") == doc["d11r_report_sha256"]):
        f.append("renewal Step F marker differs")
    if not (md["type"] == "P21_METADATA" and md["body"]["observation_digest"] == ob["observation_digest"]
            and md["body"]["raw_sha256"] == ob["raw_sha256"] and md["body"]["stage"] == "STEP_F"
            and (md["body"]["start_utc_ns"], md["body"]["received_utc_ns"]) == (ob["start_utc_ns"], ob["received_utc_ns"])
            and md["body"]["observation"]["f3_operational"]["public"] == ob["s11_public"]):
        f.append("renewal observation differs from the journal")
    fb, fz = fs["body"], doc["feasibility"]
    if not (fs["type"] == "P21_FEASIBILITY" and fb["symbol"] == doc["policy"]["fields"]["symbol"] and fb["stage"] == "STEP_F"
            and fb["observation_digest"] == ob["observation_digest"]
            and (fb["q"], fb["L"], fb["R"], fb["account_cash"], fb["account_equity"]) ==
            (fz["q"], fz["L"], fz["R"], fz["account_cash"], fz["account_equity"])
            and (fb["quote"], fb["bar_t_ns"], fb["created_ns"]) == (doc["quote"], doc["bar_t_ns"], doc["created_ns"])):
        f.append("renewal feasibility differs from the journal")
    if not (rc["type"] == "RECONCILE" and rc["body"]["ok"] == "yes"
            and Fraction(rc["body"]["ledger"]["held_btc"]) == 0):
        f.append("renewal reconciliation differs from the journal")
    return f


def verify_renewal(folder, *, provenance=None, journal=None, expected=None, max_age_ns=None, now_ns=None):
    """Independent recomputation: policy (freeze), sizing (propose_entry), freshness, risk gates, S11 linkage;
    with `journal` and `provenance` (required by D13), linkage to the actual local records."""
    folder = Path(folder)
    data, _ = _read(folder, RENEWAL_FILE)
    doc = json.loads(data, object_pairs_hook=_unique)
    require(doc.get("kind") == RENEWAL_KIND and doc.get("source") == PV.SOURCE, "not an operational renewal")
    acct, ob, fz, ex = doc["account"], doc["observation"], doc["feasibility"], doc["exposure"]
    require(set(acct) == {"cash", "equity", *ACCOUNT_PUBLIC}, "account projection is not the public-safe set")
    require(not projected_eligibility_failures(acct), "account projection not eligible")
    symbol, asset_id = pair.pair(doc["policy"]["fields"]["symbol"], doc["policy"]["fields"].get("asset_id",""))
    raw, _ = _read(folder, pair.asset_file(symbol))
    pol = freeze(acct["cash"], acct["equity"], raw, symbol=symbol, asset_id=asset_id)
    require(pol.digest() == doc["policy"]["digest"] and pol.fields() == doc["policy"]["fields"],
            "policy does not reproduce from the captured account and asset")
    require(hashlib.sha256(raw).hexdigest() == ob["raw_sha256"] == ob["s11_public"]["raw_sha256"], "raw asset unlinked")
    require(normalize_asset(raw, pol) == ob["fields"] == ob["s11_public"]["fields"], "asset fields unlinked")
    q = doc["quote"]
    quote = Quote(Fraction(q["bid"]), Fraction(q["ask"]), int(q["t_ns"]), pol.symbol)
    created = int(doc["created_ns"])
    require(0 < quote.bid < quote.ask and 0 <= created - quote.t_ns <= pol.freshness_s * NS, "quote invalid or stale")
    require(0 <= created - int(ob["received_utc_ns"]) <= pol.metadata_age_s * NS, "metadata stale at feasibility")
    p = propose_entry("OPERATIONAL_TEST", quote, int(doc["bar_t_ns"]), created, Fraction(acct["cash"]), pol)
    require((S(p.q), S(p.L), S(p.R)) == (fz["q"], fz["L"], fz["R"]), "sizing does not reproduce")
    require(p.R <= min(Fraction(acct["cash"]), pol.max_buy_reservation) and p.q * p.L <= pol.max_btc_notional
            and Fraction(acct["equity"]) >= pol.equity_buy_gate and fz["result"] == "PASS", "risk gate failure")
    require(ex == {"held_btc": "0", "position_state": "FLAT", "open_orders": "0", "reconcile_ok": "yes"}
            and doc["binding"] == {"verified": "yes"}, "not flat, reconciled and bound at Step F")
    if expected is not None:
        got = {"commit": doc["candidate"]["commit"], "tree": doc["candidate"]["tree"],
               "policy_digest": doc["policy"]["digest"], "d11r_report_sha256": doc["d11r_report_sha256"],
               "experiment_id": doc["release"]["experiment_id"], "stage": doc["stage"], "side": doc["side"]}
        require(got == expected, "renewal candidate, policy, D11R basis or experiment differs: "
                + ",".join(sorted(k for k in got if got[k] != expected.get(k))))
    if journal is not None:
        f = _renewal_journal_failures(doc, journal)
        require(not f, "; ".join(f))
    if provenance is not None:
        path = Path(provenance) / (ob["s11_public"]["provenance_sha256"] + ".json")
        require(path.is_file(), "private provenance record missing")
        record = json.loads(path.read_bytes())
        PV.verify_pair(ob["s11_public"], record, raw, normalize=lambda b: normalize_asset(b,pol), symbol=pol.symbol,
                       journal_seq=ob["s11_public"]["journal_seq"],
                       expect={"stage": "STEP_F", "side": "BUY", "policy_digest": pol.digest(), "proposal_id": ""})
    if max_age_ns is not None:
        oldest = min(int(ob["received_utc_ns"]), quote.t_ns)
        require(0 <= now_ns - oldest <= max_age_ns, "Step F renewal is stale")
    return doc


# ---------------------------------------------------------------- FD-C-3 operational closure export / reader
FEE_EVIDENCE_KEYS = {"fill_id", "asset", "amount", "source", "activity_sha256", "mapping"}


def _chain_ok(records, prev):
    for r in records:
        if r["prev"] != prev or r["hash"] != sha256_hex(jcs_bytes({k: r[k] for k in ("seq", "prev", "type", "body")})):
            return False
        prev = r["hash"]
    return True


def _fee_evidenced(R, fills, sides, pend):
    """FD-C-6: positive evidence per fill (amount, denomination, authenticated source, attributable mapping) whose
    totals equal the pending shortfalls exactly. Membership of a fill id alone is never sufficient. No writer for
    OP_FEE_EVIDENCE exists in this candidate (a future, separately released CFEE read)."""
    ev = {}
    for r in R:
        if r["type"] == "OP_FEE_EVIDENCE":
            b = r["body"]
            if set(b) != FEE_EVIDENCE_KEYS or b["source"] != "ALPACA_CFEE_GET" or b["mapping"] != "VENUE_LINKED" \
                    or not HEX64.fullmatch(str(b["activity_sha256"])) or b["fill_id"] in ev:
                return False
            ev[b["fill_id"]] = b
    total = {"btc": Fraction(0), "usd": Fraction(0)}
    for f in fills:
        b = ev.get(f["fill_id"])
        base = next((r["body"]["request"]["symbol"].split("/")[0] for r in R
                    if r["type"]=="SEND_INTENT" and r["body"]["coid"]==f["coid"]), None)
        if not base:
            return False
        want = base if sides[f["coid"]] == "buy" else "USD"
        if b is None or b["asset"] != want:
            return False
        try:
            amount = Fraction(str(b["amount"]))
        except (ValueError, ZeroDivisionError):
            return False
        if amount < 0:
            return False
        total["usd" if want == "USD" else "btc"] += amount
    return bool(fills) and total == pend


def derive_closure(R):
    """Outcome from one completed attempt's records (anchor .. P21_ATTEMPT_END). Conservative: an unattributed
    shortfall means the true holding is not established, so it is never classified flat."""
    intents = {r["body"]["coid"]: r["body"] for r in R if r["type"] == "SEND_INTENT"}
    sides = {c: b["request"]["side"] for c, b in intents.items()}
    terminal = {r["body"]["coid"] for r in R if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED")}
    fills = [r["body"] for r in R if r["type"] == "FILL" and r["body"]["coid"] in intents]
    pend = {k: sum((Fraction(r["body"][k]) for r in R if r["type"] == "OP_FEE_PENDING"), Fraction(0))
            for k in ("btc", "usd")}
    net = {"buy": Fraction(0), "sell": Fraction(0)}
    for f in fills:
        net[sides[f["coid"]]] += Fraction(f["qty"])
    venue_net = net["buy"] - net["sell"] - pend["btc"]
    unresolved = sorted(set(intents) - terminal) + [r["type"] for r in R if r["type"] in
                                                    ("LEDGER_HALT", "FILLS_INVALID", "FILLS_UNVERIFIED")]
    recs = [r for r in R if r["type"] == "RECONCILE"]
    last_change = max([r["seq"] for r in R if r["type"] in ("FILL", "OP_FEE_PENDING")], default=-1)
    reconciled = bool(recs) and recs[-1]["seq"] > last_change and recs[-1]["body"]["ok"] == "yes" \
        and Fraction(recs[-1]["body"]["ledger"]["held_btc"]) == venue_net
    residual = [r["body"] for r in R if r["type"] == "P21_RESIDUAL"]
    if net["buy"] == 0 and not unresolved:
        cls = "NO_ENTRY"
    elif unresolved or not reconciled or not residual:
        cls = "UNRESOLVED"
    elif venue_net == 0 and residual[-1]["state"] == "EXACT_ZERO":
        cls = "ROUND_TRIP_COMPLETED_FLAT" if pend["btc"] == 0 else "EXITED_PENDING_ATTRIBUTION"
    else:
        cls = "RESIDUAL"
    evidenced = _fee_evidenced(R, fills, sides, pend)
    reasons = ([] if cls in ("ROUND_TRIP_COMPLETED_FLAT", "NO_ENTRY") else [f"classification {cls}"]) + \
        ([] if not fills or evidenced else ["positive attributable venue fee evidence missing"])
    return {"classification": cls, "venue_reported_net_btc": S(venue_net), "bought_btc": S(net["buy"]),
            "sold_btc": S(net["sell"]), "unattributed_shortfall": {k: S(v) for k, v in pend.items()},
            "recorded_discrepancy_bound_btc": {"value": S(pend["btc"]),
                                               "scope": "CONDITIONAL_ON_RECORDED_DISCREPANCY_ONLY: not a guarantee "
                                                        "against stale, hidden or later-posted holdings"},
            "unresolved": unresolved, "reconciled_after_last_change": "yes" if reconciled else "no",
            "residual_state": residual[-1]["state"] if residual else "UNAVAILABLE",
            "certified": "yes" if not reasons else "no", "certification_blockers": reasons}


def project_attempt(R):
    """Field-level allowlisted public projection (raw record bodies stay in the private local journal)."""
    auths = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "AUTHORIZATION"}
    props = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "PROPOSAL"}
    orders = []
    for r in R:
        if r["type"] != "SEND_INTENT":
            continue
        b, c = r["body"], r["body"]["coid"]
        req = b["request"]
        term = next((t for t in R if t["type"] in ("TERMINAL", "NOT_SENT", "REJECTED") and t["body"]["coid"] == c), None)
        a, pr = auths.get(b["proposal_id"], {}), props.get(b["proposal_id"], {})
        orders.append({
            "coid": c, "proposal_id": b["proposal_id"], "intent_seq": r["seq"], "request_sha256": b["request_sha256"],
            "request": {k: str(req[k]) for k in ("symbol", "side", "type", "time_in_force", "qty", "limit_price")},
            "t_intent_ns": str(b["t_intent_ns"]),
            "approved": {k: str(a.get(k, "UNAVAILABLE")) for k in ("auth_id", "approved_ns", "deadline_ns")},
            "proposal": {"q": str(pr.get("q")), "L": str(pr.get("L")), "R": str(pr.get("R")),
                         "created_ns": str(pr.get("created_ns")),
                         "quote": {k: str((pr.get("quote") or {}).get(k)) for k in ("bid", "ask", "t_ns")}},
            "terminal": ({"type": term["type"], "seq": term["seq"],
                          **({k: str(term["body"][k]) for k in ("status", "outcome", "filled_qty")}
                             if term["type"] == "TERMINAL" else {})} if term else "UNRESOLVED"),
            "fills": [{"fill_id": str(f["body"]["fill_id"]), "qty": str(f["body"]["qty"]),
                       "price": str(f["body"]["price"]), "seq": f["seq"]}
                      for f in R if f["type"] == "FILL" and f["body"]["coid"] == c]})
    events = [{"seq": r["seq"], "type": r["type"]} for r in R if r["type"] in EVENT_TYPES]
    return orders, events


def _attempt_range(journal, anchor_seq):
    """The completed attempt, determined independently from the local journal: its marker through its own
    P21_ATTEMPT_END, with no other attempt marker inside."""
    require(_chain_ok(journal, journal[0]["prev"]) if journal else False, "local journal chain broken or empty")
    require(0 <= anchor_seq < len(journal) and journal[anchor_seq]["type"] == "P21_PAPER_EXPERIMENT"
            and journal[anchor_seq]["body"]["scope"] in D13_SCOPES, "anchor is not a D13 attempt marker")
    ends = [r["seq"] for r in journal if r["type"] == "P21_ATTEMPT_END" and r["body"]["attempt_seq"] == anchor_seq]
    require(len(ends) == 1, "attempt has no genuine terminal anchor (P21_ATTEMPT_END) or more than one")
    R = journal[anchor_seq:ends[0] + 1]
    require(not [r for r in R[1:] if r["type"] == "P21_PAPER_EXPERIMENT"], "attempt range mixes attempts")
    return R


def export_closure(engine, release, release_sha256, candidate, out, latency=False):
    """Exports only the allowlisted projection and anchor references; the journal stays local and private."""
    J = engine.journal.records
    R = _attempt_range(J, engine.attempt_seq)
    orders, events = project_attempt(R)
    doc = {"kind": CLOSURE_KIND, "source": PV.SOURCE, "candidate": candidate,
           "policy_digest": engine.policy.digest(), "d11r_report_sha256": release["d11r_report_sha256"],
           "renewal_sha256": R[0]["body"].get("renewal_sha256"),
           "release": {"sha256": release_sha256, "experiment_id": release["experiment_id"]},
           "journal": {"anchor_seq": R[0]["seq"], "anchor_hash": R[0]["hash"],
                       "end_seq": R[-1]["seq"], "end_hash": R[-1]["hash"]},
           "orders": orders, "events": events, "outcome": derive_closure(R)}
    files = {CLOSURE_FILE: jcs_bytes(doc) + b"\n"}
    if latency:
        files[LATENCY_FILE] = jcs_bytes(derive_latency(R)) + b"\n"
    folder = _write(Path(out), files)
    verify_closure(folder, journal=J, expected=dict(candidate, experiment_id=release["experiment_id"]))
    if latency:
        verify_latency(folder, journal=J)
    return folder / CLOSURE_FILE


def _ms(a, b):
    return S(Fraction(int(b) - int(a), 10**6)) if a is not None and b is not None else None


def derive_latency(R):
    """OFC-199 instrumentation from the attempt's own records (no new clock reads). Host clock: proposal creation,
    authorization, intent and the transport send boundary (METADATA_TRANSPORT_GATE gate_utc_ns, taken after connect
    and before any request byte). Venue clock: the quote timestamp, so quote-relative intervals are CROSS-CLOCK.
    The proposal-to-authorization interval is human latency on the manual path and machine latency under START."""
    start = next((r["body"] for r in R if r["type"] == "P21_START_AUTHORITY"), None)
    props = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "PROPOSAL"}
    auths = {r["body"]["proposal_id"]: r["body"] for r in R if r["type"] == "AUTHORIZATION"}
    gates = {r["body"]["coid"]: r["body"] for r in R if r["type"] == "METADATA_TRANSPORT_GATE"}
    rows = []
    for r in R:
        if r["type"] != "SEND_INTENT":
            continue
        b = r["body"]
        p, a, g = props.get(b["proposal_id"], {}), auths.get(b["proposal_id"], {}), gates.get(b["coid"], {})
        q, c, ap, it, gt = ((p.get("quote") or {}).get("t_ns"), p.get("created_ns"), a.get("approved_ns"),
                            b.get("t_intent_ns"), g.get("gate_utc_ns"))
        rows.append({"coid": b["coid"], "side": b["request"]["side"],
                     "authorization_kind": "SINGLE_START_MACHINE" if str(a.get("approver", "")).startswith("SINGLE_START:")
                     else "HUMAN_TYPED",
                     "quote_to_proposal_ms_crossclock": _ms(q, c), "proposal_to_authorization_ms": _ms(c, ap),
                     "authorization_to_intent_ms": _ms(ap, it), "intent_to_send_boundary_ms": _ms(it, gt),
                     "quote_to_send_boundary_ms_crossclock": _ms(q, gt),
                     "start_to_send_boundary_ms": _ms(start["start_utc_ns"], gt) if start else None})
    return {"kind": LATENCY_KIND, "clock_basis": {"host": "engine clock (UTC ns) for creation, authorization, intent, "
            "send boundary", "venue": "quote t_ns; *_crossclock intervals mix venue and host clocks"},
            "start": {"release_sha256": start["release_sha256"]} if start else None, "orders": rows}


def verify_latency(folder, *, journal):
    folder = Path(folder)
    data, _ = _read(folder, LATENCY_FILE)
    doc = json.loads(data, object_pairs_hook=_unique)
    c = json.loads(_read(folder, CLOSURE_FILE)[0])
    R = _attempt_range(journal, c["journal"]["anchor_seq"])
    require(doc == derive_latency(R), "latency does not re-derive from the attempt records")
    return doc


def session_transitions(journal):
    return [r for r in journal if r["type"] == "SESSION_OPEN" and r["body"].get("transition")]


def journal_capacity(records):
    """FD-SESSION-2: the entry-capacity state exactly as lifecycle.Engine._restore derives it, from records alone:
    BUY SEND_INTENTs count unless closed NOT_SENT (canceled ZERO IOCs count), the session count runs after the latest
    SESSION_OPEN (by position), the session end is the latest SESSION_OPEN's, realized P&L is ROUND_CLOSED."""
    not_sent = {r["body"]["coid"] for r in records if r["type"] == "NOT_SENT"}
    mark = max([i for i, r in enumerate(records) if r["type"] == "SESSION_OPEN"], default=-1)
    st = {"entries": [], "session_entries": 0, "realized": [], "session_end_ns": None,
          "transitions": [r["seq"] for r in session_transitions(records)]}
    for i, r in enumerate(records):
        t, b = r["type"], r["body"]
        if t == "SEND_INTENT" and b["request"]["side"] == "buy" and b["coid"] not in not_sent:
            st["entries"].append(int(b["t_intent_ns"]))
            st["session_entries"] += i > mark
        elif t == "ROUND_CLOSED":
            st["realized"].append((int(b["t_ns"]), Fraction(b["pnl"])))
        elif t == "SESSION_OPEN":
            st["session_end_ns"] = int(b["end_ns"]) if b.get("end_ns") else None
    return st


def readiness_failures(st, pol, rec, now):
    """Prospective entry capacity for the ONE entry a START may make, with the rules enforced at send: R19 session
    (after the FD-SESSION-1 transition, if released) and rolling 24 h caps, R20 daily loss stop, R17 cutoff against
    the session end the entry would run under, one-use transition. Pure; changes nothing."""
    f = []
    if rec.get("session_transition") in SESSIONS.values():
        end = _utc_ns(rec["session_end_utc"])
        if end != _utc_ns(rec["entry_deadline_utc"]) + pol.entry_cutoff_s * NS:
            f.append("FD-SESSION-1 session end is not entry deadline + the adopted R17 cutoff")
        if st["transitions"] and rec["session_transition"] == SESSION_TRANSITION:
            f.append("FD-SESSION-1 transition already used (one-use)")
        if rec["session_transition"] == TRIP_SESSION and now < (st["session_end_ns"] or 0):
            f.append("the previous session has not ended: its R17 cutoff and R19 count still apply")
        session_after = 0
    else:
        end, session_after = st["session_end_ns"], st["session_entries"]
    if session_after + 1 > pol.max_entries_per_session:
        f.append(f"prospective session entry capacity exhausted (R19 {session_after}/{pol.max_entries_per_session})")
    day = len([t for t in st["entries"] if t > now - DAY_NS])
    if day + 1 > pol.max_entries_per_day:
        f.append(f"prospective daily entry capacity exhausted (R19 {day}/{pol.max_entries_per_day} in 24 h)")
    if sum((x for t, x in st["realized"] if t > now - DAY_NS), Fraction(0)) <= -pol.daily_loss_stop:
        f.append("daily loss stop (R20)")
    if end is not None and now >= end - pol.entry_cutoff_s * NS:
        f.append("entry cutoff before session end (R17)")
    return f


def start_readiness_failures(eng, rec, now):
    """Runtime revalidation (under the authority and state locks, after resume): the same readiness on the engine's
    own restored state, BEFORE the session transition and the START marker / authority."""
    st = {"entries": eng.entries, "session_entries": eng.session_entries, "realized": eng.realized,
          "session_end_ns": eng.session_end_ns, "transitions": [r["seq"] for r in session_transitions(eng.journal.records)]}
    return readiness_failures(st, eng.policy, rec, now)


def preconsumption_readiness(home, journal_dir, rec, sha, policy, predecessor, renewal, now):
    """FD-SESSION-2 (C1): journal-only, credential-free, broker-free readiness BEFORE consume_release. Reads only;
    creates and writes nothing (no state folder, lock, registry or journal write). Fails closed on registry or root
    identity, held locks, missing receipts, journal integrity, predecessor continuity and entry capacity. The account
    commitment itself needs the live account and stays with the runtime binding (after consumption)."""
    try:
        reg = BD.load_registry(home)
    except BD.BindingRefused as e:
        return list(e.failures)
    paper, f = reg.get("paper"), []
    if not paper or BD._norm(str(paper.get("root", ""))) != BD._norm(journal_dir):
        f.append("--journal-dir is not the registered paper state root")
    if any(BD._norm(r) == BD._norm(journal_dir) for r in reg["retired_roots"]):
        f.append("--journal-dir is a retired state root")
    if os.path.exists(BD._paths(home)["lock"]):
        f.append("execution authority is held (authority.lock)")
    d = os.path.join(os.path.realpath(journal_dir), "sl_pt_001i_state_paper")
    jp = os.path.join(d, "journal.jsonl")
    if os.path.exists(os.path.join(d, "state.lock")):
        f.append("the account journal is held by another invocation (state.lock)")
    for label, path in (("D11R report", None), ("renewal", Path(renewal) / RENEWAL_FILE if renewal else None)):
        if path is not None and (not path.is_file() or BD.file_sha256(str(path)) not in reg["d11_receipts"]):
            f.append(f"{label} has no registered binding receipt")
        elif path is not None:                                 # OFC-242: the receipt VALUE must be the registered
            rc, pc = reg["d11_receipts"][BD.file_sha256(str(path))], (paper or {}).get("commitment")   # paper commitment
            if not (isinstance(rc, str) and isinstance(pc, str) and rc != "" and hmac.compare_digest(rc, pc)):
                f.append(f"{label} binding receipt does not equal the registered paper commitment")
    if not os.path.isfile(jp):
        return f + ["registered paper journal not found"]
    try:
        records = Journal(jp).records                          # loads and verifies the hash chain; read-only
    except (JournalError, OSError, ValueError, KeyError, TypeError) as e:
        return f + [f"journal integrity: {e}"]
    try:
        check_predecessor(records, predecessor, rec, sha)
    except (ValueError, OSError, KeyError, TypeError) as e:
        f.append(f"predecessor continuity: {e}")
    try:
        f += readiness_failures(journal_capacity(records), policy, rec, now)
    except (KeyError, ValueError, TypeError) as e:
        f.append(f"journal capacity unreadable: {e}")
    return f


def open_research_session(eng, rec, sha):
    """FD-SESSION-1: the single governed session transition, journaled once, bound to this release, experiment and
    predecessor; the engine's session count restarts at 0 under a bounded end (R17 unchanged)."""
    if rec.get("session_transition") not in SESSIONS.values():
        return
    end = _utc_ns(rec["session_end_utc"])
    eng.journal.append("SESSION_OPEN", {"end_ns": str(end), "transition": rec["session_transition"], "release_sha256": sha,
                                        "experiment_id": rec["experiment_id"],
                                        "predecessor_closure_sha256": rec["predecessor_closure_sha256"]})
    eng.session_entries, eng.session_end_ns = 0, end


def verify_predecessor(journal, folder, expected_sha256, release_sha256, experiment_id):
    """FD-AUTH-1 continuity: the predecessor is THE authorized attempt (OFC-237: the exact RT03 single-START closure,
    release and scope), the latest D13 attempt in THIS journal; its exported closure is the named file and re-verifies
    against the local journal; its outcome is NO_ENTRY with nothing bought, sold or unresolved; no trading record
    follows its terminal anchor. No chaining: the journal holds exactly the authorized prior START attempts (RT02,
    RT03) and the last is the predecessor, so no other START (RT04 included) can ever be a predecessor; the successor
    experiment id is new. Prior history is read, never changed."""
    folder = Path(folder)
    data, _ = _read(folder, CLOSURE_FILE)
    digest = hashlib.sha256(data).hexdigest()
    require(digest == expected_sha256, "predecessor closure is not the named file")
    require(digest == AUTHORIZED_PREDECESSOR_CLOSURE, "predecessor is not the authorized RT03 closure")
    doc = verify_closure(folder, journal=journal)
    anchor = journal[doc["journal"]["anchor_seq"]]["body"]
    require(anchor.get("scope") == AUTHORIZED_PREDECESSOR_SCOPE and doc["release"]["sha256"] == AUTHORIZED_PREDECESSOR_RELEASE,
            "predecessor is not the authorized predecessor attempt")
    starts = [r["seq"] for r in journal if r["type"] == "P21_PAPER_EXPERIMENT"
              and r["body"].get("scope") == "D13S_SINGLE_START_ROUND_TRIP"]
    require(len(starts) == AUTHORIZED_PRIOR_STARTS and (not starts or starts[-1] == doc["journal"]["anchor_seq"]),
            "a single-START experiment already exists beyond the predecessor: no chaining of START experiments")
    used = {r["body"].get("experiment_id") for r in journal if r["type"] == "P21_PAPER_EXPERIMENT"
            and r["body"].get("scope") in D13_SCOPES}
    require(experiment_id not in used and experiment_id != doc["release"]["experiment_id"],
            "successor experiment id must differ from every prior D13 experiment (incl. the predecessor)")
    marks = [r["seq"] for r in journal if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") in D13_SCOPES]
    require(marks and marks[-1] == doc["journal"]["anchor_seq"], "predecessor is not the latest D13 attempt")
    require(doc["release"]["sha256"] != release_sha256, "predecessor used this release")
    o = doc["outcome"]
    require(o["classification"] == "NO_ENTRY" and Fraction(o["bought_btc"]) == 0 and Fraction(o["sold_btc"]) == 0
            and not o["unresolved"], "predecessor is not a verified NO_ENTRY")
    later = {r["type"] for r in journal[doc["journal"]["end_seq"] + 1:]} & {"SEND_INTENT", "ORDER_ACK", "FILL",
                                                                             "TERMINAL", "AMBIGUOUS", "LEDGER_HALT"}
    require(not later, "trading records follow the predecessor attempt")
    return doc


def latest_attempt(journal, folder, expected_sha256):
    """MVA-001: the named closure file, re-verified against THIS journal as its latest attempt. Returns (end seq, class, unresolved)."""
    from . import rt04x as X
    folder, marks = Path(folder), [r["seq"] for r in journal if r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") in D13_SCOPES]
    linked = (folder / X.FILE).is_file()                             # RT04 only: its attempt plus RT04-X's exit
    require(hashlib.sha256(_read(folder, X.FILE if linked else CLOSURE_FILE)[0]).hexdigest() == expected_sha256,
            "predecessor closure is not the named file")
    doc = X.verify_linked(folder, journal=journal) if linked else verify_closure(folder, journal=journal)
    end = doc["rt04x"]["end_seq"] if linked else doc["journal"]["end_seq"]
    require(linked or marks[-1] == doc["journal"]["anchor_seq"], "predecessor is not the latest D13 attempt")
    require(not any(r["type"] in reality.TRADED for r in journal[end + 1:]), "trading records follow the predecessor attempt")
    return end, doc["outcome"]["classification"], doc["outcome"]["unresolved"]


def check_predecessor(journal, folder, rec, sha):
    """MVA-001 D1/D3: a trip follows the latest attempt, proven closed or disposed of by the founder; its identity is new."""
    if rec["gate"] != GATES["trip"][0]:
        return verify_predecessor(journal, folder, rec["predecessor_closure_sha256"], sha, rec["experiment_id"])
    end, cls, unresolved = latest_attempt(journal, folder, rec["predecessor_closure_sha256"])
    disposed = any(r["type"] == "TRIP_DISPOSITION" and r["body"]["predecessor_closure_sha256"] == rec["predecessor_closure_sha256"]
                   for r in journal[end + 1:])
    require(not unresolved and (cls in CLOSED or disposed), f"predecessor is {cls}, neither proven closed nor disposed of")
    require(not any(r["type"] == "P21_PAPER_EXPERIMENT" and r["body"].get("scope") in D13_SCOPES
                    and r["body"].get("experiment_id") == rec["experiment_id"] for r in journal), "experiment id was already used")
    require(not any(r["body"].get("release_sha256") == sha for r in journal), "release was already used")


def accounted_cash(records):
    """MVA-001-C2: the cash R20 already accounts for: the latest round's opening cash plus every result booked since, or a completed
    disposition's cash; before any BUY, the FIRST passed reconciliation. A failed or later reading never moves it."""
    cash, not_sent = None, {r["body"]["coid"] for r in records if r["type"] == "NOT_SENT"}
    for r in records:
        t, b = r["type"], r["body"]
        if t == "SEND_INTENT" and b["request"]["side"] == "buy" and b["coid"] not in not_sent:
            cash = Fraction(b["round_open_cash"])
        elif t == "TRIP_DISPOSITION":
            cash = Fraction(b["cash_now"])
        elif t == "ROUND_CLOSED" and cash is not None:
            cash += Fraction(b["pnl"])
        elif t == "RECONCILE" and b["ok"] == "yes" and cash is None:
            cash = Fraction(b["ledger"]["cash"])
    return cash


def dispose(eng, rec, sha, folder):
    """MVA-001 D3: GET-only. No order may be unresolved and the account must read flat, stable and reconciled. Any cash lost since
    the last accounted cash counts in R20, once; a gain never offsets a loss."""
    end, cls, unresolved = latest_attempt(eng.journal.records, folder, rec["predecessor_closure_sha256"])
    require(not unresolved, "an unresolved order or ledger halt is not disposable")
    before = accounted_cash(eng.journal.records)
    require(before is not None, "no accounted cash basis in the journal")
    loss = min(eng.ledger.cash - before, Fraction(0))
    if loss or eng._round_open_cash is not None:      # C2: booked first, so a failure from here on neither omits nor repeats it
        eng.journal.append("ROUND_CLOSED", {"t_ns": str(eng.clock()), "pnl": S(loss), "residual_btc": "0", "basis": "disposition"})
    bad = eng.reconcile()
    if bad:
        raise GovernanceRefusal(bad)
    eng.journal.append("TRIP_DISPOSITION", {"predecessor_closure_sha256": rec["predecessor_closure_sha256"], "release_sha256": sha,
                       "classification": cls, "cash_before": S(before), "cash_now": S(eng.ledger.cash), "attribution": "UNATTRIBUTED"})


CLOSURE_KEYS = {"kind", "source", "candidate", "policy_digest", "d11r_report_sha256", "renewal_sha256", "release",
                "journal", "orders", "events", "outcome"}


def verify_closure(folder, *, journal, expected=None):
    """Verifies the public projection against the LOCAL private journal: the completed attempt is located
    independently (anchor .. its own end), and every field is re-derived from those records."""
    folder = Path(folder)
    data, _ = _read(folder, CLOSURE_FILE)
    doc = json.loads(data, object_pairs_hook=_unique)
    require(set(doc) == CLOSURE_KEYS and doc["kind"] == CLOSURE_KIND and doc["source"] == PV.SOURCE,
            "not an operational closure projection")
    j = doc["journal"]
    R = _attempt_range(journal, j["anchor_seq"])
    require((R[0]["hash"], R[-1]["seq"], R[-1]["hash"]) == (j["anchor_hash"], j["end_seq"], j["end_hash"]),
            "closure anchor or terminal anchor differs from the local journal")
    mk = R[0]["body"]
    require(mk["experiment_id"] == doc["release"]["experiment_id"] and mk["release_sha256"] == doc["release"]["sha256"]
            and mk["candidate_commit"] == doc["candidate"]["commit"]
            and mk.get("candidate_tree") == doc["candidate"]["tree"]
            and mk["policy_digest"] == doc["policy_digest"] and mk.get("renewal_sha256") == doc["renewal_sha256"]
            and mk.get("d11r_report_sha256") == doc["d11r_report_sha256"],
            "closure identity differs from its anchor")
    if expected is not None:
        require({"commit": doc["candidate"]["commit"], "tree": doc["candidate"]["tree"],
                 "experiment_id": doc["release"]["experiment_id"]} == expected, "closure context differs from expected")
    orders, events = project_attempt(R)
    require(doc["orders"] == orders and doc["events"] == events, "closure orders or events differ from the records")
    require(doc["outcome"] == derive_closure(R), "closure outcome does not re-derive from the records")
    return doc


# ---------------------------------------------------------------- CLI (each command refused without its release)
def main(argv=None, *, radar=None):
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
    ap.add_argument("--renewal", help="run/start: the Step F renewal folder")
    ap.add_argument("--predecessor-closure", help="start/trip/dispose: the predecessor closure folder")
    args = ap.parse_args(argv)
    if radar is not None and args.command != "trip":
        refuse("RADAR requires manual trip")
    harness = Path(__file__).resolve().parent.parent
    rec, sha = check_release(args.command, args.release_record, args.release_sha256,
                             lambda: code_identity(harness)[0], _now())
    if (args.command in ORDER_COMMANDS) != bool(args.renewal):
        refuse("--renewal is required for run/start and only for them")
    if (args.command in (*SESSIONS, "dispose")) != bool(args.predecessor_closure):
        refuse("--predecessor-closure is required for start, trip and dispose and only for them")
    try:
        policy = adopted_policy(args.d11r_report, args.adopt_policy_digest, rec)
    except (OSError, ValueError, KeyError) as e:
        refuse(f"adopted policy: {e}")
    if args.command == "trip" and policy.asset_id and radar is None:
        refuse("selected pair requires RADAR numeric selection")
    if radar is not None:
        try:
            radar.check_release(policy, rec)
        except (ValueError,KeyError) as exc:
            refuse(str(exc))
    home = BD.default_home()
    if args.command in SESSIONS:                                     # FD-SESSION-2: read-only, BEFORE consumption
        bad = preconsumption_readiness(home, args.journal_dir, rec, sha, policy, args.predecessor_closure,
                                       args.renewal, _now())
        if bad:
            refuse("pre-consumption readiness: " + "; ".join(bad) + " -- release NOT consumed and journal unchanged; "
                   "any further invocation or reissue requires separate founder disposition")
    consume_release(home, sha)                                       # before credentials and any I/O
    key, sec = os.environ.get(PRE.ENV_KEY), os.environ.get(PRE.ENV_SECRET)
    if not key or not sec:
        refuse(f"set {PRE.ENV_KEY} and {PRE.ENV_SECRET} in this shell (never printed)")
    cred = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
    market = LiveMarket(ReadOnlyTransport(), symbol=policy.symbol)
    if args.command in ORDER_COMMANDS:
        from .order_transport import paper_broker                   # the ONLY order-capable construction
        broker, _ = paper_broker(cred, symbol=policy.symbol, asset_id=policy.asset_id)
    else:
        broker = readonly_broker(ReadOnlyTransport(cred), symbol=policy.symbol, asset_id=policy.asset_id)
    binding_report = (Path(args.renewal) / RENEWAL_FILE) if args.command in ORDER_COMMANDS else args.d11r_report
    candidate = dict(zip(("commit", "tree"), code_identity(harness)))
    return execute(args.command, policy, broker, market, args.journal_dir, str(binding_report), cred, rec, sha,
                   candidate, Path(args.out), home=home, renewal=args.renewal, read_input=input, write=print,
                   predecessor=args.predecessor_closure, radar=radar)


MAX_EXIT_ATTEMPTS = 10           # the existing Mode A exit-attempt limit (operational.run_mode_a)


def manual_exits(eng, approve, write):
    """FD-C-4: after a TERMINALLY resolved, unfilled or partly filled EXIT (e.g. refused for a delayed deduction),
    each further risk-reducing EXIT is a NEW proposal sized on freshly reconciled venue inventory and approved by
    hand, within the exit deadline and the existing attempt limit. Never a resubmission; any unresolved order, refused
    reconciliation or passed deadline stops and the residual is reported."""
    used = sum(1 for r in eng.journal.records[eng.attempt_seq:] if r["type"] == "PROPOSAL" and r["body"]["side"] == "EXIT")
    did = False
    while used < MAX_EXIT_ATTEMPTS and eng.exit_candidate() and not eng._unresolved_orders():
        used += 1
        try:
            p = eng._proposal("EXIT")
        except GovernanceRefusal as e:
            write("EXIT not proposed: " + "; ".join(e.failures))
            break
        eng.record_proposal(p)
        typed = approve(p)
        if typed is None or typed.strip() != p.approval_token:
            eng.decline(p)
            write("EXIT declined: residual reported")
            break
        try:
            eng.execute(p, eng.approve(p, typed), eng.market.quote)
        except GovernanceRefusal as e:
            write("EXIT refused: " + "; ".join(e.failures))
            break
        did = True
    return did


def execute(command, policy, broker, market, state_root, binding_report, cred, rec, sha, candidate, out, *, home,
            renewal=None, read_input, write, monotonic=time.monotonic_ns, getter=None, predecessor=None, radar=None):
    if radar is not None and command != "trip":
        refuse("RADAR requires manual trip")
    if pair.released(rec) != (policy.symbol, policy.asset_id):
        refuse("selected pair mismatch")
    if policy.asset_id and command not in ("stepf","trip"):
        refuse("pair scope refused")
    if command == "trip" and policy.asset_id:
        if radar is None:
            refuse("pair requires manual selection")
        radar.check_release(policy,rec)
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
                eng.mark(scope, rec, sha, {"candidate_tree": candidate["tree"]})
                acct = broker.get_account()
                bad = raw_eligibility_failures(acct)
                if bad:
                    raise GovernanceRefusal(["Step F account not eligible: " + ",".join(bad)])
                eng.check_feasibility("STEP_F", acct["cash"], acct["equity"])
                eng.reconcile()                                      # fresh broker reconciliation, journaled
                path = export_renewal(eng, acct, rec, sha, candidate, out)
                BD.check_renewal_binding(home, binding_report, account_id)
                BD.record_d11_receipt(home, str(path), account_id)
                write(f"STEP_F_RENEWAL_EXPORTED  folder={out}")
                return 0
            if command == "dispose":
                dispose(eng, rec, sha, predecessor)
                write("TRIP_DISPOSITION_RECORDED")
                return 0
            eng.accept_renewal(renewal, rec, candidate, eng.clock())
            extra = {}
            if command in SESSIONS:                                  # FD-AUTH-1 continuity, before the marker
                check_predecessor(eng.journal.records, predecessor, rec, sha)
                extra = {"predecessor_closure_sha256": rec["predecessor_closure_sha256"],
                         "authorization": "SINGLE_START" if command == "start" else "MANUAL_PER_ORDER", "max_buy_reservation_usd": rec["max_buy_reservation_usd"],
                         "entry_limit_headroom_bps": rec["entry_limit_headroom_bps"],
                         **{k: rec[k] for k in ("session_transition", "session_end_utc") if k in rec}}
                bad = start_readiness_failures(eng, rec, eng.clock())     # prospective, BEFORE any START record
                if bad:
                    eng.journal.append("P21_START_READINESS_REFUSED", {"release_sha256": sha, "failures": bad})
                    raise GovernanceRefusal(bad)
                open_research_session(eng, rec, sha)                      # FD-SESSION-1: one use, then the marker
            eng.mark(scope, rec, sha, dict({"renewal_sha256": hashlib.sha256(
                (Path(renewal) / RENEWAL_FILE).read_bytes()).hexdigest(), "candidate_tree": candidate["tree"]}, **extra))
            eng.deadlines = {"BUY": _utc_ns(rec["entry_deadline_utc"]), "EXIT": _utc_ns(rec["exit_deadline_utc"])}
            acct = broker.get_account()                              # fresh PRE_START: exact policy, sizing, gates
            bad = raw_eligibility_failures(acct)
            if bad:
                eng.journal.append("P21_PROPOSAL_REFUSED", {"side": "BUY", "failures": ["PRE_START ineligible: " + ",".join(bad)]})
                raise GovernanceRefusal(["PRE_START account not eligible: " + ",".join(bad)])
            eng.check_feasibility("PRE_START", acct["cash"], acct["equity"])
            eng.send_released = True
            if command in SESSIONS:
                eng.max_buy_r = Fraction(rec["max_buy_reservation_usd"])
                eng.entry_headroom = Fraction(int(rec["entry_limit_headroom_bps"]), 10000)     # FD-MKT-1
            if command == "start":
                eng.start_approver = f"SINGLE_START:{sha}"
                eng.journal.append("P21_START_AUTHORITY", {"release_sha256": sha, "start_utc_ns": str(eng.clock()),
                                   "mode": "MACHINE_MANAGED_AFTER_SINGLE_START", "human_order_prompts": 0,
                                   "max_buy_reservation_usd": rec["max_buy_reservation_usd"],
                                   "entry_limit_headroom_bps": rec["entry_limit_headroom_bps"]})

                def approve(p):                                      # no per-order human prompt (FD-AUTH-1)
                    write(f"AUTO {p.side} {p.proposal_id[:12]} q={S(p.q)} L={S(p.L)} R={S(p.R)} (single START)")
                    return p.approval_token
            else:
                def approve(p):
                    write(f"PROPOSAL {p.side} {p.proposal_id[:12]} q={S(p.q)} L={S(p.L)} R={S(p.R)} "
                          f"-- type APPROVE {p.proposal_id[:12]} to approve; anything else declines")
                    return read_input("> ")
            try:
                options = {}
                if radar is not None:
                    radar.bind(eng, eng.market)
                    approve = radar.confirm
                    options["manual_exit"] = radar.monitor
                result = eng.run(approve, max_entry_attempts=1, timeout_s=ENTRY_WINDOW_S + EXIT_WINDOW_S, **options)
                if radar is not None:
                    radar.outcome(result)
                if radar is None and manual_exits(eng, approve, write):
                    eng.closure()                                    # re-close after any further manual exit
            finally:                                                 # genuine terminal anchor of this attempt
                eng.journal.append("P21_ATTEMPT_END", {"attempt_seq": eng.attempt_seq,
                                   "unresolved_orders": eng._unresolved_orders()})
            path = export_closure(eng, rec, sha, candidate, out, latency=command == "start")
            outcome = json.loads(path.read_bytes())["outcome"]
            write(f"{outcome['classification']}  certified={outcome['certified']}  folder={out}")
            return 0
    except GovernanceRefusal as e:
        raise SystemExit("refused: " + "; ".join(e.failures)) from None


if __name__ == "__main__":
    sys.exit(main())
