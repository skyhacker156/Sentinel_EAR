import asyncio
import csv
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from bb002 import stream as s


class Stream(unittest.TestCase):
    def setUp(self):
        self.rows = s.universe([dict(id=x, status=status, quote_currency=x.split('-')[1])
                                for x,status in [('A-USD','online'), ('B-USD','offline'), ('A-EUR','online')]])
        self.p = self.rows['A-USD']
        s.dispatch(self.rows, dict(type='subscriptions', channels=[
            dict(name=k, product_ids=['A-USD']) for k in ('matches','heartbeat')]), 0)

    def hb(self, t, i):
        self.p.accept(dict(type='heartbeat', time=s.utc(t), last_trade_id=i), t)

    def trade(self, t, i, price=10, kind='match'):
        self.p.accept(dict(type=kind, time=s.utc(t), trade_id=i, price=price, size='0.5'), t)

    def read(self, t):
        return self.p.read('A-USD', t)

    def test_silence(self):
        self.assertEqual(self.read(0)['state'], 'unknown')
        self.hb(1,10)
        self.assertIsNone(self.read(1)['trades'])
        self.trade(0,10,kind='last_match')
        self.hb(2,10)
        r = self.read(2)
        self.assertEqual((r['state'],r['trades'],r['move_pct']), ('inactive',0,None))
        self.assertEqual(self.read(9)['reason'],'stale_or_clock')
        self.hb(10,10)
        self.assertIsNone(self.read(10)['base_volume'])

    def test_boundaries(self):
        self.hb(1,10)
        self.trade(2,11)
        self.hb(3,11)
        self.trade(4,12,11)
        self.assertIsNone(self.read(4)['move_pct'])
        self.hb(5,12)
        r = self.read(5)
        self.assertEqual((r['trades'],r['base_volume']), (1,.5))
        self.assertAlmostEqual(r['move_pct'],10)
        self.hb(6,12)
        self.assertIsNone(self.read(6)['last_observed_price'])

    def test_gaps(self):
        self.hb(1,10)
        self.hb(2,12)
        r = self.read(2)
        self.assertEqual((r['state'], r['trades']), ('active_partial',None))
        self.trade(3,13)
        self.trade(3,13)
        self.hb(4,13)
        self.assertIsNone(self.read(4)['base_volume'])
        self.hb(5,13)
        self.assertEqual(self.read(5)['state'],'inactive')
        self.trade(6,14,'NaN')
        self.hb(7,14)
        self.assertIsNone(self.read(7)['trades'])

    def test_unconfirmed(self):
        s.dispatch(self.rows, dict(type='subscriptions',channels=[]), 1)
        self.hb(1,1)
        self.hb(2,1)
        self.assertEqual(self.read(2)['reason'], 'unconfirmed')
        with self.assertRaises(ValueError):
            s.dispatch(self.rows,dict(type='error'), 2)

    def test_inventory_and_limits(self):
        class Socket:
            async def send(self, body):
                self.ids = json.loads(body)['product_ids']

            async def recv(self):
                return '{"type":"last_match"}'

        ws = Socket()
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            s.publish(out, self.rows, 1)
            with (out/'board.csv').open() as f:
                self.assertEqual([r['product'] for r in csv.DictReader(f)], ['A-USD','B-USD'])
            for key, value, reason in [('MAX_FRAMES',1,'frame_limit'),('MAX_BYTES',1,'storage_limit'),
                                       ('SECONDS',0,'duration')]:
                with patch.object(s,key,value):
                    raw = io.BytesIO()
                    self.assertEqual(asyncio.run(s.watch(ws,out,self.rows,raw,0)),reason)
                    self.assertEqual(ws.ids,['A-USD'])
                    if key=='MAX_BYTES':
                        self.assertEqual(raw.tell(),0)
