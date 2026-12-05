"""P3 offline session authorization. No operational entry point or transport setup."""
from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import time

from sl_pt_001.evidence import jcs_bytes
from .broker import StubBroker
from .journal import Journal
from .lifecycle import FirstContactPolicy, GovernanceRefusal, NS
from .mode_a import acquire_lock, release_lock
from .operational import run_mode_a

DOMAIN = b"Sentinel EAR P3 session authorization v1\0"
HEX = re.compile("[0-9a-f]+")
AMOUNT = re.compile("[0-9]+(?:\\.[0-9]{1,18})?")
FIELDS = frozenset("""
session_id implementation tree account_commitment policy_digest d11r_sha256
venue symbol entry_start_ns entry_until_ns exit_until_ns entry_elapsed_s exit_elapsed_s
max_qty max_reservation
""".split())


@dataclass(frozen=True)
class Binding:
    """Trusted observations supplied by the offline fixture boundary."""
    implementation: str
    tree: str
    account_commitment: str
    policy_digest: str
    d11r_sha256: str


def refuse(reason):
    raise GovernanceRefusal([reason])


def verify_grant(payload, signature, pinned_public_key):
    # Import only on P3 use so P2 keeps its existing dependency surface.
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        Ed25519PublicKey.from_public_bytes(pinned_public_key).verify(signature, DOMAIN + payload)
        grant = json.loads(payload)
        if set(grant) != FIELDS or jcs_bytes(grant) != payload:
            raise ValueError
        for key, size in (("session_id", 32), ("implementation", 40), ("tree", 40),
                          ("account_commitment", 64), ("policy_digest", 64), ("d11r_sha256", 64)):
            if len(grant[key]) != size or not HEX.fullmatch(grant[key]):
                raise ValueError
        for key in ("entry_start_ns", "entry_until_ns", "exit_until_ns", "entry_elapsed_s", "exit_elapsed_s"):
            if not re.fullmatch(r"[1-9][0-9]{0,19}", grant[key]):
                raise ValueError
        start, entry, exit_ = (int(grant[k]) for k in ("entry_start_ns", "entry_until_ns", "exit_until_ns"))
        if not start < entry <= exit_ or start // (86400 * NS) != (exit_ - 1) // (86400 * NS):
            raise ValueError
        if int(grant["entry_elapsed_s"]) > int(grant["exit_elapsed_s"]):
            raise ValueError
        for key in ("max_qty", "max_reservation"):
            if not AMOUNT.fullmatch(grant[key]) or Fraction(grant[key]) <= 0:
                raise ValueError
        if grant["venue"] != "ALPACA_PAPER" or grant["symbol"] != "BTC/USD":
            raise ValueError
    except (InvalidSignature, ValueError, TypeError, KeyError, OverflowError):
        refuse("invalid or unauthenticated founder session grant")
    return grant


def elapsed_budget(grant, buy):
    return int(grant["entry_elapsed_s" if buy else "exit_elapsed_s"]) * NS


class _Session:
    def __init__(self, engine, grant, digest, revoked, monotonic):
        self.engine, self.grant, self.digest = engine, grant, digest
        self.revoked, self.monotonic = revoked, monotonic
        self.approver = "session:" + digest
        self.started = self.last_tick = monotonic()
        self.last_wall = engine.clock()
        self.revocation_latched = "NONE"

    def check(self, proposal, *, consumed=False):
        if type(self.engine.broker) is not StubBroker:
            refuse("session submit is confined to the offline venue")
        g = self.grant
        try:
            revoked = self.revoked(g["session_id"])
        except Exception:
            revoked = None
        if revoked is True:
            level, reason = "ALL", "revoked"
        elif revoked == "ENTRY":
            level, reason = "ENTRY", "entry revoked"
        elif revoked is False:
            level, reason = "NONE", ""
        else:
            level, reason = "ALL", "revocation unavailable"
        if self.revocation_latched != "ALL" and level != "NONE" and level != self.revocation_latched:
            self.engine.journal.append("SESSION_STOP", {"session_sha256": self.digest,
                                                       "scope": level, "reason": reason})
            self.revocation_latched = level
        if self.revocation_latched == "ALL" or (self.revocation_latched == "ENTRY" and proposal.side == "BUY"):
            refuse("session leg revoked or revocation state unavailable")
        wall, tick = self.engine.clock(), self.monotonic()
        if wall < self.last_wall or tick < self.last_tick:
            refuse("session clock moved backwards")
        self.last_wall, self.last_tick = wall, tick
        elapsed = tick - self.started
        if elapsed >= elapsed_budget(g, proposal.side == "BUY"):
            refuse("session monotonic leg deadline elapsed")
        expiry = "entry_until_ns" if proposal.side == "BUY" else "exit_until_ns"
        if not int(g["entry_start_ns"]) <= wall < int(g[expiry]):
            refuse("session UTC leg window closed")
        if proposal.side not in ("BUY", "EXIT") or proposal.mode != "OPERATIONAL_TEST":
            refuse("proposal outside session scope")
        if proposal.policy_digest != g["policy_digest"] or self.engine.policy.digest() != g["policy_digest"]:
            refuse("session policy binding changed")
        if not 0 < proposal.q <= Fraction(g["max_qty"]):
            refuse("session quantity cap exceeded")
        if proposal.side == "BUY" and proposal.R > Fraction(g["max_reservation"]):
            refuse("session reservation cap exceeded")
        intents = [r["body"] for r in self.engine.journal.of_type("SEND_INTENT")
                   if r["body"].get("session_sha256") == self.digest]
        side = "buy" if proposal.side == "BUY" else "sell"
        spent = [i for i in intents if i["request"]["side"] == side]
        if len(spent) != int(consumed) or (spent and spent[0]["proposal_id"] != proposal.proposal_id):
            refuse("session submission allowance already consumed or not bound")
        if side == "sell":
            buys = [i for i in intents if i["request"]["side"] == "buy"]
            if len(buys) != 1 or not any(
                r["body"]["coid"] == buys[0]["coid"] and Fraction(r["body"]["filled_qty"]) > 0
                for r in self.engine.journal.of_type("TERMINAL")
            ):
                refuse("session EXIT requires its own reconciled BUY fill")
        return {"session_sha256": self.digest, "session_id": g["session_id"],
                "session_checked_utc_ns": str(wall), "session_elapsed_ns": str(elapsed),
                "session_revocation": self.revocation_latched}


def run_offline_session(engine, market, binding, payload, signature, pinned_public_key, revoked,
                        *, monotonic=time.monotonic_ns):
    """Consume a signed session once on the existing locked fixture journal."""
    if type(engine.broker) is not StubBroker or engine.recovery or not isinstance(engine.policy, FirstContactPolicy):
        refuse("P3 candidate accepts only ordinary first-contact StubBroker fixtures")
    grant = verify_grant(payload, signature, pinned_public_key)
    if any(grant[k] != v for k, v in vars(binding).items()) or binding.policy_digest != engine.policy.digest():
        refuse("session binding mismatch")
    lock = acquire_lock(str(Path(engine.journal.path).parent))
    try:
        if Journal(engine.journal.path).records != engine.journal.records:
            refuse("session journal view is stale")
        if any(r["body"]["grant"]["session_id"] == grant["session_id"]
               for r in engine.journal.of_type("SESSION_CLAIM")):
            refuse("session already consumed; no restart resume")
        if engine.authority != "ACTIVE" or engine.exposure_state() != "FLAT":
            refuse("session requires active authority and reconciled flat startup")
        if not int(grant["entry_start_ns"]) <= engine.clock() < int(grant["entry_until_ns"]):
            refuse("session outside entry window at admission")
        digest = hashlib.sha256(payload).hexdigest()
        session = _Session(engine, grant, digest, revoked, monotonic)
        engine.journal.append("SESSION_CLAIM", {"grant": grant, "signature": signature.hex(),
                              "public_key_sha256": hashlib.sha256(pinned_public_key).hexdigest(),
                              "session_sha256": digest, "start_utc_ns": str(session.last_wall)})
        result = run_mode_a(engine, market, None, session=session)
        engine.journal.append("SESSION_END", {"session_sha256": digest, "milestone": result["milestone"],
                              "elapsed_ns": str(monotonic() - session.started)})
        return result
    finally:
        release_lock(lock)


def reconstruct_intents(journal, session_id, pinned_public_key):
    """Verify authority/request provenance. P2 closure remains responsible for outcomes."""
    journal.verify()
    claims = [r for r in journal.of_type("SESSION_CLAIM") if r["body"]["grant"]["session_id"] == session_id]
    if len(claims) != 1:
        refuse("expected one durable session claim")
    claim = claims[0]
    body = claim["body"]
    payload = jcs_bytes(body["grant"])
    grant = verify_grant(payload, bytes.fromhex(body["signature"]), pinned_public_key)
    digest = hashlib.sha256(payload).hexdigest()
    if body["session_sha256"] != digest or body["public_key_sha256"] != hashlib.sha256(pinned_public_key).hexdigest():
        refuse("session claim fingerprint mismatch")
    segment = []
    for row in journal.records[claim["seq"] + 1:]:
        if row["type"] in ("ENGINE_START", "SESSION_CLAIM", "SESSION_END"):
            break
        segment.append(row)
    intents, spent = [], set()
    for index, row in enumerate(segment):
        if row["type"] != "SEND_INTENT":
            continue
        intent = row["body"]
        prior = segment[:index]
        auths = [r["body"] for r in prior if r["type"] == "AUTHORIZATION"
                 and r["body"]["auth_id"] == intent["auth_id"]]
        proposals = [r["body"] for r in prior if r["type"] == "PROPOSAL"
                     and r["body"]["proposal_id"] == intent["proposal_id"]]
        if len(auths) != 1 or len(proposals) != 1:
            refuse("missing or duplicated proposal or authorization")
        auth, proposal = auths[0], proposals[0]
        proposal_body = {k: v for k, v in proposal.items() if k != "proposal_id"}
        side = {"BUY": "buy", "EXIT": "sell"}.get(proposal["side"])
        request = {"symbol": "BTC/USD", "qty": proposal["q"], "side": side, "type": "limit",
                   "time_in_force": "ioc", "limit_price": proposal["L"],
                   "client_order_id": "SL1I-" + auth["auth_id"][:32]}
        expiry = int(grant["entry_until_ns"] if side == "buy" else grant["exit_until_ns"])
        if (
            intent.get("session_sha256") != digest or intent.get("session_id") != session_id
            or auth["approver"] != "session:" + digest or auth["proposal_id"] != intent["proposal_id"]
            or hashlib.sha256(jcs_bytes({"p": auth["proposal_id"], "t": auth["approved_ns"],
                                        "who": auth["approver"]})).hexdigest() != auth["auth_id"]
            or proposal["mode"] != "OPERATIONAL_TEST"
            or not int(proposal["created_ns"]) <= int(auth["approved_ns"]) <= int(auth["deadline_ns"])
            or not int(auth["approved_ns"]) <= int(intent["session_checked_utc_ns"]) <= int(intent["t_intent_ns"])
            or hashlib.sha256(jcs_bytes(proposal_body)).hexdigest() != intent["proposal_id"]
            or auth["policy_digest"] != grant["policy_digest"] or proposal["policy_digest"] != grant["policy_digest"]
            or intent["request"] != request or intent["coid"] != request["client_order_id"]
            or hashlib.sha256(jcs_bytes(request)).hexdigest() != intent["request_sha256"]
            or not int(grant["entry_start_ns"]) <= int(intent["session_checked_utc_ns"]) < expiry
            or not 0 <= int(intent["session_elapsed_ns"]) < elapsed_budget(grant, side == "buy")
            or side is None or side in spent or not 0 < Fraction(request["qty"]) <= Fraction(grant["max_qty"])
            or (side == "buy" and Fraction(proposal["R"]) > Fraction(grant["max_reservation"]))
            or (side == "sell" and ("buy" not in spent or not any(
                r["type"] == "TERMINAL" and r["body"]["coid"] == intents[0]["coid"]
                and Fraction(r["body"]["filled_qty"]) > 0 for r in prior
            )))
        ):
            refuse("session intent provenance or scope mismatch")
        intents.append(intent)
        spent.add(side)
    return intents


_WIRE_OUTCOMES = frozenset(("ORDER_ACK", "FILL", "TERMINAL", "REJECTED", "AMBIGUOUS", "AMBIGUOUS_RESOLVED"))
_VENUE_OUTCOMES = _WIRE_OUTCOMES - {"AMBIGUOUS"}


def _transport_disposition(rows, iid, gate_row):
    outcomes = [r for r in rows if r["type"] in _WIRE_OUTCOMES]
    not_sent = [r for r in rows if r["type"] == "NOT_SENT"]
    refused = [r for r in rows if r["type"] == "SEND_GATE_REFUSED"]
    if any(r["seq"] <= iid for r in outcomes + not_sent + refused):
        refuse("transport outcome precedes durable intent")
    if len(not_sent) > 1 or len(refused) > 1 or ((not_sent or refused) and outcomes):
        refuse("pre-wire refusal or NOT_SENT contradicts submission outcome")
    if not gate_row:
        if outcomes:
            return "UNRESOLVED_MISSING_GATE", outcomes
        if not_sent:
            return "NOT_SENT", outcomes
        return "NOT_OBSERVED", outcomes

    gate = gate_row["body"]
    if gate["failures"]:
        if outcomes:
            refuse("refused transport gate contradicts submission outcome")
        if not refused or refused[0]["body"]["why"] != gate["failures"]:
            refuse("transport refusal does not match its durable refusal record")
        if not (refused[0]["seq"] < gate_row["seq"]
                and (not not_sent or refused[0]["seq"] < not_sent[0]["seq"] < gate_row["seq"])):
            refuse("pre-wire refusal records out of order")
        return "REFUSED", outcomes
    if refused:
        refuse("passing transport observation contradicts durable refusal")
    if not_sent:
        return "NOT_SENT", outcomes
    if any(r["seq"] <= gate_row["seq"] for r in outcomes if r["type"] in _VENUE_OUTCOMES):
        refuse("venue outcome precedes transport observation")
    kinds = [r["type"] for r in outcomes]
    if kinds.count("ORDER_ACK") > 1 or kinds.count("TERMINAL") > 1 or kinds.count("AMBIGUOUS") > 1:
        refuse("duplicate transport outcomes")
    if "REJECTED" in kinds:
        if kinds != ["REJECTED"]:
            refuse("definitive rejection contradicts other submission outcome")
        return "REJECTED", outcomes
    if "AMBIGUOUS_RESOLVED" in kinds and ("AMBIGUOUS" not in kinds
            or kinds.index("AMBIGUOUS_RESOLVED") < kinds.index("AMBIGUOUS")):
        refuse("ambiguity resolved without a prior ambiguous outcome")
    known = {"ORDER_ACK", "AMBIGUOUS_RESOLVED"}
    for index, kind in enumerate(kinds):
        if kind in ("FILL", "TERMINAL") and not known.intersection(kinds[:index]):
            refuse("fill or terminal outcome precedes acknowledgement or resolution")
        if kind == "FILL" and "TERMINAL" in kinds[:index]:
            refuse("fill recorded after terminal outcome")
    if "FILL" in kinds:
        return "FILLED", outcomes
    if "TERMINAL" in kinds:
        return "TERMINAL", outcomes
    if "ORDER_ACK" in kinds or "AMBIGUOUS_RESOLVED" in kinds:
        return "ACKNOWLEDGED", outcomes
    if "AMBIGUOUS" in kinds:
        return "AMBIGUOUS", outcomes
    return "UNRESOLVED_NO_OUTCOME", outcomes


def reconstruct_transport(journal, session_id, pinned_public_key, policy):
    """Recompute final transport predicates. Missing check evidence stays explicit."""
    intents = reconstruct_intents(journal, session_id, pinned_public_key)
    grant = next(r["body"]["grant"] for r in journal.of_type("SESSION_CLAIM")
                 if r["body"]["grant"]["session_id"] == session_id)
    if policy.digest() != grant["policy_digest"]:
        refuse("transport verification requires the signed policy")
    results = []
    for intent in intents:
        coid = intent["coid"]
        gates = [r for r in journal.of_type("SESSION_TRANSPORT_CHECK") if r["body"]["coid"] == coid]
        iid = next(r["seq"] for r in journal.of_type("SEND_INTENT") if r["body"]["coid"] == coid)
        rows = [r for r in journal.records if r["body"].get("coid") == coid]
        if not gates:
            disposition, outcomes = _transport_disposition(rows, iid, None)
            results.append({"coid": coid, "status": "NOT_OBSERVED", "outcome": disposition,
                            "observed_outcomes": [r["type"] for r in outcomes]})
            continue
        if len(gates) != 1 or gates[0]["body"]["session_sha256"] != intent["session_sha256"]:
            refuse("transport record duplicated or unbound")
        gate = gates[0]["body"]
        if (gates[0]["seq"] <= iid or gate["request_sha256"] != intent["request_sha256"]
                or gate["quote_ns"] != intent["session_send_quote"]["t_ns"]):
            refuse("transport sample does not bind the prior intent and quote")
        auth = next(r["body"] for r in journal.of_type("AUTHORIZATION") if r["body"]["auth_id"] == intent["auth_id"])
        now, quote, issued = map(int, (gate["gate_utc_ns"], gate["quote_ns"], intent["t_intent_ns"]))
        expected = list(gate["session_failures"])  # external revocation/refusal is an observed input
        if not expected:
            buy = intent["request"]["side"] == "buy"
            expiry = int(grant["entry_until_ns" if buy else "exit_until_ns"])
            if (
                not int(intent["t_intent_ns"]) <= int(gate["session_checked_utc_ns"]) <= now
                or gate["session_id"] != session_id
                or not int(grant["entry_start_ns"]) <= int(gate["session_checked_utc_ns"]) < expiry
                or not int(intent["session_elapsed_ns"]) <= int(gate["session_elapsed_ns"]) < elapsed_budget(grant, buy)
                or gate["session_revocation"] not in (("NONE",) if buy else ("NONE", "ENTRY"))
            ):
                refuse("transport session predicates do not reconstruct")
        if now < issued: expected.append("clock moved backwards before send")
        if now > int(auth["deadline_ns"]): expected.append("authorization expired at send")
        if now - quote > policy.freshness_s * NS: expected.append("quote stale at send")
        if now - issued > policy.delta_send_s * NS: expected.append("delta_send exceeded at send")
        if expected != gate["failures"]:
            refuse("transport result differs from reconstructed predicates")
        disposition, outcomes = _transport_disposition(rows, iid, gates[0])
        results.append({"coid": coid, "status": "REFUSED" if expected else "PASSED", "failures": expected,
                        "outcome": disposition, "observed_outcomes": [r["type"] for r in outcomes],
                        "observed_session_failures": gate["session_failures"],
                        "recomputed_transport_failures": expected[len(gate["session_failures"]):]})
    return results
