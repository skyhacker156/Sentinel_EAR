"""Typed exposure and position ledger (R4.2i §8.2-8.6, implemented). Exact Fractions only.

- Balances: cash, reserved_usd (exact cents); held_btc, reserved_btc (exact).
- BUY reservation R = ceil_cent(q * L * (1 + f_res)). outstanding_usd = max(0, R - floor_cent(Q_f * L * (1 + f_res)))
  from the CUMULATIVE filled quantity Q_f, never by per-fill decrements.
- Fills are applied once per fill id (idempotent). A cumulative decrease or over-fill is a DISCREPANCY: the ledger
  halts and refuses every further mutation until an explicit, evidence-citing resolution (not implemented: halt only).
- A reservation remainder is released only on a terminal order state confirmed by reconciliation.
- Invariants (§8.6) are checked after every mutation.
"""
from fractions import Fraction
from sl_pt_001.exact import ceil_cent, floor_to

CENT = Fraction(1, 100)


class LedgerDiscrepancy(RuntimeError):
    pass


class LedgerHalted(RuntimeError):
    pass


class Ledger:
    def __init__(self, cash, held_btc=Fraction(0), f_res=Fraction("0.0025")):
        self.cash, self.held_btc, self.f_res = Fraction(cash), Fraction(held_btc), Fraction(f_res)
        self.reserved_usd = Fraction(0)
        self.reserved_btc = Fraction(0)
        self.res = {}            # auth_id -> reservation dict
        self.seen_fills = set()
        self.halted = None
        self.events = []
        self.dust_ack = None     # exact BTC amount the Founder acknowledged as non-tradable dust (I1-G03)
        self._check()

    # ---- views
    @property
    def cash_available(self):
        return self.cash - self.reserved_usd

    @property
    def btc_available(self):
        return self.held_btc - self.reserved_btc

    def open_reservations(self):
        return [a for a, r in self.res.items() if not r["released"]]

    def sellable_qty(self, min_order_size, qty_increment):
        """Largest venue-sellable quantity: available BTC floored to the quantity increment, if >= the minimum."""
        q = floor_to(self.btc_available, Fraction(qty_increment))
        return q if q >= Fraction(min_order_size) else Fraction(0)

    def position_state(self, min_order_size, qty_increment):
        """I2-G04: FLAT iff held == 0 exactly; SELLABLE iff floor(held, increment) >= minimum (any remainder below the
        increment is residual dust inside a sellable position); DUST iff 0 < held and nothing is sellable (below the
        minimum or below one increment). UNRESOLVED exposure (orders, reservations, halt) is assessed by the engine."""
        if self.held_btc == 0:
            return "FLAT"
        return "SELLABLE" if floor_to(self.held_btc, Fraction(qty_increment)) >= Fraction(min_order_size) else "DUST"

    def residual_below_increment(self, qty_increment):
        return self.held_btc - floor_to(self.held_btc, Fraction(qty_increment))

    def entry_permitted_position(self, min_order_size, qty_increment):
        # I4-G03 (and D8, conservative default): new entries only from EXACT flatness. Acknowledged dust is
        # recorded (DUST_ACK) but does not permit an entry.
        return self.position_state(min_order_size, qty_increment) == "FLAT"

    # ---- internals
    def _guard(self):
        if self.halted:
            raise LedgerHalted(self.halted)

    def _halt(self, why):
        self.halted = why
        self.events.append(("HALT", why))
        raise LedgerDiscrepancy(why)

    def _check(self):
        bad = []
        if self.reserved_usd < 0 or self.reserved_btc < 0: bad.append("negative reservation")
        if self.cash < 0: bad.append("negative cash")
        if self.held_btc < 0: bad.append("negative BTC")
        if self.reserved_btc > self.held_btc: bad.append("reserved BTC exceeds held")
        if len(self.open_reservations()) > 1: bad.append("more than one unreleased reservation")
        for a, r in self.res.items():
            if r["Q_f"] < 0 or r["Q_f"] > r["q"]: bad.append(f"{a}: Q_f outside [0, q]")
        if bad:
            self._halt("INVARIANT: " + "; ".join(bad))

    def _outstanding_usd(self, r):
        used = floor_to(r["Q_f"] * r["L"] * (1 + self.f_res), CENT)
        return max(Fraction(0), r["R"] - used)

    # ---- reservations
    def reserve_buy(self, auth_id, q, L):
        self._guard()
        q, L = Fraction(q), Fraction(L)
        R = ceil_cent(q * L * (1 + self.f_res))
        if self.open_reservations():
            raise ValueError("an unreleased reservation exists (R11/R16)")
        if R > self.cash_available:
            raise ValueError("R exceeds cash_available (R6)")
        self.res[auth_id] = {"side": "BUY", "q": q, "L": L, "R": R, "Q_f": Fraction(0), "released": False,
                             "held": R}
        self.reserved_usd += R
        self.events.append(("RESERVE_BUY", auth_id, R))
        self._check()
        return R

    def reserve_exit(self, auth_id, q_exit):
        self._guard()
        q_exit = Fraction(q_exit)
        if self.open_reservations():
            raise ValueError("an unreleased reservation exists (R11/R16)")
        if q_exit <= 0 or q_exit > self.btc_available:
            raise ValueError("q_exit outside (0, btc_available] (R9)")
        self.res[auth_id] = {"side": "EXIT", "q": q_exit, "L": None, "R": None, "Q_f": Fraction(0),
                             "released": False, "held": q_exit}
        self.reserved_btc += q_exit
        self.events.append(("RESERVE_EXIT", auth_id, q_exit))
        self._check()

    # ---- fills
    def apply_fill(self, auth_id, fill_id, q_f, p_f, fee_usd=Fraction(0), fee_btc=Fraction(0)):
        """Apply one venue fill event exactly once. Returns False if the fill id was already applied."""
        self._guard()
        if fill_id in self.seen_fills:
            self.events.append(("FILL_DUPLICATE_IGNORED", auth_id, fill_id))
            return False
        r = self.res.get(auth_id)
        if r is None or r["released"]:
            self._halt(f"fill {fill_id} for unknown or released authorization {auth_id}")
        q_f, p_f, fee_usd, fee_btc = map(Fraction, (q_f, p_f, fee_usd, fee_btc))
        if q_f <= 0 or r["Q_f"] + q_f > r["q"]:
            self._halt(f"fill {fill_id}: quantity {q_f} would exceed ordered {r['q']}")
        self.seen_fills.add(fill_id)
        r["Q_f"] += q_f
        if r["side"] == "BUY":
            self.cash -= q_f * p_f + fee_usd
            self.held_btc += q_f - fee_btc
            new_out = self._outstanding_usd(r)
            self.reserved_usd += new_out - r["held"]; r["held"] = new_out
        else:
            self.held_btc -= q_f + fee_btc
            self.cash += q_f * p_f - fee_usd
            self.reserved_btc -= q_f; r["held"] -= q_f
        self.events.append(("FILL", auth_id, fill_id, q_f, p_f))
        self._check()
        return True

    def require_cumulative(self, auth_id, venue_filled_qty):
        """I1-G02 / U55 / U59: the venue's cumulative filled quantity must EQUAL the locally reconstructed Q_f.
        Lower (decrease) or higher (unreconstructed fills) both halt; no release, no further orders."""
        r = self.res[auth_id]
        v = Fraction(venue_filled_qty)
        if v < r["Q_f"]:
            self._halt(f"{auth_id}: venue cumulative fill decreased ({v} < {r['Q_f']})")
        if v > r["Q_f"]:
            self._halt(f"{auth_id}: venue cumulative fill {v} exceeds reconstructed fills {r['Q_f']}")
        return True

    def acknowledge_dust(self, amount, evidence):
        self._guard()
        a = Fraction(amount)
        if not (0 < a == self.held_btc) or not evidence:
            raise ValueError("dust acknowledgement must equal the exact held amount and cite evidence")
        self.dust_ack = a
        self.events.append(("DUST_ACK", a, evidence))

    def resync(self, cash, held_btc, evidence):
        """I1-G05: authoritative restore from broker state. Allowed only with no unreleased reservation."""
        self._guard()
        if self.open_reservations():
            raise ValueError("cannot resync with an unreleased reservation")
        if not evidence:
            raise ValueError("resync requires broker evidence")
        prev = (self.cash, self.held_btc)
        self.cash, self.held_btc = Fraction(cash), Fraction(held_btc)
        if self.dust_ack is not None and self.dust_ack != self.held_btc:
            self.dust_ack = None
        self.events.append(("RESYNC", prev, (self.cash, self.held_btc), evidence))
        self._check()
        return prev

    # ---- release on confirmed terminal state
    def release(self, auth_id, terminal_evidence):
        self._guard()
        r = self.res[auth_id]
        if r["released"]:
            return
        if not terminal_evidence:
            raise ValueError("release requires terminal evidence")
        if r["side"] == "BUY":
            self.reserved_usd -= r["held"]
        else:
            self.reserved_btc -= r["held"]
        r["held"] = Fraction(0); r["released"] = True
        self.events.append(("RELEASE", auth_id, terminal_evidence))
        self._check()

    def snapshot(self):
        return {"cash": self.cash, "reserved_usd": self.reserved_usd, "held_btc": self.held_btc,
                "reserved_btc": self.reserved_btc, "halted": self.halted}
