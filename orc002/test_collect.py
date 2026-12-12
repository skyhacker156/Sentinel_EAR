"""Offline only. All ticker messages here are SYNTHETIC fixtures, not recorded Coinbase evidence."""
import asyncio
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bb002 import stream as bb
from orc002 import collect as c

TICKER = json.dumps(dict(type='ticker', product_id='A-USD', time='2026-12-12T00:00:01.000001Z',
                         price='10.01', best_bid='10.00', best_bid_size='3.5',
                         best_ask='10.02', best_ask_size='1.25', trade_id=11, side='sell'))
ACK = json.dumps(dict(type='subscriptions', channels=[
    dict(name='matches', product_ids=['A-USD']), dict(name='heartbeat', product_ids=['A-USD']),
    dict(name='ticker', product_ids=[])]))


class Socket:
    def __init__(self, frames):
        self.frames = list(frames)

    async def send(self, body):
        self.sent = json.loads(body)

    async def recv(self):
        if self.frames:
            return self.frames.pop(0)
        await asyncio.sleep(3600)


def rows():
    return bb.universe([dict(id='A-USD', status='online', quote_currency='USD'),
                        dict(id='B-USD', status='offline', quote_currency='USD')])


class Collect(unittest.TestCase):
    def test_ceilings_and_channels(self):
        self.assertEqual((c.SECONDS, c.MAX_FRAMES, c.MAX_BYTES), (900, 500_000, 192 << 20))
        self.assertEqual(c.CHANNELS, ['matches', 'heartbeat', 'ticker'])
        self.assertEqual((bb.SECONDS, bb.MAX_FRAMES, bb.MAX_BYTES), (180, 500_000, 192 << 20))

    def test_ticker_preserved_and_ack_recoverable(self):
        r, raw, acks = rows(), io.BytesIO(), {}
        ws = Socket([ACK, TICKER])
        with tempfile.TemporaryDirectory() as tmp, patch.object(c, 'MAX_FRAMES', 2):
            self.assertEqual(asyncio.run(c.watch(ws, Path(tmp), r, raw, 0, acks)), 'frame_limit')
        self.assertEqual(ws.sent['channels'], c.CHANNELS)
        self.assertEqual(ws.sent['product_ids'], ['A-USD'])
        lines = raw.getvalue().decode().splitlines()
        self.assertEqual(json.loads(lines[1])['body'], TICKER)  # verbatim
        self.assertEqual(acks, dict(requested=1, matches=1, heartbeat=1, ticker=0, all_three=0))
        self.assertTrue(r['A-USD'].ack)  # BB-002 two-channel semantics unchanged
        self.assertIsNone(r['A-USD'].hb)  # ticker does not touch board state
        with tempfile.NamedTemporaryFile('wb', suffix='.jsonl', delete=False) as f:
            f.write(raw.getvalue())
        try:
            self.assertEqual(c.check(f.name), dict(ticker_frames=1, complete=1, missing={}))
        finally:
            Path(f.name).unlink()

    def test_check_reports_missing_fields(self):
        bad = json.dumps(dict(type='ticker', product_id='A-USD', time='x', best_bid='1'))
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'raw.jsonl'
            p.write_text(json.dumps(dict(received='x', body=bad)) + '\n' + 'junk\n')
            r = c.check(p)
        self.assertEqual((r['ticker_frames'], r['complete']), (1, 0))
        self.assertEqual(set(r['missing']), {'best_bid_size', 'best_ask', 'best_ask_size'})

    def test_stops(self):
        for key, value, reason in [('MAX_FRAMES', 1, 'frame_limit'), ('MAX_BYTES', 1, 'storage_limit'),
                                   ('SECONDS', 0, 'duration')]:
            raw = io.BytesIO()
            with tempfile.TemporaryDirectory() as tmp, patch.object(c, key, value):
                self.assertEqual(asyncio.run(c.watch(Socket([TICKER]), Path(tmp), rows(), raw, 0, {})), reason)
            if key == 'MAX_BYTES':
                self.assertEqual(raw.tell(), 0)


try:
    from websockets.asyncio.server import serve
except ImportError:
    serve = None


@unittest.skipIf(serve is None, 'websockets not installed')
class Loopback(unittest.TestCase):
    def test_capture_duration(self):
        inventory = [dict(id='A-USD', quote_currency='USD', status='online')]

        def fake(path, timeout, result):
            result.put((200, None, json.dumps(inventory), ''))

        async def handler(ws):
            sub = json.loads(await ws.recv())
            await ws.send(json.dumps(dict(type='subscriptions', channels=[
                dict(name=n, product_ids=sub['product_ids']) for n in sub['channels']])))
            await ws.send(TICKER)
            await ws.wait_closed()

        async def run(out):
            async with serve(handler, '127.0.0.1', 0) as server:
                port = server.sockets[0].getsockname()[1]
                with patch.object(bb, 'URL', f'ws://127.0.0.1:{port}'), patch.object(c, 'SECONDS', 1), \
                        patch.object(c, 'Public', lambda raw: bb.Public(raw, fake)):
                    return await c.capture(out)

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / 'run'
            self.assertEqual(asyncio.run(run(out)), 0)
            summary = (out / 'summary.txt').read_text()
            self.assertIn('stop=duration', summary)
            self.assertIn('"all_three": 1', summary)
            self.assertEqual(c.check(out / 'raw.jsonl')['complete'], 1)
            self.assertTrue((out / 'board.csv').exists())


if __name__ == '__main__':
    unittest.main()
