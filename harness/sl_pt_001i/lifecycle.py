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
from .broker import StubBroker, TransportUncertain, TransportNotSent, TERMINAL, classify_submit, btc_position, BrokerReadError
from .ledger import LedgerDiscrepancy
import dataclasses, hashlib, datetime as _dt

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
    fill_verify_attempts: int = 6                        # I-4: settle re-reads fills until they equal venue filled_qty
    min_order_size: Fraction = Fraction("0.0001")        # UNVERIFIED
    qty_increment: Fraction = Fraction("0.0001")         # UNVERIFIED
    price_increment: Fraction = Fraction("0.01")         # UNVERIFIED
    f_res: Fraction = Fraction("0.0025")
    symbol: str = "BTC/USD"
    frozen_from: str = "DEFAULT (not frozen from a verified account)"

    def digest(self):
        return sha256_hex(jcs_bytes({k: (S(v) if isinstance(v, Fraction) else str(v))
                                     for k, v in self.__dict__.items()}))


CONSERVATIVE_PROFILE = "OFC-014-B"
PROPOSAL_BID_HEADROOM_BPS = (5, 10, 20)


@dataclass(frozen=True)
class FirstContactPolicy(Policy):
    minimum_profile: str = CONSERVATIVE_PROFILE
    buy_cost_floor: Fraction = Fraction("10.03")
    exit_cost_floor: Fraction = Fraction("10.03")
    adverse_bid_fraction: Fraction = Fraction("0.01")
    cost_basis: str = "submitted limit times quantity (unverified venue assumption)"


@dataclass(frozen=True)
class HeadroomPolicy(FirstContactPolicy):
    proposal_bid_headroom_bps: int = 0

    def __post_init__(self):
        if type(self.proposal_bid_headroom_bps) is not int or self.proposal_bid_headroom_bps not in PROPOSAL_BID_HEADROOM_BPS:
            raise ValueError("unsupported proposal bid headroom")

    def minimum_send_bid(self, proposal_bid):
        return proposal_bid * (1 - Fraction(self.proposal_bid_headroom_bps, 10_000))


def freeze_policy_from_account(account_cash, account_equity, asset, research_capital=Fraction(3000),
                               *, minimum_profile=None, proposal_bid_headroom_bps=None, **overrides):
    """Strike I-3 §5 [PROP]: research reference capital stays $3,000 for research; EXECUTION limits are derived from
    the VERIFIED paper account and frozen before any order:
      R7 = min($150, 5% of equity); R8 = min($300, 10% of equity); R12 gate = 90% of equity at freeze;
      R20 daily stop = min($15, 3% of equity) (EAR-0024 R20 option B, Founder-adopted); increments and minimum from the verified asset metadata."""
    eq = Fraction(account_equity)
    if eq <= 0 or Fraction(account_cash) < 0:
        raise ValueError("verified account equity must be positive")
    for k in ("min_order_size", "min_trade_increment", "price_increment"):
        if Fraction(asset[k]) <= 0:
            raise ValueError(f"asset {k} must be positive")
    kw = dict(reference_capital=Fraction(research_capital), max_buy_reservation=min(Fraction(150), eq * Fraction(5, 100)),
              max_btc_notional=min(Fraction(300), eq * Fraction(10, 100)), equity_buy_gate=eq * Fraction(9, 10),
              daily_loss_stop=min(Fraction(15), eq * Fraction(3, 100)), min_order_size=Fraction(asset["min_order_size"]),
              qty_increment=Fraction(asset["min_trade_increment"]), price_increment=Fraction(asset["price_increment"]),
              frozen_from=f"verified account equity {S(eq)} and asset metadata")
    kw.update(overrides)
    if proposal_bid_headroom_bps is not None:
        if minimum_profile != CONSERVATIVE_PROFILE:
            raise ValueError("proposal bid headroom requires the first-contact profile")
        return HeadroomPolicy(**kw, proposal_bid_headroom_bps=proposal_bid_headroom_bps)
    if minimum_profile == CONSERVATIVE_PROFILE:
        return FirstContactPolicy(**kw)
    if minimum_profile is not None:
        raise ValueError("unknown minimum profile")
    return Policy(**kw)


@dataclass(frozen=True)
class Quote:
    bid: Fraction
    ask: Fraction
    t_ns: int
    symbol: str = "BTC/USD"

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
    observation_digest: str = ""
    metadata_excursion: str = ""

    def body(self):
        return {"mode": self.mode, "side": self.side, "q": S(self.q), "L": S(self.L), "R": S(self.R),
                "reason": self.reason, "bar_t_ns": str(self.bar_t_ns), "created_ns": str(self.created_ns),
                "tif": "ioc", "quote": {"bid": S(self.quote.bid), "ask": S(self.quote.ask), "t_ns": str(self.quote.t_ns)},
                "policy_digest": self.policy_digest, "symbol": self.quote.symbol, "type": "limit",
                **({"observation_digest": self.observation_digest, "metadata_excursion": self.metadata_excursion}
                   if self.observation_digest else {})}

    @property
    def proposal_id(self):
        return sha256_hex(jcs_bytes(self.body()))

    @property
    def approval_token(self):
        return "APPROVE " + self.proposal_id[:12]


def reservation_for(q, L, policy):
    return ceil_cent(Fraction(q) * Fraction(L) * (1 + policy.f_res))


def marketable_limit(quote, side, price_increment):
    """Strike I-4 defect fix (execution-blocking): an IOC limit must be MARKETABLE at the quoted touch to fill.
    The frozen Stage A round_limit rounds BUY down / EXIT up (conservative for its design), which puts the limit
    BELOW the ask (BUY) or ABOVE the bid (EXIT) whenever the touch is off the price grid, so the IOC would never fill.
    Here: BUY = ceil(ask), EXIT = floor(bid), on the price increment. The R5 band and the request-derived reservation
    (computed from this L) still bound the order."""
    inc = Fraction(price_increment)
    return ceil_to(quote.ask, inc) if side == "BUY" else floor_to(quote.bid, inc)


def smallest_exitable_q(policy):
    """BUY fees are charged in BTC (Alpaca docs): held = q(1 - f). The smallest entry whose post-fee holding is
    still >= the venue minimum, on the quantity increment."""
    # EAR-0024 (CX-05): size against the smallest ON-GRID SELLABLE quantity. A minimum off the quantity grid
    # (e.g. min 0.0015, increment 0.001) must still leave floor_to(held) >= min after the BTC fee.
    inc, mn, keep = policy.qty_increment, policy.min_order_size, 1 - policy.f_res
    q = ceil_to(ceil_to(mn, inc) / keep, inc)
    while floor_to(q * keep, inc) < mn:
        q += inc
    return q


def modeled_quantity_floor(policy):
    return getattr(policy, "modeled_quantity_floor", policy.min_order_size)


def modeled_exit_minimum(bid, policy):
    limit = floor_to(bid * (1 - policy.adverse_bid_fraction), policy.price_increment)
    if limit <= 0:
        raise ValueError("stressed EXIT limit must be positive")
    return ceil_to(max(modeled_quantity_floor(policy), policy.exit_cost_floor / limit), policy.qty_increment)


def first_contact_quantity(quote, buy_limit, policy):
    bid = policy.minimum_send_bid(quote.bid) if isinstance(policy, HeadroomPolicy) else quote.bid
    exit_min = modeled_exit_minimum(bid, policy)
    return ceil_to(max(policy.min_order_size, policy.buy_cost_floor / buy_limit,
                       exit_min / (1 - policy.f_res)), policy.qty_increment)


def propose_entry(mode, quote, bar_t_ns, now_ns, cash_available, policy, target_notional=None, reason="E0_ENTRY"):
    if mode not in MODES:
        raise ValueError(mode)
    L = marketable_limit(quote, "BUY", policy.price_increment)
    if mode == "OPERATIONAL_TEST" and target_notional is None:
        q = (first_contact_quantity(quote, L, policy) if isinstance(policy, FirstContactPolicy)
             else smallest_exitable_q(policy))
    else:
        budget = min(policy.max_buy_reservation, Fraction(cash_available),
                     Fraction(target_notional) if target_notional is not None else policy.max_buy_reservation)
        q = floor_to(budget / (L * (1 + policy.f_res)), policy.qty_increment)
    return Proposal(mode, "BUY", q, L, reservation_for(q, L, policy), reason, bar_t_ns, quote, now_ns, policy.digest())


def propose_exit(mode, quote, bar_t_ns, now_ns, btc_available, policy, reason):
    if reason not in EXIT_REASONS:
        raise ValueError(reason)
    L = marketable_limit(quote, "EXIT", policy.price_increment)
    q = floor_to(Fraction(btc_available), policy.qty_increment)
    return Proposal(mode, "EXIT", q, L, Fraction(0), reason, bar_t_ns, quote, now_ns, policy.digest())


def exit_reason(now_ns, entry_ns, avg_entry, bid, session_end_ns, signal, max_hold_s=4 * 3600, soft_stop=Fraction(15, 1000)):
    if now_ns >= session_end_ns - 15 * 60 * NS: return "E1_SESSION_FLATTEN"
    if now_ns - entry_ns >= max_hold_s * NS: return "E2_TIME_STOP"
    if Fraction(bid) <= Fraction(avg_entry) * (1 - soft_stop): return "E3_SOFT_STOP"
    if signal == "EXIT": return "E4_SIGNAL"
    return None


def unique_fills(fills, coid, side):
    """EAR-0025 (CX-05): validated, de-duplicated fill evidence for one order. A fill needs a non-empty id, a positive
    quantity and price, and a side equal to the order's side. Identical repeats of one id count once; two DIFFERENT
    records sharing an id are a conflict. Returns (unique fills, failures, ignored identical repeat ids). Callers
    never sum raw rows."""
    want = {"BUY": "buy", "EXIT": "sell"}.get(side, side)
    seen, out, f, dups = {}, [], [], []
    for fl in fills or []:
        if not isinstance(fl, dict) or fl.get("client_order_id") != coid:
            continue
        fid = fl.get("id")
        try:
            q, px = Fraction(str(fl.get("qty"))), Fraction(str(fl.get("price")))
        except (ValueError, ZeroDivisionError, TypeError):
            f.append(f"fill for {coid}: quantity or price not a decimal"); continue
        if not isinstance(fid, str) or not fid.strip():
            f.append(f"fill for {coid}: missing activity id"); continue
        if q <= 0 or px <= 0:
            f.append(f"fill {fid}: non-positive quantity or price"); continue
        if fl.get("side") not in (None, want):
            f.append(f"fill {fid}: side {fl.get('side')!r} differs from the order's {want!r}"); continue
        key = (q, px, fl.get("side"), str(fl.get("order_id")))
        if fid in seen:
            if seen[fid] != key:
                f.append(f"fill {fid}: conflicting records share one activity id")
            else:
                dups.append(fid)
            continue
        seen[fid] = key
        out.append(fl)
    return out, f, dups


def identity_failures(attested, acct):
    """EAR-0024 (CX-02): the live broker account number must equal the operator's typed attestation. Compared in
    memory only; neither value is journaled, hashed or written. Missing identity fails closed."""
    n = acct.get("account_number") if isinstance(acct, dict) else None
    if not attested or not str(attested).strip():
        return ["operator account attestation required (CX-02)"]
    if not isinstance(n, str) or not n.strip():
        return ["account identity unavailable from the broker (CX-02)"]
    if n.strip().upper() != str(attested).strip().upper():
        return ["broker account does not match the operator-attested account (CX-02)"]
    return []


@dataclass(frozen=True)
class Authorization:
    """Immutable authorization record (I2-G03). Created only by Engine.approve; its state lives in Engine.auth_state
    and only moves ACTIVE -> KILLED or ACTIVE -> CONSUMED (terminal, single use)."""
    auth_id: str
    proposal_id: str
    approved_ns: int
    deadline_ns: int
    approver: str
    policy_digest: str

    def body(self):
        return {"proposal_id": self.proposal_id, "auth_id": self.auth_id, "approved_ns": str(self.approved_ns),
                "deadline_ns": str(self.deadline_ns), "approver": self.approver, "policy_digest": self.policy_digest}


TERMINAL_AUTH = ("KILLED", "CONSUMED")


class GovernanceRefusal(Exception):
    def __init__(self, failures):
        super().__init__("; ".join(failures)); self.failures = failures


class Engine:
    """Single-writer lifecycle engine. Starts SUSPENDED; authority only after resume_authority() (I1-G05).
    Durable state reconstructed from the journal on construction (I2-G02): authorization states, entry counters
    (day and session), realised round-trip results, the open round's starting cash, dust acknowledgement, halts and
    every unresolved intent (AMBIGUOUS)."""

    def __init__(self, ledger, journal, broker, policy, clock, latest_bar_t, session_end_ns=None, attested_account=None,
                 account_verifier=None, recovery=False):
        self.instrument = self._bound_pair(broker, policy)
        if policy.symbol != self.instrument:
            raise GovernanceRefusal(["instrument outside broker scope"])
        self.ledger, self.journal, self.broker, self.policy = ledger, journal, broker, policy
        # EAR-0024 (CX-02): the operator-attested account number, held IN MEMORY ONLY for this invocation; it is
        # never journaled, hashed or written. None = no identity check (offline unit engines only; mode_a requires it).
        self.attested_account = attested_account
        self.recovery = recovery
        self.account_verifier = account_verifier                   # EAR-0025 (CX-02): private HMAC binding check
        self.clock, self.latest_bar_t, self.session_end_ns = clock, latest_bar_t, session_end_ns
        self.auths, self.auth_state, self.ambiguous, self.orders, self.nf = {}, {}, {}, {}, {}
        self.authority = "SUSPENDED"
        self.entries, self.session_entries, self.realized = [], 0, []
        self._round_open_cash, self.foreign_positions = None, []
        self.l3_baseline, self.absence = [], {}
        self.settle_tries = {}
        self._restore()
        for aid in sorted(a for a, st in self.auth_state.items() if st == "ACTIVE"):   # EAR-0024 (CX-04): an unused
            self.auth_state[aid] = "KILLED"                                        # approval never outlives its
            journal.append("AUTHORIZATION_KILLED", {"auth_id": aid, "proposal_id": self.auths[aid].proposal_id,
                                                    "failures": ["unused at the end of a prior invocation (CX-04)"]})
        self.invocation_start = len(journal.records)                    # proposals before this point are not approvable
        journal.append("ENGINE_START", {"authority": "SUSPENDED", "recovered_ambiguous": sorted(self.ambiguous),
                                        "journal_records": len(journal.records), "policy_digest": policy.digest(),
                                        **({"scope": "EXIT_ONLY" if recovery else "ORDINARY"} if isinstance(policy, FirstContactPolicy) else {})})

    # ---------------- durable state (I2-G02)
    def _bound_pair(self, broker, policy):
        return broker.symbol if type(broker) is StubBroker else "BTC/USD"

    def _restore(self):
        J = self.journal.records
        closed = {r["body"]["coid"] for r in J if r["type"] in ("TERMINAL", "NOT_SENT", "REJECTED") or
                  (r["type"] == "AMBIGUOUS_RESOLVED" and str(r["body"].get("finding", "")).startswith("NOT_FOUND"))}
        # I-4 closure review: FOUND (or SETTLING) without TERMINAL is NOT closed: it restores as AMBIGUOUS
        not_sent = {r["body"]["coid"] for r in J if r["type"] == "NOT_SENT"}
        session_mark = max([i for i, r in enumerate(J) if r["type"] == "SESSION_OPEN"], default=-1)
        for i, r in enumerate(J):
            t, b = r["type"], r["body"]
            if t == "AUTHORIZATION":
                a = Authorization(b["auth_id"], b["proposal_id"], int(b["approved_ns"]), int(b["deadline_ns"]),
                                  b["approver"], b["policy_digest"])
                self.auths[a.auth_id] = a; self.auth_state[a.auth_id] = "ACTIVE"
            elif t == "AUTHORIZATION_KILLED":
                self.auth_state[b["auth_id"]] = "KILLED"
            elif t == "SEND_INTENT":
                self.auth_state[b["auth_id"]] = "CONSUMED"
                c = b["coid"]
                self.orders[c] = {"state": "INTENT_RECOVERED", "body": b["request"]}
                if c not in closed:
                    self.ambiguous[c] = b["request"]
                if b["request"]["side"] == "buy" and c not in not_sent:
                    self.entries.append(int(b["t_intent_ns"]))
                    if i > session_mark:
                        self.session_entries += 1
                    self._round_open_cash = Fraction(b["round_open_cash"])
            elif t == "ROUND_CLOSED":
                self.realized.append((int(b["t_ns"]), Fraction(b["pnl"]))); self._round_open_cash = None
            elif t == "SESSION_OPEN":
                self.session_end_ns = int(b["end_ns"]) if b.get("end_ns") else None
            elif t == "LEDGER_HALT":
                self.ledger.halted = b["why"]
        acks = [r["body"] for r in J if r["type"] == "DUST_ACK"]
        self._pending_dust_ack = Fraction(acks[-1]["amount"]) if acks else None

    def open_session(self, end_ns=None):
        self.session_entries = 0; self.session_end_ns = end_ns
        self.journal.append("SESSION_OPEN", {"end_ns": str(end_ns) if end_ns else ""})

    def acknowledge_dust(self, evidence):
        self.ledger.acknowledge_dust(self.ledger.held_btc, evidence)
        self.journal.append("DUST_ACK", {"amount": S(self.ledger.held_btc), "evidence": evidence})

    # ---------------- broker state (I2-G05)
    def _broker_btc(self):
        qty, foreign = btc_position(self.broker.get_positions(), self.instrument)
        self.foreign_positions = foreign
        return qty

    def _broker_state_failures(self):
        f = []
        try:
            pos = self._broker_btc()
            opn = self.broker.list_open_orders()
            acct = self.broker.get_account()
        except ValueError as e:
            return [f"broker position identity: {e}"]
        except BrokerReadError as e:
            return [f"broker read failed: {e}"]
        if opn: f.append("broker has open orders (R11/R16)")
        if type(self.broker) is StubBroker and self.foreign_positions: f.append("foreign position")
        f += self.identity_failures(acct)                                  # EAR-0024 (CX-02): again at pre-send
        if Fraction(acct["cash"]) != self.ledger.cash: f.append("broker cash differs from ledger")
        if pos != self.ledger.held_btc: f.append(f"broker {self.instrument} position differs from ledger")
        return f

    # ---------------- authority (I1-G05)
    def continuity_anchors(self):
        """EAR-0022 (F01): account continuity WITHOUT any account-derived value. The anchors are the Sentinel orders
        this journal knows the venue accepted: COID -> venue order id from ORDER_ACK, and COID -> None for orders
        found only on recovery (FOUND_ON_RECOVERY). An order that was never acknowledged (NOT_SENT, REJECTED) is
        not an anchor. On every resume each anchor must be present in THIS account's order history (same COID and,
        where known, the same venue id); otherwise the journal belongs to another account, or history is not
        visible, and authority is refused. With no anchors yet (first use) continuity is GENESIS: the journal holds
        no venue state that another account could be confused with."""
        anchors = {r["body"]["coid"]: str(r["body"]["venue_id"]) for r in self.journal.of_type("ORDER_ACK")}
        for r in self.journal.of_type("AMBIGUOUS_RESOLVED"):           # EAR-0024 (CX-02/N2): EVERY positive path
            if str(r["body"].get("finding", "")).startswith("FOUND"):   # (same-invocation FOUND and recovery)
                anchors.setdefault(r["body"]["coid"], r["body"].get("venue_id") or None)
        return anchors

    def continuity_failures(self, hist):
        seen = {str(o.get("client_order_id")): str(o.get("id")) for o in hist if isinstance(o, dict)}
        lost = sorted(c for c, v in self.continuity_anchors().items() if c not in seen or (v is not None and seen[c] != v))
        return ([f"account continuity not established: {len(lost)} acknowledged Sentinel order(s) of this journal "
                 "are absent from this account's order history (EAR-0022)"] if lost else [])

    def identity_failures(self, acct):
        """EAR-0024 (CX-02): compare the live account number with the operator's attestation, in memory only."""
        f = [] if self.attested_account is None else identity_failures(self.attested_account, acct)
        return f + (self.account_verifier(acct) if self.account_verifier is not None else [])

    def _matches_venue_order(self, coid, order, venue_id):
        """Require identity, immutable terms and a usable cumulative quantity before trusting a read."""
        req = self.orders[coid]["body"]
        try:
            filled = Fraction(order["filled_qty"])
            return (order.get("_http") == 200 and order.get("client_order_id") == coid
                    and isinstance(venue_id, str) and bool(venue_id) and order.get("id") == venue_id
                    and req["symbol"] == self.instrument
                    and order.get("symbol") in (self.instrument, self.instrument.replace("/", ""))
                    and all(order[k] == req[k] for k in ("side", "type", "time_in_force"))
                    and all(Fraction(order[k]) == Fraction(req[k]) for k in ("qty", "limit_price"))
                    and 0 <= filled <= Fraction(req["qty"])
                    and (order["status"] in TERMINAL | {"new", "accepted", "pending_new", "partially_filled"})
                    and (order["status"] != "filled" or filled == Fraction(req["qty"])))
        except (AttributeError, KeyError, TypeError, ValueError, ZeroDivisionError):
            return False

    def _validated_venue_read(self, coid, order, history=None):
        anchor = self.continuity_anchors().get(coid)
        if anchor is not None:
            return self._matches_venue_order(coid, order, anchor)
        if not isinstance(order, dict) or not self._matches_venue_order(coid, order, order.get("id")):
            return False
        if history is None:
            history = self.broker.list_all_orders()
        if not isinstance(history, list) or len(history) >= getattr(self.broker, "LISTING_LIMIT", 500):
            return False
        rows = [r for r in history if isinstance(r, dict) and r.get("client_order_id") == coid]
        return len(rows) == 1 and self._matches_venue_order(coid, dict(rows[0], _http=200), order["id"])

    def _recover_unresolved(self, history=None):
        """I4-G02: on a new invocation, every unresolved intent restored from the journal is queried by COID. A
        POSITIVE terminal venue report is recorded (its cash/position effect arrives through the broker resync);
        anything else stays AMBIGUOUS and authority is refused (fail-closed). Nothing is released on absence."""
        for c in sorted(self.ambiguous):
            o = self.broker.get_order_by_coid(c)
            if (isinstance(o, dict) and o.get("_http") == 200
                    and isinstance(o.get("status"), str) and o["status"] in TERMINAL):
                if isinstance(self.policy, FirstContactPolicy) and not self._validated_venue_read(c, o, history):
                    self.journal.append("RECOVERY_READ_INCOMPATIBLE", {"coid": c, "reservation": "HELD"})
                    continue
                side = "BUY" if self.ambiguous[c].get("side") == "buy" else "EXIT"
                try:                                                    # EAR-0024 (CX-05): the same fill rule as
                    fl = self.broker.get_fills()                        # settle(): positive, complete evidence
                except BrokerReadError:
                    fl = None
                uniq, bad, _ = unique_fills(fl, c, side) if fl is not None else ([], ["fills unreadable"], [])
                got = sum((Fraction(str(x["qty"])) for x in uniq), Fraction(0))
                if fl is None or bad or got != Fraction(o.get("filled_qty") or "0"):
                    self.journal.append("RECOVERY_FILLS_UNVERIFIED", {"coid": c, "venue_filled_qty": str(o.get("filled_qty")),
                                                                      "fills_read": "failed" if fl is None else "ok",
                                                                      "reconstructed": S(got), "reservation": "HELD"})
                    continue
                self.journal.append("AMBIGUOUS_RESOLVED", {"coid": c, "finding": "FOUND_ON_RECOVERY", "status": o["status"],
                                                           "venue_id": str(o.get("id") or "")})
                self.journal.append("TERMINAL", {"coid": c, "side": side, "status": o["status"], "recovered": "yes",
                                                 "outcome": "RECOVERED", "filled_qty": S(Fraction(o.get("filled_qty") or "0"))})
                if side == "EXIT" and Fraction(o.get("filled_qty") or "0") > 0:
                    self._recovered_exit = True
                self.ambiguous.pop(c)

    def resume_authority(self):
        f = []
        self._recovered_exit = False
        if self.journal.of_type("ACCOUNT_BOUND"):                          # EAR-0022: pre-EAR-0022 journals carry an
            f.append("journal carries a legacy account-derived tag (ACCOUNT_BOUND); it is not used: start a new "
                     "state folder (EAR-0022)")                             # account-derived hash; never resumed
        # EAR-0024 (CX-02): identity and continuity are established BEFORE any recovery query or journal finding
        if not f:
            try:
                f += self.identity_failures(self.broker.get_account())
            except BrokerReadError as e:
                f.append(f"broker read failed: {e}")
        if not f:
            h0 = self.broker.list_all_orders()
            if not isinstance(h0, list) or len(h0) >= getattr(self.broker, "LISTING_LIMIT", 500) or \
                    not all(isinstance(o, dict) for o in h0):
                f.append("order history listing unavailable or truncated (L-3 baseline)")
            else:
                f += self.continuity_failures(h0)
        if f:
            self.journal.append("AUTHORITY_REFUSED", {"failures": f}); raise GovernanceRefusal(f)
        if self.ambiguous and not self.ledger.halted:
            if isinstance(self.policy, FirstContactPolicy) and not self.recovery:
                f.append("unresolved prior intent requires separately authorized recovery")
            else:
                self._recover_unresolved(h0)
        if self.ledger.halted: f.append("ledger halted: " + self.ledger.halted)
        if self.ambiguous: f.append("unresolved AMBIGUOUS orders: " + ",".join(sorted(self.ambiguous)))
        if self.ledger.open_reservations(): f.append("unreleased reservation")
        try:
            opn = self.broker.list_open_orders()
            if opn: f.append(f"broker has {len(opn)} open order(s)")
            pos = self._broker_btc()
            acct = self.broker.get_account()
            hist = self.broker.list_all_orders()
        except ValueError as e:
            f.append(f"broker position identity: {e}"); pos = None
        except BrokerReadError as e:
            f.append(f"broker read failed: {e}"); pos = None
        if not f and (not isinstance(hist, list) or len(hist) >= getattr(self.broker, "LISTING_LIMIT", 500)):
            f.append("order history listing unavailable or truncated (L-3 baseline)")
        intents_all = {r["body"]["coid"] for r in self.journal.of_type("SEND_INTENT")}
        if not f:
            orphans = [o.get("client_order_id") for o in hist if str(o.get("client_order_id", "")).startswith("SL1I-")
                       and not str(o.get("client_order_id", "")).startswith("SL1I-PREFLIGHT")
                       and o.get("client_order_id") not in intents_all]
            if orphans:
                f.append(f"broker holds {len(orphans)} Sentinel order(s) absent from this journal: state from another "
                         "or lost journal (I4-G02); use the account-bound journal")
            f += self.continuity_failures(hist)                           # re-checked after recovery
            f += self.identity_failures(acct)
        if f:
            self.journal.append("AUTHORITY_REFUSED", {"failures": f}); raise GovernanceRefusal(f)
        if isinstance(self.policy, FirstContactPolicy) and pos:
            terms = [r["body"] for r in self.journal.of_type("TERMINAL")]
            attributable = sum((Fraction(t["filled_qty"]) * (1 if t["side"] == "BUY" else -1) for t in terms), Fraction(0))
            if not self.recovery or pos > attributable:
                failure = "existing exposure requires separately authorized, journal-attributable recovery"
                self.journal.append("AUTHORITY_REFUSED", {"failures": [failure]})
                raise GovernanceRefusal([failure])
        anchors = self.continuity_anchors()
        self.journal.append("CONTINUITY", {"status": "ESTABLISHED" if anchors else "GENESIS",
                                           "anchors_verified": len(anchors)})   # counts only: no identifiers
        self.l3_baseline = sorted(str(o.get("id")) for o in hist if o.get("client_order_id") not in intents_all)
        prev = self.ledger.resync(acct["cash"], pos, f"broker account + {self.instrument} position")
        if self._pending_dust_ack is not None and self._pending_dust_ack == self.ledger.held_btc:
            self.ledger.dust_ack = self._pending_dust_ack
        if self._recovered_exit and self._round_open_cash is not None and \
                self.position_state() in ("FLAT", "DUST"):
            pnl = self.ledger.cash - self._round_open_cash                 # broker-authoritative after resync
            self.realized.append((self.clock(), pnl)); self._round_open_cash = None
            self.journal.append("ROUND_CLOSED", {"t_ns": str(self.clock()), "pnl": S(pnl), "recovered": "yes",
                                                 "residual_btc": S(self.ledger.held_btc)})
        self.authority = "ACTIVE"
        recs = self.journal.of_type("RECONCILE")
        if recs:                                                          # Step 9: drift between invocations
            last = recs[-1]["body"]["ledger"]
            dc = Fraction(acct["cash"]) - Fraction(last["cash"]); db = pos - Fraction(last["held_btc"])
            if dc or db:
                self.journal.append("STATE_DRIFT_SINCE_LAST_RECONCILE", {
                    "cash_delta": S(dc), "btc_delta": S(db), "broker_authoritative": "yes",
                    "interpretation": "candidate delayed fee posting or activity outside Sentinel; review before "
                                      "treating accounting as final", "position_state_now": self.position_state()})
                self.journal.append("AUTHORITY_ACTIVE", {"ledger_before": [S(prev[0]), S(prev[1])], "broker": [S(acct["cash"]), S(pos)],
                                                 "foreign_positions": self.foreign_positions,
                                                 "l3_baseline_order_ids": self.l3_baseline,
                                                 "entries_restored": len(self.entries), "session_entries": self.session_entries})

    def suspend(self, why):
        self.authority = "SUSPENDED"; self.journal.append("AUTHORITY_SUSPENDED", {"why": why})

    def exposure_state(self):
        if self.ambiguous or self.ledger.open_reservations() or self.ledger.halted:
            return "UNRESOLVED"
        return self.position_state()

    # ---------------- proposals and authorizations (I1-G04 / I2-G03)
    def record_proposal(self, p):
        self.journal.append("PROPOSAL", dict(p.body(), proposal_id=p.proposal_id))
        return p.proposal_id

    def approve(self, p, typed, approver="founder"):
        now = self.clock()
        if p.proposal_id not in {r["body"]["proposal_id"] for r in self.journal.of_type("PROPOSAL")}:
            raise GovernanceRefusal(["proposal not recorded"])
        if p.proposal_id not in {r["body"]["proposal_id"] for r in self.journal.of_type("PROPOSAL")
                                 if r["seq"] >= self.invocation_start}:            # EAR-0024 (CX-04)
            raise GovernanceRefusal(["proposal was recorded by a prior invocation: propose again"])
        if any(r["body"]["proposal_id"] == p.proposal_id for r in self.journal.of_type("DECLINED")):
            raise GovernanceRefusal(["proposal was declined: a decline is terminal"])      # EAR-0024 (CX-04)
        if p.policy_digest != self.policy.digest():
            raise GovernanceRefusal(["proposal built under a different policy"])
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
        a = Authorization(auth_id, p.proposal_id, now, deadline, approver, self.policy.digest())
        self.journal.append("AUTHORIZATION", a.body())
        self.auths[auth_id] = a; self.auth_state[auth_id] = "ACTIVE"
        return a

    def decline(self, p, approver="founder"):
        self.journal.append("DECLINED", {"proposal_id": p.proposal_id, "approver": approver})

    def _transition(self, auth_id, new):
        cur = self.auth_state.get(auth_id)
        if cur != "ACTIVE" or new not in TERMINAL_AUTH:
            raise GovernanceRefusal([f"illegal authorization transition {cur} -> {new}"])
        self.auth_state[auth_id] = new

    def position_state(self):
        return self.ledger.position_state(self.policy.min_order_size, self.policy.qty_increment)

    def sellable_quantity(self):
        return S(self.ledger.sellable_qty(self.policy.min_order_size, self.policy.qty_increment))

    def exit_candidate(self):
        return self.exposure_state() == "SELLABLE"

    def _p21_offline(self):
        return False

    def _entry_lock_seq(self):                # a filled BUY at or after this record bars another; 0 = ever
        return 0

    def _fee_evidence_failures(self, fills, coid):
        return []

    def _send_metadata(self, proposal, authorization):
        return {}

    def _metadata_failures(self):
        return []

    def _metadata_evidence(self, proposal):
        return {}

    def _send_gate_evidence(self):
        return {}

    def _record_checked_bar(self, bar):
        pass

    def _runtime_minimum(self):
        return self.policy.min_order_size

    def _kill(self, a, p, failures, *, quote=None, checked_ns=None):
        self._transition(a.auth_id, "KILLED")
        evidence = {"auth_id": a.auth_id, "proposal_id": p.proposal_id, "failures": failures, **self._metadata_evidence(p)}
        if quote is not None:
            # Exact rational strings also represent non-terminating synthetic input without rounding.
            evidence["refreshed_quote"] = {"bid": str(quote.bid), "ask": str(quote.ask), "t_ns": str(quote.t_ns)}
            evidence["checked_ns"] = str(checked_ns)
            evidence["max_quote_age_s"] = self.policy.freshness_s
        pol = self.policy
        if isinstance(pol, FirstContactPolicy) and p.side == "BUY" and a.proposal_id == p.proposal_id:
            if isinstance(pol, HeadroomPolicy):
                evidence["minimum_send_bid"] = S(pol.minimum_send_bid(p.quote.bid))
            net = floor_to(p.q * (1 - pol.f_res), pol.qty_increment)
            if net > 0 and net >= modeled_quantity_floor(pol):
                limit = ceil_to(pol.exit_cost_floor / net, pol.price_increment)
                evidence["minimum_bid_for_modeled_exit"] = str(limit / (1 - pol.adverse_bid_fraction))
        self.journal.append("AUTHORIZATION_KILLED", evidence)
        raise GovernanceRefusal(failures)

    def _recorded(self, a):
        recs = [r["body"] for r in self.journal.of_type("AUTHORIZATION") if r["body"].get("auth_id") == getattr(a, "auth_id", None)]
        return len(recs) == 1 and isinstance(a, Authorization) and recs[0] == a.body() and self.auths.get(a.auth_id) == a

    def _rule_failures(self, p, a, quote, now):
        pol, led = self.policy, self.ledger
        f = []
        if now > a.deadline_ns: f.append("authorization expired")
        if p.policy_digest != pol.digest() or a.policy_digest != pol.digest(): f.append("active policy differs from authorized policy")
        try:
            lb = self.latest_bar_t()
        except Exception as e:                                          # V1/V2 failure or data unavailable
            lb = None; f.append(f"decision bar unavailable ({type(e).__name__}: {e})")
        self._record_checked_bar(lb)
        if lb is None or lb != p.bar_t_ns: f.append("decision bar superseded or unavailable (R21)")
        if not (0 < quote.bid < quote.ask): f.append("quote invalid")
        if quote.t_ns > now or now - quote.t_ns > pol.freshness_s * NS: f.append("quote stale (R4)")
        if quote.bid > 0 and abs(p.L - quote.mid) > pol.band * quote.mid: f.append("limit outside band (R5)")
        if p.q < self._runtime_minimum(): f.append("q below minimum (R10)")
        if p.q % pol.qty_increment != 0: f.append("q off increment (R10)")
        if p.L % pol.price_increment != 0: f.append("L off increment (R10)")
        if isinstance(pol, FirstContactPolicy):
            floor = pol.buy_cost_floor if p.side == "BUY" else pol.exit_cost_floor
            if p.q * p.L < floor:
                f.append("below adopted cost-basis floor")
            if p.side == "BUY":
                if isinstance(pol, HeadroomPolicy) and quote.bid < pol.minimum_send_bid(p.quote.bid):
                    f.append("adverse bid movement exceeds adopted proposal-to-send headroom")
                if quote.bid <= 0 or floor_to(quote.bid * (1 - pol.adverse_bid_fraction), pol.price_increment) <= 0:
                    f.append("stressed EXIT limit invalid")
                elif floor_to(p.q * (1 - pol.f_res), pol.qty_increment) < modeled_exit_minimum(quote.bid, pol):
                    f.append("modeled post-fee EXIT below adopted floor")
                if any(r["body"]["side"] == "BUY" and Fraction(r["body"]["filled_qty"]) > 0
                       for r in self.journal.of_type("TERMINAL") if r["seq"] >= self._entry_lock_seq()):
                    f.append("first-contact BUY already filled")
        if p.side == "BUY":
            if self.recovery:
                f.append("recovery scope forbids BUY")
            if not led.entry_permitted_position(pol.min_order_size, pol.qty_increment):
                f.append(f"not flat before entry ({led.position_state(pol.min_order_size, pol.qty_increment)})")
            if p.R != reservation_for(p.q, p.L, pol): f.append("R does not equal the request-derived reservation")
            if p.R > led.cash_available: f.append("R exceeds cash_available (R6)")
            if p.R > pol.max_buy_reservation: f.append("R exceeds per-BUY cap (R7)")
            if led.held_btc * quote.bid + p.q * p.L > pol.max_btc_notional: f.append("BTC notional cap (R8)")
            if led.cash + led.held_btc * quote.bid < pol.equity_buy_gate: f.append("equity below buy gate (R12)")
            if len([t for t in self.entries if t > now - DAY_NS]) >= pol.max_entries_per_day: f.append("daily entry cap (R19)")
            if self.session_entries >= pol.max_entries_per_session: f.append("session entry cap (R19)")
            if sum((x for t, x in self.realized if t > now - DAY_NS), Fraction(0)) <= -pol.daily_loss_stop:
                f.append("daily loss stop (R20)")
            recs = self.journal.of_type("RECONCILE")
            if recs and recs[-1]["body"].get("ok") != "yes": f.append("last reconciliation did not pass (CX-03)")
            if self.session_end_ns is not None and now >= self.session_end_ns - pol.entry_cutoff_s * NS:
                f.append("entry cutoff before session end (R17)")
        else:
            if p.q > led.sellable_qty(self._runtime_minimum(), pol.qty_increment): f.append("q_exit exceeds sellable quantity (R9)")
            if led.position_state(self._runtime_minimum(), pol.qty_increment) != "SELLABLE": f.append("EXIT without sellable exposure (R15)")
        return f

    # ---------------- send
    def execute(self, p, a, quote_source):
        if getattr(self.policy, "schema", None) == "OFC-102-P2.1" and (not p.observation_digest or not self._p21_offline()):
            raise GovernanceRefusal(["P2.1 requires its observation-bound offline path"])
        if not self._recorded(a):
            raise GovernanceRefusal(["authorization not recorded by this engine or altered (I1-G04/I2-G03)"])
        if self.auth_state[a.auth_id] != "ACTIVE":
            raise GovernanceRefusal([f"authorization {self.auth_state[a.auth_id]} (single use)"])
        if a.proposal_id != p.proposal_id:
            self._kill(a, p, ["authorization bound to a different proposal"])
        pre = []
        if self.authority != "ACTIVE": pre.append("order authority SUSPENDED (I1-G05)")
        if self.ledger.halted: pre.append("ledger halted: " + self.ledger.halted)
        if self.ambiguous: pre.append("AMBIGUOUS order unresolved (R16)")
        if self.ledger.open_reservations(): pre.append("unreleased reservation (R11)")
        if pre:
            self._kill(a, p, pre)
        f = self._broker_state_failures()
        try:
            send_metadata = self._send_metadata(p, a)
        except GovernanceRefusal as exc:
            self._kill(a, p, f + exc.failures)
        try:
            quote = quote_source()
        except Exception as e:                                          # Q1-Q5 failure or data unavailable
            self._kill(a, p, f + [f"fresh quote unavailable ({type(e).__name__}: {e})"])
        now = self.clock()
        bound = self._bound_pair(self.broker, self.policy)
        if not (quote.symbol == p.quote.symbol == self.policy.symbol == self.instrument == bound):
            f.append("instrument mismatch before intent")
        f += self._rule_failures(p, a, quote, now)
        f += self._metadata_failures()
        if send_metadata:
            checked = self.clock()
            send_metadata.update(refreshed_quote={"bid": S(quote.bid), "ask": S(quote.ask),
                                                  "t_ns": str(quote.t_ns)}, checked_utc_ns=str(checked))
            send_metadata.update(self._metadata_evidence(p))
            if checked < now or checked > a.deadline_ns: f.append("authorization deadline or clock before intent")
            if not 0 <= checked - quote.t_ns <= self.policy.freshness_s * NS: f.append("quote stale (R4) before intent")
        if f:
            self._kill(a, p, f, quote=quote, checked_ns=now)
        coid = "SL1I-" + a.auth_id[:32]
        side = "buy" if p.side == "BUY" else "sell"
        body = {"symbol": self.instrument, "qty": S(p.q), "side": side, "type": "limit", "time_in_force": "ioc",
                "limit_price": S(p.L), "client_order_id": coid}
        if p.side == "BUY":
            if reservation_for(Fraction(body["qty"]), Fraction(body["limit_price"]), self.policy) != p.R:
                self._kill(a, p, ["request-derived reservation differs from proposal R"], quote=quote, checked_ns=now)
            self.ledger.reserve_buy(coid, Fraction(body["qty"]), Fraction(body["limit_price"]))
        else:
            self.ledger.reserve_exit(coid, Fraction(body["qty"]))
        t_intent = self.clock()
        round_cash = self.ledger.cash if p.side == "BUY" else (self._round_open_cash or self.ledger.cash)
        self.journal.append("SEND_INTENT", {"coid": coid, "proposal_id": p.proposal_id, "auth_id": a.auth_id,
                                            "request_sha256": sha256_hex(jcs_bytes(body)), "request": body,
                                            "t_intent_ns": str(t_intent), "round_open_cash": S(round_cash), **send_metadata})
        self._transition(a.auth_id, "CONSUMED")
        self.orders[coid] = {"state": "SENDING", "proposal": p, "body": body, "t_intent": t_intent}
        now2 = self.clock()
        late = self._metadata_failures()
        if now2 > a.deadline_ns: late.append("authorization expired before send")
        if now2 - quote.t_ns > self.policy.freshness_s * NS: late.append("quote stale before send")
        if now2 - t_intent > self.policy.delta_send_s * NS: late.append("delta_send exceeded before send")
        if late:
            return self._not_sent(coid, late)
        if p.side == "BUY":
            self.entries.append(t_intent); self.session_entries += 1; self._round_open_cash = round_cash
        gate_evidence = None
        def send_gate():                                               # EAR-0024 (CX-01): runs in the transport
            nonlocal gate_evidence
            now3 = self.clock(); g = self._metadata_failures()                                 # after connect, before any request byte
            if now3 < t_intent: g.append("clock moved backwards before send")
            if now3 > a.deadline_ns: g.append("authorization expired at send")
            if now3 - quote.t_ns > self.policy.freshness_s * NS: g.append("quote stale at send")
            if now3 - t_intent > self.policy.delta_send_s * NS: g.append("delta_send exceeded at send")
            sample = self._send_gate_evidence()
            if sample:
                gate_evidence = dict(sample, coid=coid, gate_utc_ns=str(now3), failures=g,
                                     quote_utc_ns=str(quote.t_ns), request_sha256=sha256_hex(jcs_bytes(body)))
            if g:
                self.journal.append("SEND_GATE_REFUSED", {"coid": coid, "why": g})
            return g
        try:
            resp = self.broker.submit_order(body, send_gate=send_gate)
        except TransportNotSent as e:
            if p.side == "BUY":
                self.entries.pop(); self.session_entries -= 1; self._round_open_cash = None
            return self._not_sent(coid, ["transport failure before send: " + str(e)])
        except TransportUncertain as e:
            return self._ambiguous(coid, "transport uncertain: " + str(e))
        finally:
            if gate_evidence is not None:
                self.journal.append("METADATA_TRANSPORT_GATE", gate_evidence)
        kind = classify_submit(resp)
        if kind == "REJECTED":
            self.orders[coid]["state"] = "REJECTED"
            self.journal.append("REJECTED", {"coid": coid, "http": resp["_http"], "code": resp["code"], "message": resp["message"]})
            self.ledger.release(coid, "DEFINITIVE_REJECTION")
            return coid
        if kind == "UNCERTAIN":
            return self._ambiguous(coid, f"uncertain response: {str(resp)[:120]}")
        self.journal.append("ORDER_ACK", {"coid": coid, "status": resp["status"], "venue_id": resp["id"]})
        try:
            self.settle(coid)
        except BrokerReadError:
            if not isinstance(self.policy, FirstContactPolicy):
                raise
            self.orders[coid]["state"] = "OPEN"
            self.journal.append("ACK_READ_PENDING", {"coid": coid})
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

    # ---------------- AMBIGUOUS resolution (I1-G01 / I2-G01 / I-4)
    def resolve_ambiguous(self, coid):
        """FOUND -> settle. Absence NEVER releases by itself (Strike I-4 §3): when ALL of >= not_found_queries
        CONSECUTIVE 404s spanning >= not_found_span_s, absence from a COMPLETE (untruncated) listing since the intent,
        and unchanged broker cash/position hold, the result is ABSENCE_EVIDENCED: recorded, but the order stays
        AMBIGUOUS and its reservation stays held (I4-G01): only a positive venue report resolves it. Otherwise PENDING."""
        o = self.broker.get_order_by_coid(coid)
        if not isinstance(o, dict):
            o = {"_http": None}
        if o.get("_http") == 200 and isinstance(self.policy, FirstContactPolicy):
            try:
                valid = self._validated_venue_read(coid, o)
            except BrokerReadError:
                valid = False
            if not valid:
                self.nf.pop(coid, None)
                self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "incompatible"})
                return "PENDING"
        if o.get("_http") == 200:
            self.nf.pop(coid, None); self.absence.pop(coid, None)
            self.journal.append("AMBIGUOUS_RESOLVED", {"coid": coid, "finding": "FOUND", "status": o.get("status", ""),
                                                       "venue_id": str(o.get("id") or "")})
            self.ambiguous.pop(coid)
            self.settle(coid, verified_read=o if isinstance(self.policy, FirstContactPolicy) else None)
            return "FOUND"
        if o.get("_http") != 404:
            self.nf.pop(coid, None)                                         # consecutive count resets
            self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "uncertain", "http": str(o.get("_http"))})
            return "PENDING"
        now = self.clock()
        hits = self.nf.setdefault(coid, []); hits.append(now)
        self.journal.append("AMBIGUOUS_QUERY", {"coid": coid, "result": "404", "consecutive": len(hits)})
        if len(hits) < self.policy.not_found_queries or hits[-1] - hits[0] < self.policy.not_found_span_s * NS:
            return "PENDING"
        ok, detail = self._absence_evidence(coid, now)
        if not ok:
            self.journal.append("AMBIGUOUS_QUERY", dict(detail, coid=coid, result="inconclusive"))
            return "PENDING"
        self.absence[coid] = {"t_ns": str(now), "queries": len(hits), "listing_rows": detail["listing_rows"]}
        self.journal.append("ABSENCE_EVIDENCED", {"coid": coid, "queries": len(hits), "listing_rows": detail["listing_rows"],
                                                  "reservation": "HELD", "release": "only on positive venue report (FOUND)"})
        return "ABSENCE_EVIDENCED"

    def _absence_evidence(self, coid, now):
        t0 = self.orders.get(coid, {}).get("t_intent", now) - 120 * NS
        after = _dt.datetime.fromtimestamp(t0 // NS, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        limit = getattr(self.broker, "LISTING_LIMIT", 500)
        rows = self.broker.list_all_orders(after_iso=after, limit=limit)
        if not isinstance(rows, list):
            return False, {"listing": "unavailable", "listing_rows": 0}
        truncated = len(rows) >= limit
        listed = any(isinstance(x, dict) and x.get("client_order_id") == coid for x in rows)
        state_ok = not self._broker_state_failures()
        ok = not truncated and not listed and state_ok
        return ok, {"truncated": "yes" if truncated else "no", "listed": "yes" if listed else "no",
                    "state_ok": "yes" if state_ok else "no", "listing_rows": len(rows)}

    def record_incident_disposition(self, coid, disposition):
        """I4-G01: a Founder disposition of an unresolved order is RECORDED, never treated as evidence. Absence
        observations plus human acknowledgement do not establish broker non-acceptance: the reservation stays held,
        the order stays AMBIGUOUS and exposure stays UNRESOLVED (entries blocked) until the venue POSITIVELY reports
        the order (resolve_ambiguous -> FOUND -> terminal settlement)."""
        if coid not in self.ambiguous:
            raise GovernanceRefusal(["order is not unresolved"])
        if not disposition or not str(disposition).strip():
            raise GovernanceRefusal(["a disposition must state something"])
        self.journal.append("INCIDENT_DISPOSITION", {"coid": coid, "disposition": str(disposition),
                                                     "absence_evidence": self.absence.get(coid, {}),
                                                     "reservation": "HELD", "evidence_of_nonacceptance": "NONE"})
        return "HELD"

    # ---------------- settlement (I1-G02)
    def settle(self, coid, *, verified_read=None):
        o = self.broker.get_order_by_coid(coid) if verified_read is None else verified_read
        if isinstance(self.policy, FirstContactPolicy):
            if not self._matches_venue_order(coid, o, self.continuity_anchors().get(coid)):
                self.orders[coid]["state"] = "OPEN"
                self.journal.append("ACK_READ_PENDING", {"coid": coid})
                return "OPEN"
        if o.get("status") not in TERMINAL:
            self.orders[coid]["state"] = "OPEN"; return "OPEN"
        try:
            try:
                fills = self.broker.get_fills()
            except BrokerReadError as e:
                fills = None; self.journal.append("FILLS_READ_FAILED", {"coid": coid, "why": str(e)})
            uniq, bad, dups = unique_fills(fills, coid, self.ledger.res[coid]["side"]) if fills is not None else ([], [], [])
            bad.extend(self._fee_evidence_failures(fills or [], coid))
            for fid in dups:
                if fid in self.ledger.seen_fills or any(x["id"] == fid for x in uniq):
                    self.journal.append("FILL_DUPLICATE_IGNORED", {"coid": coid, "fill_id": fid})
            if bad:                                                     # EAR-0025 (CX-05): invalid or conflicting
                self.orders[coid]["state"] = "FILLS_UNVERIFIED"         # evidence never settles; reservation held
                self.journal.append("FILLS_INVALID", {"coid": coid, "failures": bad, "reservation": "HELD"})
                return "FILLS_UNVERIFIED"
            for fl in uniq:
                if fl.get("client_order_id") == coid:
                    applied = self.ledger.apply_fill(coid, fl["id"], fl["qty"], fl["price"],
                                                     fee_usd=fl.get("fee_usd", "0"), fee_btc=fl.get("fee_btc", "0"))
                    self.journal.append("FILL" if applied else "FILL_DUPLICATE_IGNORED",
                                        {"coid": coid, "fill_id": fl["id"], "qty": fl["qty"], "price": fl["price"],
                                         **({"fee_usd": str(fl.get("fee_usd", "0")),
                                             "fee_btc": str(fl.get("fee_btc", "0"))}
                                            if self._p21_offline() else {})})
            seen = self.ledger.res[coid]["Q_f"]; venue = Fraction(o["filled_qty"])
            if fills is None and self.settle_tries.get(coid, 0) + 1 >= self.policy.fill_verify_attempts:
                self.orders[coid]["state"] = "FILLS_UNVERIFIED"          # EAR-0024 (CX-05): never release on a
                self.journal.append("FILLS_UNVERIFIED", {"coid": coid, "venue_filled_qty": S(venue),   # failed read
                                                         "reconstructed": S(seen), "reservation": "HELD"})
                return "FILLS_UNVERIFIED"
            if (fills is None or seen < venue) and self.settle_tries.get(coid, 0) + 1 < self.policy.fill_verify_attempts:
                n = self.settle_tries[coid] = self.settle_tries.get(coid, 0) + 1
                self.orders[coid]["state"] = "SETTLING"
                self.journal.append("FILLS_PENDING", {"coid": coid, "venue_filled_qty": S(venue), "reconstructed": S(seen),
                                                      "attempt": n, "reservation": "HELD"})
                return "FILLS_PENDING"
            self.ledger.require_cumulative(coid, o["filled_qty"])      # positive verification: exact or halt
        except LedgerDiscrepancy as e:
            self.journal.append("LEDGER_HALT", {"coid": coid, "why": str(e)})       # durable across restart
            raise
        self.ledger.release(coid, "TERMINAL:" + o["status"])
        filled = Fraction(o["filled_qty"]); r = self.ledger.res[coid]
        outcome = "FULL" if filled == r["q"] else ("PARTIAL" if filled > 0 else "ZERO")
        self.orders[coid].update(state="TERMINAL", status=o["status"], outcome=outcome, filled=filled, side=r["side"])
        self.journal.append("TERMINAL", {"coid": coid, "side": r["side"], "status": o["status"], "outcome": outcome,
                                         "filled_qty": S(filled)})
        if r["side"] == "EXIT" and filled > 0 and self._round_open_cash is not None and \
                self.position_state() in ("FLAT", "DUST"):
            pnl = self.ledger.cash - self._round_open_cash
            self.realized.append((self.clock(), pnl)); self._round_open_cash = None
            self.journal.append("ROUND_CLOSED", {"t_ns": str(self.clock()), "pnl": S(pnl),
                                                 "residual_btc": S(self.ledger.held_btc)})
        return outcome

    # ---------------- reconciliation and closure
    def reconcile(self):
        f = []
        intents = {r["body"]["coid"]: r["body"]["request"] for r in self.journal.of_type("SEND_INTENT")}
        for coid, st in self.orders.items():
            if "body" in st and intents.get(coid) != st["body"]:
                f.append(f"L-1 {coid}: request differs from intent")
        f += ["L-2 " + x for x in self._broker_state_failures()]
        rows = self.broker.list_all_orders()
        if not isinstance(rows, list) or not all(isinstance(o, dict) for o in rows):     # EAR-0024 (CX-03)
            f.append("L-3 order history unavailable or invalid: reconciliation cannot pass")
            rows = []
        if isinstance(rows, list) and len(rows) >= getattr(self.broker, "LISTING_LIMIT", 500):
            f.append("L-3 order listing truncated: unmediated-order check incomplete")
        f += self._coverage_failures(rows, intents)                     # EAR-0025 (CX-03): positive coverage
        for o in rows if isinstance(rows, list) else []:
            if o.get("client_order_id") not in intents and str(o.get("id")) not in self.l3_baseline \
                    and not str(o.get("client_order_id", "")).startswith("HIST-"):
                f.append(f"L-3 unmediated broker order {o.get('id')}")
        self.journal.append("RECONCILE", {"ok": "yes" if not f else "no", "failures": f,
                                          "foreign_positions": self.foreign_positions,
                                          "ledger": {k: (S(v) if isinstance(v, Fraction) else str(v))
                                                     for k, v in self.ledger.snapshot().items()}})
        return f

    def _coverage_failures(self, rows, intents):
        """EAR-0025 (CX-03): every accepted or recovered Sentinel order must appear in the listing exactly once, with
        its venue id, and with the instrument, side, quantity and limit of its durable intent; a TERMINAL fill
        quantity must match. A missing row, a duplicate or conflicting row, or differing terms fails L-3."""
        f, by = [], {}
        for o in rows:
            if not isinstance(o, dict) or not isinstance(o.get("id"), str) or not o.get("id"):
                f.append("L-3 listing row without a venue order id"); continue
            by.setdefault(str(o.get("client_order_id")), []).append(o)
        term = {r["body"]["coid"]: r["body"] for r in self.journal.of_type("TERMINAL")}
        for coid, vid in sorted(self.continuity_anchors().items()):
            got = by.get(coid, [])
            if not got:
                f.append(f"L-3 accepted order {coid[-8:]} missing from the venue history"); continue
            if len({str(o.get("id")) for o in got}) > 1 or len(got) > 1:
                f.append(f"L-3 accepted order {coid[-8:]} appears more than once or with conflicting ids"); continue
            o, req = got[0], intents.get(coid) or {}
            if vid is not None and str(o.get("id")) != vid:
                f.append(f"L-3 accepted order {coid[-8:]} carries a different venue id")
            try:
                same = (str(o.get("symbol", "")).replace("/", "") == str(req.get("symbol", "")).replace("/", "")
                        and o.get("side") == req.get("side") and Fraction(str(o.get("qty"))) == Fraction(str(req.get("qty")))
                        and Fraction(str(o.get("limit_price"))) == Fraction(str(req.get("limit_price"))))
            except (ValueError, ZeroDivisionError, TypeError):
                same = False
            if not same:
                f.append(f"L-3 accepted order {coid[-8:]}: venue terms differ from the durable intent")
            t = term.get(coid)
            if t is not None:
                try:
                    if Fraction(str(o.get("filled_qty"))) != Fraction(str(t.get("filled_qty"))):
                        f.append(f"L-3 accepted order {coid[-8:]}: filled quantity differs from the settled record")
                except (ValueError, ZeroDivisionError, TypeError):
                    f.append(f"L-3 accepted order {coid[-8:]}: filled quantity unreadable")
        return f

    def closure(self):
        rec = self.reconcile()
        return self._record_closure(rec, self.exposure_state(), self.position_state(), self.sellable_quantity())

    def _record_closure(self, rec, st, position, sellable):
        pol = self.policy
        term = [r["body"] for r in self.journal.of_type("TERMINAL")]
        fb = sum((Fraction(t["filled_qty"]) for t in term if t["side"] == "BUY"), Fraction(0))
        fe = sum((Fraction(t["filled_qty"]) for t in term if t["side"] == "EXIT"), Fraction(0))
        econ = {"FLAT": "EXACT_FLAT", "DUST": "RESIDUAL_DUST_NOT_ECONOMICALLY_CLOSED",
                "SELLABLE": "OPEN_EXPOSURE", "UNRESOLVED": "UNRESOLVED_EXPOSURE"}[st]
        status = {"exposure_state": st, "position_state": position,
                  "positive_entry_fill": "yes" if fb > 0 else "no", "positive_exit_fill": "yes" if fe > 0 else "no",
                  "filled_entry_btc": S(fb), "filled_exit_btc": S(fe),
                  "execution_sequence": ("COMPLETED_EXACT_FLAT" if fb > 0 and fe > 0 and st == "FLAT" else
                                         "COMPLETED_WITH_RESIDUAL_DUST" if fb > 0 and fe > 0 and st == "DUST" else
                                         "NO_ENTRY" if fb == 0 and st == "FLAT" else "INCOMPLETE"),
                  "economic_closure": econ, "entries_permitted": "yes" if (st == "FLAT" and not rec) else "no",
                  "operationally_closed": "yes" if (not rec and st == "FLAT") else "no",
                  "dust_btc": S(self.ledger.held_btc) if st == "DUST" else "0",
                  "residual_below_increment": S(self.ledger.residual_below_increment(pol.qty_increment)),
                  "sellable_btc": sellable,
                  "unresolved_exposure": "yes" if st in ("SELLABLE", "UNRESOLVED") else "no",
                  "reconciliation_failures": rec, "ambiguous": sorted(self.ambiguous),
                  "accounting_final": "no", "accounting_pending": "fee posting (end of day) and L-2 fee check"}
        if isinstance(pol, FirstContactPolicy):
            if fb > 0:
                status["entries_permitted"] = "no"
            if st == "DUST":
                status["unresolved_exposure"] = "yes"
        self.journal.append("CLOSURE", status)
        return status
