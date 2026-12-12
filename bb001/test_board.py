"""Offline only. No default transport is invoked."""
import csv
import io
import json
import math
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import board as b


def bars(step=1, volume=3):
    return [[6000-i*60, 1, 200, 100, 100-i*step, volume if i <= 5 else 1]
            for i in range(66)]


class Board(unittest.TestCase):
    def test_metrics(self):
        r = {}
        b.measure(r, bars(), 6000)
        self.assertEqual((r['bars'], r['close'], r['relative_volume']), (65, 99, 3))
        for h in b.HORIZONS:
            self.assertAlmostEqual(r[f'ret{h}_pct'], 100*h/(99-h))
        self.assertAlmostEqual(r['acceleration_pp'], 500/94-500/89)
        self.assertAlmostEqual(r['rv60_pct'], 100*math.sqrt(sum(math.log((i+1)/i)**2 for i in range(39,99))))

    def test_gap_duplicate(self):
        r = {}
        b.measure(r, bars()+[bars()[6], None], 6000)
        self.assertEqual((r['bars'], r['rejected']), (64, 2))
        self.assertIn('ret1_pct', r)
        for key in ('ret5_pct', 'relative_volume', 'rv60_pct'):
            self.assertNotIn(key, r)
        b.measure(r := {}, bars()[2:], 6000)
        self.assertIsNone(r['close'])
        self.assertNotIn('ret1_pct', r)

    def test_ranks(self):
        rows = []
        for symbol, step, volume in [('BTC-USD',1,1), ('X',0,8), ('Y',-1,2)]:
            rows.append(dict(product=symbol))
            b.measure(rows[-1], bars(step, volume), 6000)
        ranks = b.rank(rows)
        self.assertEqual(ranks['quiet_activity'], ['X'])
        self.assertEqual(ranks['decline5'][0], 'Y')
        self.assertAlmostEqual(rows[1]['vs_btc5_pp'], -500/94)
        self.assertEqual(rows[1]['vs_board5_pp'], 0)
        self.assertEqual(b.rank([])['gain5'], [])

    @patch('board.time.sleep')
    @patch('board.time.time', return_value=6010)
    def test_snapshot(self, clock, sleep):
        def fixture(path, timeout, result):
            calls.append(path)
            if len(calls) == 1:
                result.put((429, '3', 'busy', ''))
                return
            data = [dict(id=s, quote_currency=s.split('-')[1], status='offline')
                    for s in ('X-USD','BTC-USD','X-EUR')]
            if 'candles' in path:
                data = bars() if 'BTC' in path else []
            if 'ticker' in path:
                data = dict(bid=99, ask=101 if 'BTC' in path else 98)
            result.put((200, None, json.dumps(data), ''))

        calls = []
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/'run'
            self.assertEqual(b.collect(out, fixture), 2)
            self.assertGreaterEqual(sleep.call_args_list[1].args[0], 3)
            self.assertEqual(calls[2].split('?')[1], calls[3].split('?')[1])
            with (out/'board.csv').open() as f:
                x, btc = csv.DictReader(f)
            self.assertEqual((x['status'], x['spread_bps'], x['close']), ('offline','',''))
            self.assertEqual(float(btc['spread_bps']), 200)
            raw = (out/'raw.jsonl').read_text().splitlines()
            self.assertEqual(len(raw), 6)
            self.assertIn('X-EUR', raw[1])
            self.assertIn('429=1', (out/'summary.txt').read_text())
            self.assertEqual(json.loads((out/'anomalies.json').read_text())['gain5'], ['BTC-USD'])

    def test_limits(self):
        def fake(path, timeout, result):
            result.put((200,None,'bad',''))
        for name, expected in [('MAX_REQUESTS','request_limit'), ('SECONDS','duration_limit'),
                               ('RAW_BYTES','raw_limit')]:
            with patch.object(b, name, 0):
                self.assertEqual(b.Public(io.BytesIO(), fake).get('/products')[2], expected)
        self.assertEqual(b.Public(io.BytesIO(), fake).get('/products')[2], 'invalid_json')


if __name__ == '__main__':
    unittest.main()
