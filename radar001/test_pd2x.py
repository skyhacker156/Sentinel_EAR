"""FD-PD2X. Pure synthetic balance and exit-plan checks. No orders."""
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'harness'))
from sl_pt_001i import reality as r

STEP = F('0.000000001')
BASE = r.Checkpoint(F(3000), F(0), 0, 'fixture')


def profile(symbol):
    return r.alpaca_paper(SimpleNamespace(symbol=symbol, f_res=F('.0025'),
        qty_increment=STEP, price_increment=F('.01'), exit_cost_floor=F('10.03')))


def compare(p, excess, base=BASE, order='a', qty='0.003383', price=3000):
    e = r.expect(base, [r.Fill('fill-'+order, order, 'buy', F(qty), F(price))])
    held = e.btc - e.bought*p.rate - excess
    o = r.Observed(e.usd, held, held, 0, 0, 0, True, 1, 1)
    return r.reconcile(e, o, p, 1, 1), e, o


class PD2X(unittest.TestCase):
    def test_eth_round_down(self):
        p = profile('ETH/USD')
        v, e, o = compare(p, STEP/2)
        self.assertEqual(o.btc, F('.003374542'))
        self.assertEqual(v.status, 'BOUNDED')
        self.assertEqual(r.exit_plan(v, e, o, F(3000), 0, p), r.ExitPlan(o.btc, F(3000)))
        self.assertEqual(p.status, 'UNVERIFIED')
        self.assertEqual(r.record(v, e, o, p)['attribution'], 'UNATTRIBUTED')

    def test_boundary_and_refusal(self):
        p = profile('ETH/USD')
        self.assertEqual(compare(p, STEP)[0].status, 'BOUNDED')
        v, e, o = compare(p, STEP*3/2)
        self.assertEqual(v.status, 'BREACH')
        self.assertIsInstance(r.exit_plan(v, e, o, F(3000), 0, p), r.Refusal)

    def test_once_per_trip(self):
        p = profile('ETH/USD')
        v, e, o = compare(p, STEP)
        self.assertEqual(v.status, 'BOUNDED')
        base = r.Checkpoint(o.usd, o.btc, 1, 'next', v.trip)
        with self.assertRaises(ValueError):
            r.expect(base, e.fills)
        with self.assertRaises(ValueError):
            compare(p, 0, base, 'a', qty='0.001')
        self.assertEqual(compare(p, STEP/2, base, 'b', qty='0.001')[0].status, 'BREACH')

    def test_btc_unchanged(self):
        p = profile('BTC/USD')
        self.assertEqual(p.btc_step, STEP)
        for extra, status in [(STEP, 'BOUNDED'), (STEP*2, 'BREACH')]:
            self.assertEqual(compare(p, extra, qty='.0002', price=55000)[0].status, status)
