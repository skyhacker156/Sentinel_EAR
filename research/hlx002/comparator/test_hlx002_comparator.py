import tempfile
import unittest
from pathlib import Path
from decimal import Decimal as D
from hlx002_comparator import run, grid, reserve

class Clock:
    def __init__(self): self.t = 0
    def now(self): return self.t
    def sleep(self, n): self.t += n

class Approval:
    def __init__(self, clock, delay=0): self.clock, self.delay, self.used = clock, delay, set()
    def request(self, p): self.clock.sleep(self.delay); return p
    def consume(self, token, p, now):
        if token != p or token in self.used: return False
        self.used.add(token); return True

class Venue:
    def __init__(self, clock, path, mode='normal'):
        self.c, self.path, self.mode = clock, path, mode
        self.btc, self.cash, self.sent, self.results = D(0), D(3000), [], {}
    def quote(self): return D(43000), D(43001), self.c.now()
    def balances(self): return self.btc, self.btc, self.cash, False
    def pending(self): return self.mode == 'unknown' and bool(self.sent)
    def submit(self, trip, side, q, p):
        assert '"event": "INTENT"' in self.path.read_text()
        self.sent.append((side, q, p, self.c.now()))
        if self.mode == 'unknown': raise TimeoutError()
        fill = q if self.mode != 'partial' else q / 2
        self.btc += fill if side == 'BUY' else -fill
        self.cash += fill * p * (1 if side == 'SELL' else -1)
        self.results[side] = fill
    def outcome(self, trip, side): return self.results.get(side)

class Tests(unittest.TestCase):
    def setup_run(self, mode='normal', delay=0, nonflat=False):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / 'journal'; c = Clock(); v = Venue(c, p, mode); a = Approval(c, delay)
        if nonflat: v.btc = D('.001')
        return run(v,c,a,p,'trip',0), v,c,a,p
    def test_round_trip(self):
        r,v,c,a,p = self.setup_run(); self.assertEqual(r,'FLAT')
        self.assertEqual([s[0] for s in v.sent],['BUY','SELL'])
        self.assertEqual(v.sent[1][1],v.sent[0][1]); self.assertEqual(v.sent[1][3],135)
        self.assertLessEqual(reserve(v.sent[0][1],v.sent[0][2]),15)
        self.assertEqual(v.sent[0][2],D('43022.5005'))
    def test_sell_above_buy_cap(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / 'journal'; c = Clock(); v = Venue(c, p); a = Approval(c)
        original_quote = v.quote
        v.quote = lambda: (D(70000), D(70001), c.now()) if c.now() >= 120 else original_quote()
        self.assertEqual(run(v,c,a,p,'trip',0), 'FLAT')
        self.assertEqual([s[0] for s in v.sent], ['BUY', 'SELL'])
        self.assertLessEqual(reserve(v.sent[0][1], v.sent[0][2]), D(15))
        self.assertGreater(v.sent[1][1] * v.sent[1][2], D(15))
        self.assertEqual(v.sent[1][1], v.sent[0][1])
        self.assertEqual(v.btc, D(0))

    def test_unknown(self):
        r,v,c,a,p = self.setup_run('unknown'); self.assertEqual(r,'ERROR:UNKNOWN_BUY')
        self.assertEqual(len(v.sent),1); self.assertEqual(c.now(),300)
        self.assertEqual(run(v,c,a,p,'trip',0)[0],'RESTART_NO_SEND'); self.assertEqual(len(v.sent),1)
    def test_partial_below_floor(self):
        r,v,*_ = self.setup_run('partial'); self.assertEqual(r,'SELL_REFUSED'); self.assertEqual(len(v.sent),1)
    def test_expired(self):
        r,v,*_ = self.setup_run(delay=90); self.assertEqual(r,'BUY_REFUSED'); self.assertFalse(v.sent)
    def test_stale(self):
        r,v,*_ = self.setup_run(delay=16); self.assertEqual(r,'BUY_REFUSED'); self.assertFalse(v.sent)
    def test_nonflat(self):
        r,v,*_ = self.setup_run(nonflat=True); self.assertEqual(r,'START_REFUSED'); self.assertFalse(v.sent)
    def test_grid(self):
        self.assertEqual(grid(D('1.0000000001')), D('1.000000001'))
        self.assertEqual(grid(D('1.0000000009'),up=False),D('1'))
        self.assertEqual(reserve(D('.001'),D('10000')),D('10.03'))

if __name__ == '__main__': unittest.main(verbosity=2)
