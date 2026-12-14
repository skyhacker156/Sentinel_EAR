"""Synthetic CCR-001-D interface tests. No external calls."""
import hashlib
import math
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import driver as d
from test_acquire import fake, Resp


class Driver(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        if self._testMethodName == "test_full_synthetic_success":
            self.archive = Path(tmp.name)/"periodic"
            self.out = Path(tmp.name)/"derived"
            return
        self.archive = Path(tmp.name)/'fixture'
        self.out = Path(tmp.name)/'derived'
        acq = d.integrity.acq
        t = d.analysis.CONF
        plan = [(t, t+99*900)]
        scope = patch.multiple(acq, START=t, END=t+100*900, CONF_FROM=t,
                               CONF_TO=t+99*900, windows=lambda: plan)
        scope.start()
        self.addCleanup(scope.stop)
        acq.run(self.archive, fake(), plan, pause=0)
        self.seal = hashlib.sha256((self.archive/'SEAL.sha256').read_bytes()).hexdigest()

    def read(self, name):
        return json.loads((self.out/name).read_bytes())

    def verify(self):
        lines = (self.out/'SHA256SUMS.txt').read_text().splitlines()
        actual = {p.name for p in self.out.iterdir()} - {'SHA256SUMS.txt'}
        self.assertEqual({s[66:] for s in lines}, actual)
        for line in lines:
            self.assertEqual(hashlib.sha256((self.out/line[66:]).read_bytes()).hexdigest(), line[:64])
        run = self.read('run.json')
        self.assertEqual((run['python'],run['numpy']), (d.platform.python_version(),d.np.__version__))
        self.assertEqual((run['activation'],run['economic']), ('NONE','HFX-001 STOP'))
        return run

    def test_cli_order_and_raw(self):
        raw = d.analysis.describe(d.np.zeros(10001))
        result = dict(status='COMPLETE', primary=dict(delta=raw),
                      secondary={900:dict(p=None,holm_p=None),3600:dict(p=.5,holm_p=1.)})
        def check(prices):
            self.assertEqual(self.read('integrity.json')['seal'], self.seal)
            self.assertEqual(len(prices), 100)
            return result
        args = ['driver.py','--archive',str(self.archive),'--seal-sha256',self.seal.upper(),
                '--out',str(self.out)]
        with patch.object(sys,'argv',args), patch.object(d.analysis,'analyze',side_effect=check) as call:
            self.assertEqual(d.main(),0)
            call.assert_called_once()
        self.assertEqual(self.verify()['status'],'COMPLETE')
        self.assertEqual(self.read('results.json'),json.loads(json.dumps(result)))
        self.assertEqual(self.read('results.json')['primary']['delta']['p'],2.)
        self.assertEqual([(x['raw'],x['bounded']) for x in self.read('p_display.json')],
                         [(2.,1.),(None,None),(.5,.5)])

    def test_integrity_refusal(self):
        with patch.object(d.analysis,'analyze') as call:
            self.assertEqual(d.execute(self.archive,'0'*64,self.out),2)
            call.assert_not_called()
        self.assertEqual(self.verify()['reason'],'external seal mismatch')
        self.assertFalse((self.out/'results.json').exists())

    def test_no_overwrite_or_nested_output(self):
        self.out.mkdir()
        with patch.object(d.integrity,'inspect_archive') as call:
            with self.assertRaises(FileExistsError):
                d.execute(self.archive,self.seal,self.out)
            with self.assertRaises(ValueError):
                d.execute(self.archive,self.seal,self.archive/'child')
            call.assert_not_called()
        self.assertEqual(list(self.out.iterdir()),[])

    def test_write_failure(self):
        with patch.object(d.os,'fsync',side_effect=OSError), patch.object(d.analysis,'analyze') as call:
            with self.assertRaises(OSError):
                d.execute(self.archive,self.seal,self.out)
            call.assert_not_called()
        self.assertFalse((self.out/'SHA256SUMS.txt').exists())

    def test_exception_no_retry(self):
        with patch.object(d.analysis,'analyze',side_effect=RuntimeError('private')) as call:
            self.assertEqual(d.execute(self.archive,self.seal,self.out),2)
            call.assert_called_once()
        self.assertEqual(self.verify()['reason'],'RuntimeError')
        self.assertEqual(self.read('integrity.json')['coverage_missing'],0)

    def test_full_synthetic_success(self):
        # Extend the existing periodic C2 fixture to every slot in the acquisition plan.
        acq = d.integrity.acq
        a = d.analysis
        plan = acq.windows()
        def synthetic(request, timeout):
            with base(request,timeout) as f:
                rows = json.load(f)
            for row in rows:
                i, offset = divmod(row[0]+a.Q-a.FIRST+721*a.H,a.H)
                move = {0:.08,60:.015}.get(i%120,0) if offset == 0 else 0
                row[1] = .5
                row[4] = math.exp(move*(-1 if i//120%2 else 1))
            return Resp(json.dumps(rows).encode())
        base = fake()
        folder = self.archive.parent/'periodic'
        with self.subTest(slots=318628):
            acq.run(folder,synthetic,plan,pause=0)
            digest = hashlib.sha256((folder/'SEAL.sha256').read_bytes()).hexdigest()
            with patch.object(a,'analyze',wraps=a.analyze) as call:
                self.assertEqual(d.execute(folder,digest,self.out),0)
                call.assert_called_once()
        self.assertEqual(self.verify()['status'],'COMPLETE')
        self.assertEqual(self.read('results.json')['primary']['decision']['label'],'BOUNDED NULL')
        self.assertIn(dict(path='primary/delta/p',raw=2.,bounded=1.),self.read('p_display.json'))

    def test_frozen_analysis_stop(self):
        with patch.object(d.analysis,'analyze',wraps=d.analysis.analyze) as call:
            self.assertEqual(d.execute(self.archive,self.seal,self.out),2)
            call.assert_called_once()
        self.assertEqual(self.verify()['reason'],'E measured <100')
        self.assertEqual(self.read('results.json')['status'],'STOP')
        self.assertEqual(self.read('p_display.json'),[])


if __name__ == '__main__':
    unittest.main()
