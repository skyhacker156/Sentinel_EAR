"""CCR-001-I synthetic-only regression suite."""
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import analysis as a
import integrity as check
from test_acquire import fake

H, Q, T, END = a.H, a.Q, a.CONF, a.END
Event = a.Event


class Synthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pool = a.Pool((T, END))

    def test_archive(self):
        acq = check.acq
        span = [(T, T+99*Q)]
        with tempfile.TemporaryDirectory() as tmp, patch.multiple(
                acq, START=T, END=T+100*Q, CONF_FROM=T, CONF_TO=T+99*Q,
                windows=lambda: span):
            for gaps in ([T], [T, T+Q]):
                folder = Path(tmp)/str(len(gaps))
                acq.run(folder, fake(gaps), span, pause=0)
                seal = check.digest((folder/'SEAL.sha256').read_bytes())
                if len(gaps) == 2:
                    with self.assertRaises(check.Stop):
                        check.inspect_archive(folder, seal)
                    continue
                report, prices = check.inspect_archive(folder, seal)
                self.assertEqual((report['coverage_missing'], len(prices)), (1, 99))
                with self.assertRaises(check.Stop):
                    check.inspect_archive(folder, 'wrong')
                next((folder/'raw').iterdir()).write_bytes(b'[]')
                with self.assertRaisesRegex(check.Stop, 'response hash'):
                    check.inspect_archive(folder, seal)

    def test_duplicates_invalid(self):
        row = [T, 1, 3, 2, 3, 1]
        report, prices = check.candles([row, row, [T+Q, 1, 2, 1, 3, 1]])
        self.assertEqual((report['duplicates_identical'], report['invalid'], prices), (1, 1, {T:(2,3)}))
        with self.assertRaises(check.Stop):
            check.candles([row, row[:-1]+[2]])
        for x in (0, -1, np.inf, np.nan, None):
            self.assertFalse(check.valid(row[:-1]+[x]))

    def test_window(self):
        def start(n):
            prices = {a.FIRST-i*H-Q:(1, 2 if i == n+1 else 1) for i in range(1, n+2)}
            prices[a.FIRST-Q] = (1, 10)
            return next(a.signals(prices))
        for n in [648, 720]:
            t, r, sd = start(n)
            self.assertEqual((t,r), (a.FIRST, math.log(10)))
            self.assertAlmostEqual(sd, math.log(2)/math.sqrt(n))
        self.assertEqual(start(647)[2], 0)
        self.assertEqual(next(a.signals({}))[2], 0)

    def test_selection(self):
        stream = [(T+i*H, r, 1.) for i, r in
                  [(-1,3),(0,-3),(23,3),(24,1),(47,1),(48,-1),(72,1),(73,1),(74,2),(75,-3)]]
        events, blocked, _ = a.select(stream)
        self.assertEqual([(int((e.t-T)/H),e.kind) for e in events],
                         [(-1,'E'),(48,'O'),(73,'O'),(75,'E')])
        self.assertIn(T+47*H, blocked)
        self.assertNotIn(T+48*H, blocked)
        self.assertEqual(a.measure({}, events)[0], {})

    def test_missing(self):
        events, _, _ = a.select([(T,3,1),(T+H,3,1),(T+25*H,3,1)])
        p = {T+Q+i*H:(2,9) for i in (0,1,25,49)}
        p[T+Q+49*H] = (4,9)
        m, c = a.measure(p, events)
        self.assertEqual(c['2022 E +1 unmeasured'], 1)
        self.assertEqual(list(m), [events[1]])
        self.assertAlmostEqual(m[events[1]][24*H], 10000*math.log(2))
        self.assertIsNone(m[events[1]][Q])

    def test_placebo(self):
        source = Event(T,'E',-1,1)
        p = {T+i*168*H+Q+j*H:(1+j,1) for i in (1,2,4,7) for j in (0,24)}
        rows = list(a.placebo(p,[source],{T+168*H},(T,END)))
        self.assertEqual([(t,d,w) for t,d,g,w in rows],
                         [(T+336*H,-1,.5),(T+672*H,-1,.5)])
        self.assertLess(rows[0][2], 0)
        self.assertEqual(list(a.placebo({},[source],set(),(T,END))), [])
        rows = [(T,1,2,.5),(T+31*24*H,1,10,.5),(T,1,8,1),(T,-1,-2,1)]
        v = a.balance(self.pool, rows)
        self.assertEqual(v[0], 2.5)
        self.assertEqual(v[1], 2.)  # February absent, January weight remains 0.5
        with self.assertRaises(check.Stop):
            a.describe(a.balance(self.pool, rows[:-1]), 'placebo')

    def test_coverage(self):
        events = [Event(T+i*H,k,1 if i < 20 else -1,1) for k in 'EO' for i in range(120)]
        measured = [e for i,e in enumerate(events) if i%120 < 114]
        a.coverage(events, measured)
        for remove in ([0],[-1],list(range(80,100))):
            with self.assertRaises(a.Stop):
                a.coverage(events, [e for i,e in enumerate(measured)
                                    if e not in [measured[j] for j in remove]])

    def test_bootstrap(self):
        w = self.pool.w
        self.assertEqual(w.shape, (10001,48))
        np.testing.assert_array_equal(w.sum(axis=1), 48)
        np.testing.assert_array_equal(w[1,:10], [1,0,5,2,0,2,1,1,1,2])
        points = [(T,1,1),(T,2,1),(T+59*24*H,4,1)]
        self.assertAlmostEqual(self.pool.mean(points)[1], 23/7)
        series = np.arange(10001,dtype=float)-5000
        series[1:51] = np.nan
        info = a.describe(series,'delta')
        self.assertEqual(info['invalid'],50)
        self.assertAlmostEqual(info['p'], 2*4950/9950)
        self.assertAlmostEqual(info['ci95'][0], -4949+.025*9949)
        series[51] = np.nan
        self.assertEqual(a.describe(series)['ci95'], a.SPARSE)
        with self.assertRaises(a.Stop):
            a.describe(series,'delta')

    def test_labels(self):
        years = {y:dict(n={'E+1':10},delta=dict(mean_bp=2)) for y in range(2022,2026)}
        delta = dict(mean_bp=1,ci95=[.1,2])
        def result():
            return a.decision(delta, years)['label']
        years[2022]['delta']['mean_bp'] = None
        self.assertEqual(result(), 'CONFIRMED')
        for value in (0,-1,None):
            years[2023]['delta']['mean_bp'] = value
            self.assertTrue(result().startswith('REGIME'))
        years[2023].update(n={'E+1':9},delta=dict(mean_bp=2))
        self.assertTrue(result().startswith('REGIME'))
        delta['ci95'] = [-50,50]
        self.assertEqual(result(),'BOUNDED NULL')
        delta['ci95'] = [0,51]
        self.assertEqual(result(),'INCONCLUSIVE')

    def test_holm(self):
        results = {v:{k:dict(p=v) for k in ('E','O','delta')} for v in (.03,.01,None)}
        a.holm(results)
        self.assertEqual([r['delta']['holm_p'] for r in results.values()], [.06,.03,None])

    def test_long(self):
        p = {T+Q+i*24*H:(v,1) for i,v in enumerate([1,2,1])}
        m = {Event(T,'E',-1,1):{24*H:10000*math.log(2)}}
        result = a.economic(self.pool,p,m,(T,END))
        self.assertIsNone(result['L-cont'][60]['net']['mean_bp'])
        for cost in (60,40):
            cell = result['L-rev'][cost]
            self.assertAlmostEqual(cell['net']['mean_bp'],10000*math.log(2)-cost)
            self.assertAlmostEqual(cell['excess']['mean_bp'],10000*math.log(2))
            self.assertEqual(cell['net']['ci95'], a.SPARSE)

    def test_unbalanced_signs(self):
        # Aligned E means +6 and -2, O means +1 and -3.
        sample = [('E',1,4), ('E',1,8), ('E',-1,2), ('O',1,1), ('O',-1,3)]
        m = {Event(T+i*H,k,d,1):{24*H:v} for i,(k,d,v) in enumerate(sample)}
        result = a.stats(self.pool,m)
        self.assertEqual([result[k]['mean_bp'] for k in ('E','O','delta')], [2,-1,3])
        self.assertIsNone(a.stats(self.pool,{e:v for e,v in m.items() if e.d>0})['delta']['mean_bp'])
        with self.assertRaisesRegex(a.Stop,'delta coverage'):
            a.stats(self.pool,m,primary=True)

    def test_placebo_stop(self):
        stream = []
        p = {}
        for i in range(240):
            t = T+i*6*24*H
            stream.extend([(t,3*(-1)**i,1),(t+48*H,(-1)**i,1)])
            for j in (0,48):
                p[t+j*H+Q] = p[t+j*H+Q+24*H] = (1,1)
        # Isolate the decision path with a nonzero placebo for both signs in each month.
        points = [(T+i*6*24*H,d,2,1) for i in range(240) for d in (-1,1)]
        with patch.object(a,'signals',return_value=stream), patch.object(a,'placebo',return_value=points):
            result = a.analyze(p)
        self.assertEqual(result['reason'],'placebo CI excludes zero')
        self.assertNotIn('primary',result)
        self.assertNotIn('part_II',result)

    def test_end_to_end(self):
        # Periodic close impulses. Flat outcome opens give exact zero for every point.
        prices = {}
        for i,t in enumerate(range(a.FIRST-721*H, END+25*H, H)):
            j = i%120
            move = {0:.08, 60:.015}.get(j, 0)
            prices[t-Q] = (1, math.exp(move*(-1 if i//120%2 else 1)))
            prices[t+Q] = (1,1)
            prices[t+2*Q] = (1,1)
        report = a.analyze(prices)
        self.assertEqual(report.get('reason'), None)
        self.assertEqual(report['primary']['decision']['label'],'BOUNDED NULL')
        self.assertEqual(report['primary']['delta']['invalid'],0)
        self.assertEqual(report['part_II']['L-cont'][60]['net']['mean_bp'],-60)
        self.assertEqual(report['replication_descriptive']['statistics']['delta']['mean_bp'],0)
        json.dumps(report, allow_nan=False)


if __name__ == '__main__':
    unittest.main()
