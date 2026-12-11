import io
import json
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from observer import CHANNELS, D, FIELDS, Observer, replay


def stamp(t):
    return datetime.fromtimestamp(1700000000+t, timezone.utc).isoformat()


def frame(ch, t=0, seq=0):
    kind = "snapshot" if not seq else "update"
    if ch == "heartbeats":
        event = {"heartbeat_counter": str(seq)}
    elif ch == "level2":
        levels = [("bid", "99.95", "3"), ("offer", "100.05", "1"), ("bid", "99", "900")]
        event = {"type": kind, "product_id": "BTC-USD", "updates": [
            {"side": side, "price_level": price, "new_quantity": size} for side, price, size in levels]}
    elif ch == "ticker":
        event = {"type": kind, "tickers": [{"product_id": "BTC-USD", "price": str(100+t)}]}
    else:
        event = {"type": kind, "trades": [
            {"product_id": "BTC-USD", "trade_id": f"{seq}-{side}", "time": stamp(t),
             "side": side, "size": size, "price": "100"} for side, size in [("BUY", "1"), ("SELL", "3")]]}
    msg = {"channel": "l2_data" if ch == "level2" else ch, "sequence_num": seq,
           "timestamp": stamp(t), "events": [event]}
    return {"kind": "frame", "received": stamp(t), "raw": json.dumps(msg)}


def fixture(duration):
    for t in range(0, duration+1, 5):
        for ch in CHANNELS:
            yield frame(ch, t, t//5)
    yield {"kind": "bounded stop", "received": stamp(duration)}


class Tests(unittest.TestCase):
    def test_metrics(self):
        state = Observer()
        for row in fixture(300):
            result = state.observe(row)
            if row["kind"] == "frame" and row["received"] == stamp(300):
                final = result
        self.assertEqual([D(final[k]) for k in FIELDS],
                         list(map(D, ["99.95","100.05",".1",".5",100*(D(400)/340-1),"300",".5"])))
        self.assertTrue(all(result[k] is None for k in FIELDS))

    def test_faults_latch(self):
        for ch, t, seq, reason in [("level2",1,0,"duplicate"), ("ticker",1,2,"sequence"),
                                    ("heartbeats",6,1,"stale")]:
            with self.subTest(ch=ch):
                s = Observer()
                for c in CHANNELS:
                    s.observe(frame(c))
                r = s.observe(frame(ch,t,seq))
                self.assertIn(reason, r["status"][0])
                self.assertTrue(all(s.observe(frame(ch,7,3))[k] is None for k in FIELDS))

    def test_missing_snapshot_and_trade_duplicate(self):
        for ch in ("market_trades","level2"):
            s = Observer()
            row = frame(ch)
            msg = json.loads(row["raw"])
            msg["events"][0]["type"] = "update"
            row["raw"] = json.dumps(msg)
            self.assertIn("snapshot", s.observe(row)["status"][0])
        s = Observer()
        s.observe(frame("market_trades"))
        row = frame("market_trades",1,1)
        msg = json.loads(row["raw"])
        msg["events"][0]["trades"][0]["trade_id"] = "0-BUY"
        row["raw"] = json.dumps(msg)
        self.assertIn("duplicate trade", s.observe(row)["status"][0])

    def test_loss(self):
        s = Observer()
        for c in CHANNELS:
            r = s.observe(frame(c))
        self.assertIsNone(r["flow_60s"])
        lost = s.observe({"kind":"connection lost", "received":stamp(1)})
        self.assertEqual(lost["status"], ["connection lost"])
        self.assertTrue(all(lost[k] is None for k in FIELDS))

    def test_replay(self):
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()):
            root = Path(folder)
            raw = Path(__file__).with_name("synthetic.jsonl")
            for name in ("a", "b"):
                replay(raw, root/name)
            self.assertEqual((root/"a").read_bytes(), (root/"b").read_bytes())
            partial = root/"partial"
            partial.write_text(raw.read_text().splitlines(True)[0])
            with self.assertRaisesRegex(ValueError, "terminal"):
                replay(partial, root/"c")


class CaptureTests(unittest.IsolatedAsyncioTestCase):
    async def test_capture_with_fake_socket(self):
        from unittest.mock import patch
        from observer import capture
        from websockets.asyncio import client

        class FakeSocket:
            def __init__(self):
                self.sent = []
                self.frames = iter(row["raw"] for row in fixture(0) if row["kind"] == "frame")

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                pass

            async def send(self, payload):
                self.sent.append(json.loads(payload))

            async def recv(self):
                raw = next(self.frames, None)
                if raw is None:
                    raise ConnectionError("synthetic loss")
                return raw

        socket = FakeSocket()
        with TemporaryDirectory() as folder, patch.object(client, "connect", return_value=socket):
            root = Path(folder)/"take"
            with self.assertRaises(ConnectionError):
                await capture(root, 1)
            self.assertEqual(socket.sent, [{"type":"subscribe","channel":c,"product_ids":["BTC-USD"]}
                                           for c in CHANNELS])
            rows = list(map(json.loads, (root/"raw.jsonl").read_text().splitlines()))
            self.assertEqual([r["raw"] for r in rows[:-1]],
                             [r["raw"] for r in fixture(0) if r["kind"] == "frame"])
            self.assertIn("connection lost", rows[-1]["kind"])
