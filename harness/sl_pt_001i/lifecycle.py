"""Governed order lifecycle: proposal -> single-use manual approval -> pre-send checks -> durable SEND_INTENT ->
submit (IOC limit) -> outcome (full / partial / zero / rejected / AMBIGUOUS) -> ledger -> reconciliation -> closure.

Two checkpoints in one process (supersession plan S6): (a) proposal construction; (p) pre-send, fresh quote.
Any pre-send failure kills the authorization; nothing is repriced or resized. Exact Fractions throughout.
Operational closure (flat, no open order, nothing AMBIGUOUS, L-1..L-3 reconciled) is DISTINCT from accounting
finality (fees posted and checked; Alpaca documents end-of-day fee posting).
"""
from dataclasses import dataclass, field
from fractions import Fraction
import hashlib

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001.exact import round_limit, floor_to, ceil_cent, to_decimal_string
from .broker import TransportUncertain, TERMINAL

NS = 1_000_000_000
MODES = ("OPERATIONAL_TEST", "STRATEGY")
EXIT_REASONS = ("E1_SESSION_FLATTEN", "E2_TIME_STOP", "E3_SOFT_STOP", "E4_SIGNAL", "OPERATIONAL_EXIT")


def S(x):
    return to_decimal_string(Fraction(x))


@dataclass(frozen=True)
class Policy:
    """P-1.0 draft values. Increments and minimum are UNVERIFIED until paper pre-flight (OAT-6)."""
    reference_capital: Fraction = Fraction(3000)
    max_buy_reservation: Fraction = Fraction(150)        # R7
    max_btc_notional: Fraction = Fraction(300)           # R8
    equity_buy_gate: Fraction = Fraction(2700)           # R12, scaled 0.9 x reference capital [PROP]
    freshness_s: int = 15                                # R4
    band: Fraction = Fraction(1, 100)                    # R5
    approval_window_s: int = 90                          # R13 (W)
    delta_send_s: int = 10                               # S7
    min_order_size: Fraction = Fraction("0.0001")        # UNVERIFIED
    qty_increment: Fraction = Fraction("0.0001")         # UNVERIFIED
    price_increment: Fraction = Fraction("0.01")         # UNVERIFIED (P-0.2 carried "1")
    f_res: Fraction = Fraction("0.0025")                 # taker tier 1, DOCUMENTED
    symbol: str = "BTC/USD"

    def digest(self):
        return sha256_hex(jcs_bytes({k: (S(v) if isinstance(v, Fraction) else str(v))
                                     for k, v in self.__dict__.items()}))


@dataclass(frozen=True)
class Quote:
    bid: Fraction
    ask: Fraction
    t_ns: int

    @property
    def mid(self):
        return (self.bid + self.ask) / 2


@dataclass
class Proposal:
    mode: str
    side: str                # BUY | EXIT
    q: Fraction
    L: Fraction
    R: Fraction              # BUY reservation; 0 for EXIT
    reason: str
    bar_t_ns: int
    quote: Quote
    created_ns: int
    policy_digest: str

    def body(self):
        return {"mode": self.mode, "side": self.side, "q": S(self.q), "L": S(self.L), "R": S(self.R),
                "reason": self.reason, "bar_t_ns": str(self.bar_t_ns), "created_ns": str(self.created_ns), "tif": "ioc",
                "quote": {"bid": S(self.quote.bid), "ask": S(self.quote.ask), "t_ns": str(self.quote.t_ns)},
                "policy_digest": self.policy_digest, "symbol": "BTC/USD", "type": "limit"}

    @property
    def proposal_id(self):
        return sha256_hex(jcs_bytes(self.body()))

    @property
    def approval_token(self):
        return "APPROVE " + self.proposal_id[:12]


def propose_entry(mode, quote, bar_t_ns, now_ns, cash_available, policy, target_notional=None, reason="E0_ENTRY"):
    """BUY at L = ask rounded DOWN; q sized to min(R7 cap, target, cash) and floored to the quantity increment."""
    if mode not in MODES:
        raise ValueError(mode)
    L = round_limit(quote.ask, "BUY", policy.price_increment)
    budget = min(policy.max_buy_reservation, Fraction(cash_available),
                 Fraction(target_notional) if target_notional is not None else policy.max_buy_reservation)
    q = floor_to(budget / (L * (1 + policy.f_res)), policy.qty_increment)
    if mode == "OPERATIONAL_TEST" and target_notional is None:
        q = policy.min_order_size                         # smallest venue-permitted exposure
    R = ceil_cent(q * L * (1 + policy.f_res))
    return Proposal(mode, "BUY", q, L, R, reason, bar_t_ns, quote, now_ns, policy.digest())


def propose_exit(mode, quote, bar_t_ns, now_ns, btc_available, policy, reason):
    if reason not in EXIT_REASONS:
        raise ValueError(reason)
    L = round_limit(quote.bid, "EXIT", policy.price_increment)
    q = floor_to(Fraction(btc_available), policy.qty_increment)
    return Proposal(mode, "EXIT", q, L, Fraction(0), reason, bar_t_ns, quote, now_ns, policy.digest())


def exit_reason(now_ns, entry_ns, avg_entry, bid, session_end_ns, signal, max_hold_s=4 * 3600, soft_stop=Fraction(15, 1000)):
    """Strategy-mode exit precedence E1 > E2 > E3 > E4 (plan §4.3). Returns reason or None."""
    if now_ns >= session_end_ns - 15 * 60 * NS: return "E1_SESSION_FLATTEN"
    if now_ns - entry_ns >= max_hold_s * NS: return "E2_TIME_STOP"
    if Fraction(bid) <= Fraction(avg_entry) * (1 - soft_stop): return "E3_SOFT_STOP"
    if signal == "EXIT": return "E4_SIGNAL"
    return None


@dataclass
class Approval:
    proposal_id: str
    approved_ns: int
    deadline_ns: int
    approver: str
    consumed: bool = False

    @property
    def approval_id(self):
        return sha256_hex(jcs_bytes({"p": self.proposal_id, "t": str(self.approved_ns), "who": self.approver}))


class GovernanceRefusal(Exception):
    def __init__(self, failures):
        super().__init__("; ".join(failures)); self.failures = failures


class Engine:
    """Single-writer lifecycle engine over one ledger, one journal and one broker (stub or paper client)."""

    def __init__(self, ledger, journal, broker, policy, clock, latest_bar_t):
        self.ledger, self.journal, self.broker, self.policy = ledger, journal, broker, policy
        self.clock = clock                      # () -> now ns
        self.latest_bar_t = latest_bar_t        # () -> t_ns of latest completed bar
        self.used_approvals = set()
        self.ambiguous = {}                     # coid -> auth body
        self.orders = {}                        # coid -> dict(state...)
        closed = {r["body"]["coid"] for t in ("TERMINAL", "NOT_SENT", "AMBIGUOUS_RESOLVED") for r in journal.of_type(t)}
        for r in journal.of_type("SEND_INTENT"):          # restart recovery: an unresolved intent is AMBIGUOUS
            c = r["body"]["coid"]
            self.orders[c] = {"state": "INTENT_RECOVERED", "body": r["body"]["request"]}
            if c not in closed:
                self.ambiguous[c] = r["body"]["request"]

    # ---- (a) proposal recorded
    def record_proposal(self, p):
        self.journal.append("PROPOSAL", dict(p.body(), proposal_id=p.proposal_id))
        return p.proposal_id

    # ---- manual approval (single-use, bound to proposal hash)
    def approve(self, p, typed, approver="founder"):
        now = self.clock()
        if typed.strip() != p.approval_token:
            self.journal.append("APPROVAL_REFUSED", {"proposal_id": p.proposal_id, "why": "token mismatch"})
            raise GovernanceRefusal(["approval token does not match proposal"])
        deadline = p.created_ns + self.policy.approval_window_s * NS
        if now > deadline:
            self.journal.append("APPROVAL_REFUSED", {"proposal_id": p.proposal_id, "why": "late"})
            raise GovernanceRefusal(["approval after deadline"])
        a = Approval(p.proposal_id, now, deadline, approver)
        self.journal.append("APPROVAL", {"proposal_id": p.proposal_id, "approval_id": a.approval_id,
                                         "approved_ns": str(now), "deadline_ns": str(deadline), "approver": approver})
        return a

    # ---- (p) pre-send checks
    def presend_failures(self, p, a, quote):
        pol, led, now = self.policy, self.ledger, self.clock()
        f = []
        if a.proposal_id != p.proposal_id: f.append("approval bound to a different proposal")
        if a.consumed or a.approval_id in self.used_approvals: f.append("approval already used")
        if now > a.deadline_ns: f.append("authorization expired")
        if led.halted: f.append("ledger halted: " + led.halted)
        if self.ambiguous: f.append("AMBIGUOUS order unresolved (R16)")
        if led.open_reservations() or self.broker.list_open_orders(): f.append("open order or reservation (R11/R16)")
        if self.latest_bar_t() != p.bar_t_ns: f.append("decision bar superseded (R21)")
        if not (0 < quote.bid < quote.ask): f.append("quote invalid")
        if quote.t_ns > now or now - quote.t_ns > pol.freshness_s * NS: f.append("quote stale (R4)")
        if quote.bid > 0 and abs(p.L - quote.mid) > pol.band * quote.mid: f.append("limit outside band (R5)")
        if p.q < pol.min_order_size: f.append("q below minimum (R10)")
        if p.q % pol.qty_increment != 0: f.append("q off increment (R10)")
        if p.L % pol.price_increment != 0: f.append("L off increment (R10)")
        if p.side == "BUY":
            if p.R > led.cash_available: f.append("R exceeds cash_available (R6)")
            if p.R > pol.max_buy_reservation: f.append("R exceeds per-BUY cap (R7)")
            if led.held_btc * quote.bid + p.R > pol.max_btc_notional: f.append("BTC notional cap (R8)")
            if led.cash + led.held_btc * quote.bid < pol.equity_buy_gate: f.append("equity below buy gate (R12)")
        else:
            if p.q > led.btc_available: f.append("q_exit exceeds btc_available (R9)")
            if led.held_btc < pol.min_order_size: f.append("EXIT while flat (R15)")
        return f

    # ---- send
    def execute(self, p, a, quote):
        f = self.presend_failures(p, a, quote)
        if f:
            self.journal.append("AUTHORIZATION_KILLED", {"proposal_id": p.proposal_id, "failures": f})
            raise GovernanceRefusal(f)
        a.consumed = True; self.used_approvals.add(a.approval_id)
        coid = "SL1I-" + a.approval_id[:32]
        if coid in self.orders:
            raise GovernanceRefusal(["duplicate client order id"])
        if p.side == "BUY":
            self.ledger.reserve_buy(coid, p.q, p.L)
        else:
            self.ledger.reserve_exit(coid, p.q)
        side = "buy" if p.side == "BUY" else "sell"
        body = {"symbol": "BTC/USD", "qty": S(p.q), "side": side, "type": "limit", "time_in_force": "ioc",
                "limit_price": S(p.L), "client_order_id": coid}
        t_intent = self.clock()
        self.journal.append("SEND_INTENT", {"coid": coid, "proposal_id": p.proposal_id, "approval_id": a.approval_id,
                                            "request_sha256": sha256_hex(jcs_bytes(body)), "request": body,
                                            "t_intent_ns": str(t_intent)})
        self.orders[coid] = {"state": "SENDING", "proposal": p, "body": body}
        if self.clock() - t_intent > self.policy.delta_send_s * NS:
            self.orders[coid]["state"] = "NOT_SENT"
            self.journal.append("NOT_SENT", {"coid": coid, "why": "delta_send exceeded before send"})
            self.ledger.release(coid, "NOT_SENT")
            return coid
        try:
            ack = self.broker.submit_order(body)
        except TransportUncertain as e:
            self.orders[coid]["state"] = "AMBIGUOUS"; self.ambiguous[coid] = body
            self.journal.append("AMBIGUOUS", {"coid": coid, "why": str(e)})
            return coid
        self.journal.append("ORDER_ACK", {"coid": coid, "http": ack.get("_http", 0), "status": ack.get("status", ""),
                                          "venue_id": ack.get("id", "")})
        if ack.get("_http") != 200:
            self.orders[coid]["state"] = "REFUSED_BY_VENUE"; self.ledger.release(coid, "VENUE_REFUSED")
            return coid
        self.settle(coid)
        return coid

    # ---- resolve AMBIGUOUS by original COID only (no replacement order)
    def resolve_ambiguous(self, coid):
        o = self.broker.get_order_by_coid(coid)
        if o.get("_http") == 404:
            self.journal.append("AMBIGUOUS_RESOLVED", {"coid": coid, "finding": "NOT_FOUND",
                                                       "residual": "remote acceptance race not bounded locally"})
            self.ambiguous.pop(coid); self.orders[coid]["state"] = "NOT_FOUND"
            self.ledger.release(coid, "NOT_FOUND_BY_COID")
            return "NOT_FOUND"
        self.journal.append("AMBIGUOUS_RESOLVED", {"coid": coid, "finding": "FOUND", "status": o["status"]})
        self.ambiguous.pop(coid)
        self.settle(coid)
        return "FOUND"

    # ---- terminal state, fills, release
    def settle(self, coid):
        o = self.broker.get_order_by_coid(coid)
        if o.get("status") not in TERMINAL:
            self.orders[coid]["state"] = "OPEN"; return "OPEN"          # IOC should not rest; reported, not assumed
        for fl in self.broker.get_fills():
            if fl["client_order_id"] == coid:
                applied = self.ledger.apply_fill(coid, fl["id"], fl["qty"], fl["price"], fee_usd=fl.get("fee_usd", "0"))
                self.journal.append("FILL" if applied else "FILL_DUPLICATE_IGNORED",
                                    {"coid": coid, "fill_id": fl["id"], "qty": fl["qty"], "price": fl["price"]})
        self.ledger.observe_cumulative(coid, o["filled_qty"])
        self.ledger.release(coid, "TERMINAL:" + o["status"])
        filled = Fraction(o["filled_qty"]); q = self.ledger.res[coid]["q"]
        outcome = "FULL" if filled == q else ("PARTIAL" if filled > 0 else "ZERO")
        self.orders[coid].update(state="TERMINAL", status=o["status"], outcome=outcome, filled=filled)
        self.journal.append("TERMINAL", {"coid": coid, "status": o["status"], "outcome": outcome, "filled_qty": S(filled)})
        return outcome

    # ---- reconciliation L-1..L-3
    def reconcile(self):
        f = []
        for coid, st in self.orders.items():                                   # L-1
            if "body" in st:
                rec = [r for r in self.journal.of_type("SEND_INTENT") if r["body"]["coid"] == coid][0]
                if rec["body"]["request"] != st["body"]: f.append(f"L-1 {coid}: request differs from intent")
        acct = self.broker.get_account()                                        # L-2
        if Fraction(acct["cash"]) != self.ledger.cash: f.append("L-2 cash mismatch")
        pos = sum((Fraction(x["qty"]) for x in self.broker.get_positions()), Fraction(0))
        if pos != self.ledger.held_btc: f.append("L-2 BTC position mismatch")
        if self.broker.list_open_orders(): f.append("L-2 broker has open orders")
        known = set(self.orders)                                                # L-3
        for o in getattr(self.broker, "orders", {}).values():
            if o["client_order_id"] not in known: f.append(f"L-3 unmediated broker order {o['id']}")
        self.journal.append("RECONCILE", {"ok": "yes" if not f else "no", "failures": f,
                                          "ledger": {k: (S(v) if isinstance(v, Fraction) else str(v))
                                                     for k, v in self.ledger.snapshot().items()}})
        return f

    def closure(self):
        """Operational closure vs accounting finality (fees post end of day per Alpaca docs; paper UNVERIFIED)."""
        rec = self.reconcile()
        flat = self.ledger.held_btc < self.policy.min_order_size
        op = flat and not rec and not self.ambiguous and not self.ledger.open_reservations() and not self.ledger.halted
        status = {"operationally_closed": "yes" if op else "no", "flat": "yes" if flat else "no",
                  "reconciliation_failures": rec, "ambiguous": sorted(self.ambiguous),
                  "accounting_final": "no", "accounting_pending": "fee posting (end of day) and L-2 fee check"}
        self.journal.append("CLOSURE", status)
        return status
