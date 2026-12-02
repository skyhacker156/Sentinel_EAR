import os, sys, tempfile, random
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.dont_write_bytecode = True
from sl_pt_001i.lifecycle import Policy, Quote, Engine, NS
from sl_pt_001i.ledger import Ledger
from sl_pt_001i.journal import Journal
from sl_pt_001i.broker import StubBroker

T0 = 1_796_000_000 * NS          # synthetic epoch, aligned to minute grid


class Clock:
    def __init__(self, t=T0 + 10 * NS): self.t = t
    def __call__(self): return self.t
    def sleep(self, s): self.t += int(s * NS)


class Market:
    def __init__(self, clock, bid="50000.00", ask="50010.00"):
        self.clock, self.bid, self.ask, self.bar = clock, F(bid), F(ask), T0
    def quote(self): return Quote(self.bid, self.ask, self.clock() - 2 * NS)
    def bar_t(self): return self.bar
    def sleep(self, s): self.clock.sleep(s)


def make(cash="3000", default="full", policy=None, resume=True, **broker_kw):
    d = tempfile.mkdtemp()
    clk = Clock(); mkt = Market(clk)
    broker = StubBroker(F(cash), default=default, **broker_kw)
    eng = Engine(Ledger(F(0)), Journal(os.path.join(d, "journal.jsonl")), broker, policy or Policy(), clk, mkt.bar_t)
    if resume:
        eng.resume_authority()          # authoritative reconciliation: ledger restored from broker
    return eng, broker, clk, mkt, d


def synth_bars(n, start, p0, drift=0.0, vol=0.0005, vol_units=10.0, seed=1, gap_at=None):
    rnd = random.Random(seed); out = []; p = p0; t = start
    for i in range(n):
        if gap_at is not None and i == gap_at:
            t += 60 * NS
        o = p; p = p * (1 + drift + rnd.gauss(0, vol)); c = p
        h = max(o, c) * (1 + abs(rnd.gauss(0, vol / 3))); l = min(o, c) * (1 - abs(rnd.gauss(0, vol / 3)))
        out.append((t, o, h, l, c, vol_units * (1 + rnd.random())))
        t += 60 * NS
    return out


def bound_domain(account_id, home=None):
    """EAR-0025: a private OFFLINE test authority domain holding a D11 receipt for account_id.
    Returns (home, report_path). The CLI never uses a test domain."""
    from sl_pt_001i import binding as BD
    home = home or tempfile.mkdtemp()
    rp = os.path.join(tempfile.mkdtemp(), "preflight_report.json")
    with open(rp, "w", encoding="utf-8") as f:
        f.write('{"synthetic": "d11 report"}')
    BD.record_d11_receipt(home, rp, account_id)
    return home, rp
