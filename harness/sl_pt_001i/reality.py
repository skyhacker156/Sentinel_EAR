"""BD-002 Financial Reality Kernel (BD-001 Rev 2, FD-BEDROCK-2R). Pure: no I/O, clock, journal writes, approval or policy adoption.

Expected (inferred: a checkpoint plus journaled fills), Observed (a venue reading), Verdict (the two reconciled) and ExitPlan (executable,
sized only from an observation) are distinct types. Differences are expected minus observed and always UNATTRIBUTED, never a fee.
BD-002C: an order's allowance is spent once. A BOUNDED verdict spends it at once. After EXACT the same order may still show a delayed
deduction, until the next SEND_INTENT; that durable record ends the entitlement, so no order can excuse another's difference.
"""
import re
from dataclasses import dataclass, replace
from fractions import Fraction

from sl_pt_001.exact import floor_to, to_decimal_string as S
ZERO = Fraction(0)
DECIMAL = re.compile(r"-?[0-9]+(\.[0-9]+)?")
TRADED = ("SEND_INTENT", "ORDER_ACK", "FILL", "TERMINAL", "LEDGER_HALT", "AMBIGUOUS")

@dataclass(frozen=True)
class VenueProfile:               # usd/btc_step: precision at which balances are REPORTED; rate: bound on a shortfall, not a fee
    usd_step: Fraction; btc_step: Fraction; rate: Fraction
    qty_step: Fraction; price_step: Fraction; min_qty: Fraction; min_notional: Fraction     # order grid and minimums
    status: str = "UNVERIFIED"

@dataclass(frozen=True)
class Trip:                       # totals since the last start from flat; usd and btc are unattributed NET differences
    usd: Fraction = ZERO; btc: Fraction = ZERO; bought: Fraction = ZERO; sold_gross: Fraction = ZERO
    orders: frozenset = frozenset(); fills: frozenset = frozenset()

@dataclass(frozen=True)
class Checkpoint:                 # a reconciled observation; identity = journal sequence and record hash
    usd: Fraction; btc: Fraction; seq: int; record_hash: str; trip: Trip = Trip()

@dataclass(frozen=True)
class Fill:
    fill_id: str; order_id: str; side: str; qty: Fraction; price: Fraction

@dataclass(frozen=True)
class Expected:
    usd: Fraction; btc: Fraction; base: Checkpoint; fills: tuple; bought: Fraction; sold_gross: Fraction

@dataclass(frozen=True)
class Observed:
    usd: Fraction; btc: Fraction; btc_available: Fraction; other_positions: int; open_orders: int
    unsettled: int; stable: bool; first_ns: int; last_ns: int

@dataclass(frozen=True)
class Refusal:
    reasons: tuple

@dataclass(frozen=True)
class Verdict:                    # status: UNKNOWN, EXACT, BOUNDED or BREACH, evaluated in that order
    status: str; reasons: tuple = (); usd: Fraction = None; btc: Fraction = None; trip: Trip = None

@dataclass(frozen=True)
class ExitPlan:
    qty: Fraction; limit: Fraction

def alpaca_paper(pol):            # PD-1/PD-2 hypothesis: balances reported to $0.01 and 1e-9 BTC. The engine keeps its live quantity minimum
    return VenueProfile(Fraction(1, 100), Fraction(1, 10**9) if pol.symbol=="BTC/USD" else ZERO, pol.f_res, pol.qty_increment, pol.price_increment, ZERO, pol.exit_cost_floor)

def decimal(v):
    if not isinstance(v, str) or not DECIMAL.fullmatch(v):
        raise ValueError("missing or not an exact decimal string")
    return Fraction(v)

def expect(base, fills):
    usd, btc, bought, gross, seen = base.usd, base.btc, ZERO, ZERO, set(base.trip.fills)
    for f in fills:
        if not (isinstance(f, Fill) and type(f.qty) is type(f.price) is Fraction and f.side in ("buy", "sell") and f.qty > 0 < f.price):
            raise ValueError("fill is not exact")
        if f.fill_id in seen or f.order_id in base.trip.orders:
            raise ValueError("repeated fill or already consumed order")
        seen.add(f.fill_id)
        k = 1 if f.side == "buy" else -1
        usd, btc = usd - k * f.qty * f.price, btc + k * f.qty
        bought, gross = bought + (f.qty if k > 0 else 0), gross + (f.qty * f.price if k < 0 else 0)
    return Expected(usd, btc, base, tuple(fills), bought, gross)

def spend(trip, e, usd, btc):
    """Trip totals once a window's orders and fills are consumed."""
    return Trip(trip.usd + usd, trip.btc + btc, trip.bought + e.bought, trip.sold_gross + e.sold_gross,
                trip.orders | {f.order_id for f in e.fills}, trip.fills | {f.fill_id for f in e.fills})

def from_journal(records):
    """Expected, from one invocation's records: its baseline, or its last accepted checkpoint, and the fills since."""
    base, fills, sides, status = None, [], {}, None
    for r in records:
        b = r["body"]
        if r["type"] == "P21_BASELINE":
            base, fills = Checkpoint(Fraction(b["cash"]), Fraction(b["btc"]), r["seq"], r["hash"]), []
        elif r["type"] == "REALITY_CHECKPOINT" and b["status"] == "BOUNDED":
            t = b["trip"]
            trip = Trip(*(Fraction(t[k]) for k in ("usd", "btc", "bought", "sold_gross")), frozenset(t["orders"]), frozenset(t["fills"]))
            base, fills = Checkpoint(Fraction(b["observed"]["usd"]), Fraction(b["observed"]["btc"]), r["seq"], r["hash"], trip), []
        elif r["type"] == "REALITY_CHECKPOINT":
            status = b["status"]
        elif r["type"] == "SEND_INTENT":
            if fills:
                if status != "EXACT":
                    raise ValueError("an order was sent before the previous one was reconciled")
                e = expect(base, fills)
                base, fills = Checkpoint(e.usd, e.btc, r["seq"], r["hash"], spend(base.trip, e, ZERO, ZERO)), []
            sides[b["coid"]] = b["request"]["side"]
        elif r["type"] == "FILL":
            status = None
            fills.append(Fill(str(b["fill_id"]), b["coid"], sides.get(b["coid"]), Fraction(b["qty"]), Fraction(b["price"])))
    if base is None:
        raise ValueError("no baseline")
    return expect(base, fills)

def observe(first, again, unsettled, first_ns, last_ns, *, symbol="BTC/USD", asset_id=""):     # parses two (account, positions, open orders) readings
    def one(account, positions, orders):
        mine = [x for x in positions if x["symbol"] in (symbol, symbol.replace("/", ""))]
        if len(mine) > 1 or any((asset_id and x.get("asset_id") != asset_id) or x["asset_class"] != "crypto" or x["side"] != "long" for x in mine):
            raise ValueError("selected position not one long crypto row")
        btc, available = (decimal(mine[0]["qty"]), decimal(mine[0]["qty_available"])) if mine else (ZERO, ZERO)
        return decimal(account["cash"]), btc, available, len(positions) - len(mine), len(orders)
    try:
        a, b = one(*first), one(*again)
    except (ValueError, KeyError, TypeError, AttributeError) as e:
        return Refusal((f"broker position identity: observation unusable ({type(e).__name__}: {e})",))
    return Observed(*b, unsettled, a == b, first_ns, last_ns)

def unusable(o, now_ns, max_age_ns):
    return getattr(o, "reasons", ("no observation",)) if not isinstance(o, Observed) else tuple(why for bad, why in (
        (not o.stable, "broker readings differ"), (o.unsettled, "an order is not final"), (o.open_orders, "broker has open orders (R11/R16)"),
        (o.other_positions, "other positions held"), (o.btc_available != o.btc, "BTC is not all available"), (o.btc < 0, "negative BTC"),
        (not o.first_ns <= o.last_ns <= now_ns <= o.first_ns + max_age_ns, "observation stale or clock moved backwards")) if bad)

def reconcile(e, o, p, now_ns, max_age_ns):
    bad = unusable(o, now_ns, max_age_ns)
    if bad or not isinstance(e, Expected):                    # first: agreement on bad data is never EXACT
        return Verdict("UNKNOWN", bad or ("no expectation",))
    du, db, t = e.usd - o.usd, e.btc - o.btc, e.base.trip
    if du == db == 0:
        return Verdict("EXACT", (), du, db, t)
    t = spend(t, e, du, db)

    def within(usd, btc, bought, gross, cents):
        return (0 <= btc <= (p.rate * bought + p.btc_step if bought else 0)
                and -cents * p.usd_step < usd < p.rate * gross + cents * p.usd_step)
    if e.fills and within(du, db, e.bought, e.sold_gross, 1) and within(t.usd, t.btc, t.bought, t.sold_gross, 2):
        return Verdict("BOUNDED", (), du, db, t)
    why = (("broker cash differs from ledger",) if du else ()) + (("broker BTC/USD position differs from ledger",) if db else ())
    return Verdict("BREACH", why + ("difference is outside the adopted bound",), du, db, t)

def delayed(v, e, o, records, p, now_ns, max_age_ns):
    """MVA-001 D2: a BREACH wholly explained by balances still at their pre-fill values, first seen since the last FILL. No tolerance
    is added: every balance that HAS moved must reconcile by the existing rule, and any other value is a conflict, not a delay."""
    last = next((r for r in reversed(records) if r["type"] in ("FILL", "REALITY_CHECKPOINT") and r["body"].get("status") != "UNKNOWN"), None)
    if v.status != "BREACH" or not e.fills or last is None or last["type"] != "FILL":
        return False
    usd, btc = (e.usd if o.usd == e.base.usd else o.usd), (e.btc if o.btc == e.base.btc else o.btc)
    return reconcile(e, replace(o, usd=usd, btc=btc, btc_available=btc), p, now_ns, max_age_ns).status in ("EXACT", "BOUNDED")

def undisposed_breach(records):   # MVA-001 D3: only a founder-released TRIP_DISPOSITION record clears earlier history; agreement never does
    since = max((i for i, r in enumerate(records) if r["type"] == "TRIP_DISPOSITION"), default=0)
    return any(r["type"] == "REALITY_CHECKPOINT" and r["body"]["status"] == "BREACH" for r in records[since:])

def exit_plan(v, e, o, bid, headroom_bps, p):
    if not (isinstance(v, Verdict) and isinstance(e, Expected) and isinstance(o, Observed)) or v.status not in ("EXACT", "BOUNDED"):
        return Refusal(("state is not reconciled",))
    qty = floor_to(o.btc_available, p.qty_step)
    limit = floor_to(bid * (1 - Fraction(headroom_bps, 10000)), p.price_step)
    if not 0 < qty <= e.btc or qty < p.min_qty or qty * limit < p.min_notional:
        return Refusal(("settled position below live EXIT floor or above journal ownership",))
    return ExitPlan(qty, limit)

def record(v, e, o, p):
    """The one journal record of a comparison. Accepting a BOUNDED verdict and consuming its orders is this single append."""
    def show(x, *keys):
        return {k: sorted(y) if isinstance(y, frozenset) else y if isinstance(y, (str, int)) else S(y)
                for k in keys for y in (getattr(x, k, None),) if y is not None}
    return {"status": v.status, "reasons": list(v.reasons), "attribution": "UNATTRIBUTED", "expected": show(e, "usd", "btc"),
            "observed": dict(show(o, "usd", "btc"), read_ns=[str(getattr(o, k, "")) for k in ("first_ns", "last_ns")]),
            "difference": show(v, "usd", "btc"), "trip": show(v.trip, *vars(Trip())), "profile": show(p, *vars(p)),
            "base": show(getattr(e, "base", None), "seq", "record_hash")}

def restart_failures(records, o, now_ns, max_age_ns):
    """Fail-closed: a usable observation equal to the last reconciliation, which passed and has no trading after it."""
    bad, last = unusable(o, now_ns, max_age_ns), max((i for i, r in enumerate(records) if r["type"] == "RECONCILE"), default=None)
    if undisposed_breach(records):
        bad += ("an undisposed BREACH is on record",)         # BD-002C: agreeing again is not a disposition
    if bad or last is None:
        return bad
    b = records[last]["body"]
    same = b["ok"] == "yes" and (Fraction(b["ledger"]["cash"]), Fraction(b["ledger"]["held_btc"])) == (o.usd, o.btc)
    same = same and not any(r["type"] in TRADED for r in records[last:])
    return () if same else ("broker state differs from the last passed reconciliation",)
