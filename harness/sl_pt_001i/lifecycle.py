"""Governed order lifecycle (Strike I-2 revision; closes I1-G01..G07).

proposal -> manual approval creates a recorded AUTHORIZATION (single use) -> pre-send:
  1. blocking broker reads (open orders, account, positions) compared exactly with the ledger,
  2. THEN, with the clock read after those calls: approval expiry, a freshly fetched quote, band, increments,
     flat-before-entry, exposure limits (R6 R7 R8 R11 R12 R17 R19 R20),
  3. reservation derived from the exact request body, durable SEND_INTENT (fsync),
  4. final gate immediately before submit (expiry, quote age, delta_send),
-> submit -> classified outcome: ACCEPTED / REJECTED (definitive) / UNCERTAIN (AMBIGUOUS) / NOT_SENT
-> settle: venue cumulative must equal reconstructed fills, else HALT (no release)
-> reconciliation L-1..L-3 -> closure (operational: FLAT only; dust distinguished) vs accounting finality.

Order authority starts SUSPENDED and is granted only by resume_authority(), an authoritative reconciliation
against the broker (I1-G05). Stale local state is never proof of broker state.
"""
from dataclasses import dataclass
from fractions import Fraction

from sl_pt_001.evidence import jcs_bytes, sha256_hex
from sl_pt_001.exact import round_limit, floor_to, ceil_to, ceil_cent, to_decimal_string
from .broker import TransportUncertain, TransportNotSent, TERMINAL, classify_submit

NS = 1_000_000_000
DAY_NS = 86_400 * NS
MODES = ("OPERATIONAL_TEST", "STRATEGY")
EXIT_REASONS = ("E1_SESSION_FLATTEN", "E2_TIME_STOP", "E3_SOFT_STOP", "E4_SIGNAL", "OPERATIONAL_EXIT")


def S(x):
    return to_decimal_string(Fraction(x))


@dataclass(frozen=True)
class Policy:
    """P-1.0 draft. Increments/minimum UNVERIFIED until paper pre-flight. Capital-dependent limits are [PROP] (D2)."""
    reference_capital: Fraction = Fraction(3000)
    max_buy_reservation: Fraction = Fraction(150)        # R7
    max_btc_notional: Fraction = Fraction(300)           # R8
    equity_buy_gate: Fraction = Fraction(2700)           # R12 [PROP: see D2 capital discrepancy]
    freshness_s: int = 15                                # R4
    band: Fraction = Fraction(1, 100)                    # R5
    approval_window_s: int = 90                          # R13
    delta_send_s: int = 10                               # S7
    max_entries_per_day: int = 6                         # R19
    max_entries_per_session: int = 3                     # R19
    daily_loss_stop: Fraction = Fraction(15)             # R20 [PROP]
    entry_cutoff_s: int = 1800                           # R17: no entries in the last 30 min of a session
    not_found_queries: int = 3                           # I1-G01
    not_found_span_s: int = 60                           # I1-G01
    min_order_size: Fraction = Fraction("0.0001")        # UNVERIFIED
    qty_increment: Fraction = Fraction("0.0001")         # UNVERIFIED
    price_increment: Fraction = Fraction("0.01")         # UNVERIFIED
    f_res: Fraction = Fraction("0.0025")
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
    side: str
    q: Fraction
    L: Fraction
    R: Fraction
    reason: str
    bar_t_ns: int
    quote: Quote
    created_ns: int
    policy_digest: str

    def body(self):
        return {"mode": self.mode, "side": self.side, "q": S(self.q), "L": S(self.L), "R": S(self.R),
                "reason": self.reason, "bar_t_ns": str(self.bar_t_ns), "created_ns": str(self.created_ns),
                "tif": "ioc", "quote": {"bid": S(self.quote.bid), "ask": S(self.quote.ask), "t_ns": str(self.quote.t_ns)},
                "policy_digest": self.policy_digest, "symbol": "BTC/USD", "type": "limit"}

    @property
    def proposal_id(self):
        return sha256_hex(jcs_bytes(self.body()))

    @property
    def approval_token(self):
        return "APPROVE " + self.proposal_id[:12]


def reservation_for(q, L, policy):
    return ceil_cent(Fraction(q) * Fraction(L) * (1 + policy.f_res))


def smallest_exitable_q(policy):
    """BUY fees are charged in BTC (Alpaca docs): held = q(1 - f). The smallest entry whose post-fee holding is
    still >= the venue minimum, on the quantity increment."""
    return ceil_to(policy.min_order_size / (1 - policy.f_res), policy.qty_increment)


def propose_entry(mode, quote, bar_t_ns, now_ns, cash_available, policy, target_notional=None, reason="E0_ENTRY"):
    if mode not in MODES:
        raise ValueError(mode)
    L = round_limit(quote.ask, "BUY", policy.price_increment)
    if mode == "OPERATIONAL_TEST" and target_notional is None:
        q = smallest_exitable_q(policy)
    else:
        budget = min(policy.max_buy_reservation, Fraction(cash_available),
                     Fraction(target_notional) if target_notional is not None else policy.max_buy_reservation)
        q = floor_to(budget / (L * (1 + policy.f_res)), policy.qty_increment)
    return Proposal(mode, "BUY", q, L, reservation_for(q, L, policy), reason, bar_t_ns, quote, now_ns, policy.digest())


def propose_exit(mode, quote, bar_t_ns, now_ns, btc_available, policy, reason):
    if reason not in EXIT_REASONS:
        raise ValueError(reason)
    L = round_limit(quote.bid, "EXIT", policy.price_increment)
    q = floor_to(Fraction(btc_available), policy.qty_increment)
    return Proposal(mode, "EXIT", q, L, Fraction(0), reason, bar_t_ns, quote, now_ns, policy.digest())


def exit_reason(now_ns, entry_ns, avg_entry, bid, session_end_ns, signal, max_hold_s=4 * 3600, soft_stop=Fraction(15, 1000)):
    if now_ns >= session_end_ns - 15 * 60 * NS: return "E1_SESSION_FLATTEN"
    if now_ns - entry_ns >= max_hold_s * NS: return "E2_TIME_STOP"
    if Fraction(bid) <= Fraction(avg_entry) * (1 - soft_stop): return "E3_SOFT_STOP"
    if signal == "EXIT": return "E4_SIGNAL"
    return None


@dataclass
class Authorization:
    """Created only by Engine.approve and held in Engine.auths (I1-G04). States: ACTIVE, KILLED, CONSUMED."""
    auth_id: str
    proposal_id: str
    approved_ns: int
    deadline_ns: int
    approver: str
    state: str = "ACTIVE"


class GovernanceRefusal(Exception):
    def __init__(self, failures):
        super().__init__("; ".join(failures)); self.failures = failures


class Engine:
    def __init__(self, ledger, journal, broker, policy, clock, latest_bar_t, session_end_ns=None):
        self.ledger, self.journal, self.broker, self.policy = ledger, journal, broker, policy
        self.clock, self.latest_bar_t, self.session_end_ns = clock, latest_bar_t, session_end_ns
        self.auths, self.ambiguous, self.orders, self.nf = {}, {}, {}, {}
        self.authority = "SUSPENDED"
        self.entries = []                       # (t_ns) of BUY sends, for R19
        self.session_entries = 0
        self.realized = []                      # (t_ns, pnl) per completed round trip, for R20
        self._round_open_cash = None
        closed = {r["body"]["coid"] for t in ("TERMINAL", "NOT_SENT", "REJECTED", "AMBIGUOUS_RESOLVED")
                  for r in journal.of_type(t)}
        for r in journal.of_type("SEND_INTENT"):              # restart: unresolved intent -> AMBIGUOUS
            c = r["body"]["coid"]
            self.orders[c] = {"state": "INTENT_RECOVERED", "body": r["body"]["request"]}
            if c not in closed:
                self.ambiguous[c] = r["body"]["request"]
        journal.append("ENGINE_START", {"authority": "SUSPENDED", "recovered_ambiguous": sorted(self.ambiguous),
                                        "journal_records": len(journal.records)})

    # ---------------- authority (I1-G05)
    def resume_authority(self):
        """Authoritative reconciliation: no AMBIGUOUS, no open broker order, ledger restored from broker values."""
        f = []
        if self.ledger.halted: f.append("ledger halted: " + self.ledger.halted)
        if self.ambiguous: f.append("unresolved AMBIGUOUS orders: " + ",".join(sorted(self.ambiguous)))
        if self.ledger.open_reservations(): f.append("unreleased reservation")
        opn = self.broker.list_open_orders()
        if opn: f.append(f"broker has {len(opn)} open order(s)")
        if f:
            self.journal.append("AUTHORITY_REFUSED", {"failures": f}); raise GovernanceRefusal(f)
        acct = self.broker.get_account()
        pos = sum((Fraction(x["qty"]) for x in self.broker.get_positions()), Fraction(0))
        prev = self.ledger.resync(acct["cash"], pos, "broker account+positions")
        self.authority = "ACTIVE"
        self.journal.append("AUTHORITY_ACTIVE", {"ledger_before": [S(prev[0]), S(prev[1])],
                                                 "broker": [S(acct["cash"]), S(pos)]})

    def suspend(self, why):
        self.authority = "SUSPENDED"
        self.journal.append("AUTHORITY_SUSPENDED", {"why": why})

    # ---------------- proposal and approval (I1-G04)
    def record_proposal(self, p):
        self.journal.append("PROPOSAL", dict(p.body(), proposal_id=p.proposal_id))
        return p.proposal_id

    def approve(self, p, typed, approver="founder"):
        now = self.clock()
        recorded = {r["body"]["proposal_id"] for r in self.journal.of_type("PROPOSAL")}
        if p.proposal_id not in recorded:
            raise GovernanceRefusal(["proposal not recorded"])
        if typed.strip() != p.approval_token:
            self.journal.append("APPROVAL_REFUSED", {"proposal_id": p.proposal_id, "why": "token mismatch"})
            raise GovernanceRefusal(["approval token does not match proposal"])
        deadline = p.created_ns + self.policy.approval_window_s * NS
        if now > deadline:
            self.journal.append("APPROVAL_REFUSED", {"proposal_id": p.proposal_id, "why": "late"})
            raise GovernanceRefusal(["approval after deadline"])
        if any(a.proposal_id == p.proposal_id for a in self.auths.values()):
            raise GovernanceRefusal(["proposal already has an authorization"])
        auth_id = sha256_hex(jcs_bytes({"p": p.proposal_id, "t": str(now), "who": approver}))
        a = Authorization(auth_id, p.proposal_id, now, deadline, approver)
        self.auths[auth_id] = a
        self.journal.append("AUTHORIZATION", {"proposal_id": p.proposal_id, "auth_id": auth_id, "approved_ns": str(now),
                                              "deadline_ns": str(deadline), "approver": approver})
        return a

    def decline(self, p, approver="founder"):
        self.journal.append("DECLINED", {"proposal_id": p.proposal_id, "approver": approver})

    def _kill(self, a, p, failures):
        a.state = "KILLED"
        self.journal.append("AUTHORIZATION_KILLED", {"auth_id": a.auth_id, "proposal_id": p.proposal_id, "failures": failures})
        raise GovernanceRefusal(failures)

    # ---------------- pre-send (I1-G06 + blocking-call ordering)
    def _broker_state_failures(self):
        f = []
        opn = self.broker.list_open_orders()
        acct = self.broker.get_account()
        pos = sum((Fraction(x["qty"]) for x in self.broker.get_positions()), Fraction(0))
        if opn: f.append("broker has open orders (R11/R16)")
        if Fraction(acct["cash"]) != self.ledger.cash: f.append("broker cash differs from ledger")
        if pos != self.ledger.held_btc: f.append("broker position differs from ledger")
        return f

    def _rule_failures(self, p, a, quote, now):
        pol, led = self.policy, self.ledger
        f = []
        if now > a.deadline_ns: f.append("authorization expired")
        if self.latest_bar_t() != p.bar_t_ns: f.append("decision bar superseded (R21)")
        if not (0 < quote.bid < quote.ask): f.append("quote invalid")
        if quote.t_ns > now or now - quote.t_ns > pol.freshness_s * NS: f.append("quote stale (R4)")
        if quote.bid > 0 and abs(p.L - quote.mid) > pol.band * quote.mid: f.append("limit outside band (R5)")
        if p.q < pol.min_order_size: f.append("q below minimum (R10)")
        if p.q % pol.qty_increment != 0: f.append("q off increment (R10)")
        if p.L % pol.price_increment != 0: f.append("L off increment (R10)")
        if p.side == "BUY":
            if not led.entry_permitted_position(pol.min_order_size):
                f.append(f"not flat before entry ({led.position_state(pol.min_order_size)})")
            if p.R != reservation_for(p.q, p.L, pol): f.append("R does not equal the request-derived reservation")
            if p.R > led.cash_available: f.append("R exceeds cash_available (R6)")
            if p.R > pol.max_buy_reservation: f.append("R exceeds per-BUY cap (R7)")
            if led.held_btc * quote.bid + p.q * p.L > pol.max_btc_notional: f.append("BTC notional cap (R8)")
            if led.cash + led.held_btc * quote.bid < pol.equity_buy_gate: f.append("equity below buy gate (R12)")
            day = [t for t in self.entries if t > now - DAY_NS]
            if len(day) >= pol.max_entries_per_day: f.append("daily entry cap (R19)")
            if self.session_entries >= pol.max_entries_per_session: f.append("session entry cap (R19)")
            if sum((x for t, x in self.realized if t > now - DAY_NS), Fraction(0)) <= -pol.daily_loss_stop:
                f.append("daily loss stop (R20)")
            if self.session_end_ns is not None and now >= self.session_end_ns - pol.entry_cutoff_s * NS:
                f.append("entry cutoff before session end (R17)")
        else:
            if p.q > led.btc_available: f.append("q_exit exceeds btc_available (R9)")
            if led.position_state(pol.min_order_size) != "EXPOSED": f.append("EXIT without sellable exposure (R15)")
        return f

    def execute(self, p, a, quote_source):
        """quote_source: callable returning a freshly fetched Quote (called AFTER the blocking broker reads)."""
        reg = self.auths.get(getattr(a, "auth_id", None))
        if reg is None or reg is not a:
            raise GovernanceRefusal(["authorization not recorded by this engine (I1-G04)"])
        if a.state != "ACTIVE":
            raise GovernanceRefusal([f"authorization {a.state} (single use)"])
        if a.proposal_id != p.proposal_id:
            self._kill(a, p, ["authorization bound to a different proposal"])
        pre = []
        if self.authority != "ACTIVE": pre.append("order authority SUSPENDED (I1-G05)")
        if self.ledger.halted: pre.append("ledger halted: " + self.ledger.halted)
        if self.ambiguous: pre.append("AMBIGUOUS order unresolved (R16)")
        if self.ledger.open_reservations(): pre.append("unreleased reservation (R11)")
        if pre:
            self._kill(a, p, pre)
        f = self._broker_state_failures()                   # blocking broker reads first ...
        quote = quote_source()                              # ... then a fresh quote ...
        now = self.clock()                                  # ... then the clock, after both
        f += self._rule_failures(p, a, quote, now)
        if f:
            self._kill(a, p, f)
        coid = "SL1I-" + a.auth_id[:32]
        side = "buy" if p.side == "BUY" else "sell"
        body = {"symbol": "BTC/USD", "qty": S(p.q), "side": side, "type": "limit", "time_in_force": "ioc",
                "limit_price": S(p.L), "client_order_id": coid}
        if p.side == "BUY":
            R_body = reservation_for(Fraction(body["qty"]), Fraction(body["limit_price"]), self.policy)
            if R_body != p.R:
                self._kill(a, p, ["request-derived reservation differs from proposal R"])
            self.ledger.reserve_buy(coid, Fraction(body["qty"]), Fraction(body["limit_price"]))
        else:
            self.ledger.reserve_exit(coid, Fraction(body["qty"]))
        t_intent = self.clock()
        self.journal.append("SEND_INTENT", {"coid": coid, "proposal_id": p.proposal_id, "auth_id": a.auth_id,
                                            "request_sha256": sha256_hex(jcs_bytes(body)), "request": body,
                                            "t_intent_ns": str(t_intent)})
        a.state = "CONSUMED"
        self.orders[coid] = {"state": "SENDING", "proposal": p, "body": body}
        now2 = self.clock()                                 # final gate, immediately before submit
        late = []
        if now2 > a.deadline_ns: late.append("authorization expired before send")
        if now2 - quote.t_ns > self.policy.freshness_s * NS: late.append("quote stale before send")
        if now2 - t_intent > self.policy.delta_send_s * NS: late.append("delta_send exceeded before send")
        if late:
            return self._not_sent(coid, late)
        if p.side == "BUY":
            self.entries.append(now2); self.session_entries += 1
            self._round_open_cash = self.ledger.cash
        try:
            resp = self.broker.submit_order(body)
        except TransportNotSent as e:
            return self._not_sent(coid, ["transport failure before send: " + str(e)])
        except TransportUncertain as e:
            return self._ambiguous(coid, "transport uncertain: " + str(e))
        kind = classify_submit(resp)
        if kind == "REJECTED":
            self.orders[coid]["state"] = "REJECTED"
            self.journal.append("REJECTED", {"coid": coid, "http": resp["_http"], "message": resp["message"]})
            self.ledger.release(coid, "DEFINITIVE_REJECTION")
            return coid
        if kind == "UNCERTAIN":
            return self._ambiguous(coid, f"uncertain response: {str(resp)[:120]}")
        self.journal.append("ORDER_ACK", {"coid": coid, "status": resp["status"], "venue_id": resp["id"]})
        self.settle(coid)
        return coid

    def _not_sent(self, coid, why):
        self.orders[coid]["state"] = "NOT_SENT"
        self.journal.append("NOT_SENT", {"coid": coid, "why": why})
        self.ledger.release(coid, "NOT_SENT")
        return coid

    def _ambiguous(self, coid, why):
        self.orders[coid]["state"] = "AMBIGUOUS"; self.ambiguous[coid] = self.orders[coid]["body"]
        self.journal.append("AMBIGUOUS", {"coid": coid, "why": why})
        return coid

    # ---------------- AMBIGUOUS resolution (I1-G01)
    def resolve_ambiguous(self, coid):
        """Query by the original COID only. FOUND -> settle. A NOT_FOUND conclusion needs ALL of:
        >= not_found_queries consecutive 404s spanning >= not_found_span_s, the COID absent from the full order
        listing, and broker cash/position unchanged against the ledger. Until then: PENDING (reserved, blocking)."""
        o = self.broker.get_order_by_coid(coid)
        if o.get("_http") == 200:
            self.nf.pop(coid, None)
            self.journal.append("AMBIGUOUS_RESOLVED", {"coid": coid, "finding": "FOUND", "status": o.get("status", "")})
            self.ambiguous.pop(coid)
            self.settle(coid)
            return "FOUND"
        if o.get("_http") != 404:
            self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "uncertain", "http": str(o.get("_http"))})
            return "PENDING"
        now = self.clock()
        hits = self.nf.setdefault(coid, []); hits.append(now)
        self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "404", "count": len(hits)})
        enough = len(hits) >= self.policy.not_found_queries and hits[-1] - hits[0] >= self.policy.not_found_span_s * NS
        if not enough:
            return "PENDING"
        listed = any(x.get("client_order_id") == coid for x in self.broker.list_all_orders())
        state_ok = not self._broker_state_failures()
        if listed or not state_ok:
            self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "contradiction",
                                                    "listed": "yes" if listed else "no", "state_ok": "yes" if state_ok else "no"})
            return "PENDING"
        self.journal.append("AMBIGUOUS_RESOLVED", {"coid": coid, "finding": "NOT_FOUND_CONFIRMED", "queries": len(hits),
                                                   "residual": "remote acceptance race not bounded locally"})
        self.ambiguous.pop(coid); self.orders[coid]["state"] = "NOT_FOUND"
        self.ledger.release(coid, "NOT_FOUND_CONFIRMED")
        return "NOT_FOUND"

    # ---------------- settlement (I1-G02)
    def settle(self, coid):
        o = self.broker.get_order_by_coid(coid)
        if o.get("status") not in TERMINAL:
            self.orders[coid]["state"] = "OPEN"; return "OPEN"
        for fl in self.broker.get_fills():
            if fl["client_order_id"] == coid:
                applied = self.ledger.apply_fill(coid, fl["id"], fl["qty"], fl["price"],
                                                 fee_usd=fl.get("fee_usd", "0"), fee_btc=fl.get("fee_btc", "0"))
                self.journal.append("FILL" if applied else "FILL_DUPLICATE_IGNORED",
                                    {"coid": coid, "fill_id": fl["id"], "qty": fl["qty"], "price": fl["price"]})
        self.ledger.require_cumulative(coid, o["filled_qty"])          # halts on any mismatch; no release
        self.ledger.release(coid, "TERMINAL:" + o["status"])
        filled = Fraction(o["filled_qty"]); q = self.ledger.res[coid]["q"]
        outcome = "FULL" if filled == q else ("PARTIAL" if filled > 0 else "ZERO")
        self.orders[coid].update(state="TERMINAL", status=o["status"], outcome=outcome, filled=filled)
        self.journal.append("TERMINAL", {"coid": coid, "status": o["status"], "outcome": outcome, "filled_qty": S(filled)})
        if self.ledger.res[coid]["side"] == "EXIT" and self.ledger.position_state(self.policy.min_order_size) != "EXPOSED" \
                and self._round_open_cash is not None:
            self.realized.append((self.clock(), self.ledger.cash - self._round_open_cash)); self._round_open_cash = None
        return outcome

    # ---------------- reconciliation and closure
    def reconcile(self):
        f = []
        intents = {r["body"]["coid"]: r["body"]["request"] for r in self.journal.of_type("SEND_INTENT")}
        for coid, st in self.orders.items():                                   # L-1
            if "body" in st and intents.get(coid) != st["body"]:
                f.append(f"L-1 {coid}: request differs from intent")
        f += ["L-2 " + x for x in self._broker_state_failures()]               # L-2
        for o in self.broker.list_all_orders():                                # L-3
            if o.get("client_order_id") not in intents:
                f.append(f"L-3 unmediated broker order {o.get('id')}")
        self.journal.append("RECONCILE", {"ok": "yes" if not f else "no", "failures": f,
                                          "ledger": {k: (S(v) if isinstance(v, Fraction) else str(v))
                                                     for k, v in self.ledger.snapshot().items()}})
        return f

    def closure(self):
        rec = self.reconcile()
        pos = self.ledger.position_state(self.policy.min_order_size)
        clean = not rec and not self.ambiguous and not self.ledger.open_reservations() and not self.ledger.halted
        status = {"position_state": pos, "operationally_closed": "yes" if (clean and pos == "FLAT") else "no",
                  "dust_btc": S(self.ledger.held_btc) if pos == "DUST" else "0",
                  "unresolved_exposure": "yes" if pos == "EXPOSED" else "no",
                  "reconciliation_failures": rec, "ambiguous": sorted(self.ambiguous),
                  "accounting_final": "no", "accounting_pending": "fee posting (end of day) and L-2 fee check"}
        self.journal.append("CLOSURE", status)
        return status
