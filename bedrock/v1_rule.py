"""TEST SUPPORT ONLY: the 760790b reconciliation rule, kept so that RT04's historical refusal stays reproducible. Production never imports it."""
from fractions import Fraction

from sl_pt_001i.lifecycle import S


def v1_rule(self):
    pos, opn, acct = self._broker_btc(), self.broker.list_open_orders(), self.broker.get_account()
    f = ["broker has open orders (R11/R16)"] if opn else []
    cash = Fraction(acct["cash"])
    if f or (cash, pos) == (self.ledger.cash, self.ledger.held_btc):
        return f
    mismatch = (["broker cash differs from ledger"] if cash != self.ledger.cash else []) + \
        (["broker BTC/USD position differs from ledger"] if pos != self.ledger.held_btc else [])
    if self.attempt_seq is None or self.ledger.open_reservations() or self.ledger.halted:
        return mismatch
    R = self.journal.records[self.attempt_seq:]
    sides = {r["body"]["coid"]: r["body"]["request"]["side"] for r in R if r["type"] == "SEND_INTENT"}
    credited = {"btc": Fraction(0), "usd": Fraction(0)}
    for r in R:
        if r["type"] == "FILL":
            q, px, buy = Fraction(r["body"]["qty"]), Fraction(r["body"]["price"]), sides[r["body"]["coid"]] == "buy"
            credited["btc" if buy else "usd"] += q if buy else q * px
    pending = {k: sum((Fraction(r["body"][k]) for r in R if r["type"] == "OP_FEE_PENDING"), Fraction(0)) for k in ("btc", "usd")}
    d = {"btc": self.ledger.held_btc - pos, "usd": self.ledger.cash - cash}
    if not all(0 <= d[k] <= self.policy.f_res * credited[k] - pending[k] for k in d):
        return mismatch + ["venue shortfall not attributable within the documented fee rule and f_res bound"]
    self.ledger.resync(cash, pos, "V1")
    self.journal.append("OP_FEE_PENDING", {"btc": S(d["btc"]), "usd": S(d["usd"])})
    return []
