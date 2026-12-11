"""MOB-001. Offline replay and separately invoked, fixed-scope public capture."""
import argparse
import asyncio
from collections import deque
from datetime import datetime, timezone
from decimal import Decimal as D, InvalidOperation
import json
from pathlib import Path

PRODUCT = "BTC-USD"
CHANNELS = ("heartbeats", "level2", "market_trades", "ticker")
STALE = 5
FIELDS = ("bid", "ask", "spread", "depth_imbalance", "move_60s_pct",
          "move_300s_pct", "flow_60s")


def seconds(value):
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() is None:
        raise ValueError("missing timezone")
    return stamp.timestamp()


def number(value, zero=False):
    n = D(str(value))
    if not n.is_finite() or n < 0 or (not zero and not n):
        raise ValueError("invalid market number")
    return n


def ratio(left, right):
    return (left - right) / (left + right) if left + right else None


class Observer:
    def __init__(self):
        self.seq = -1
        self.initialized = set()
        self.last = {}
        self.start = {}
        self.prices = deque()
        self.flow = deque()
        self.ids = set()
        self.book = {"bid": {}, "offer": {}}
        self.counter = None
        self.now = None
        self.fault = None

    def message(self, msg, now):
        channel = msg["channel"]
        seq = msg["sequence_num"]
        expected = self.seq + 1
        if type(seq) is not int or seq != expected:
            reason = "duplicate or reordered" if type(seq) is int and seq < expected else "sequence discontinuity"
            raise ValueError(channel + " " + reason)
        self.seq = seq
        if channel == "subscriptions":
            return
        channel = "level2" if channel == "l2_data" else channel
        if channel not in CHANNELS:
            raise ValueError("unexpected channel")
        age = now - seconds(msg["timestamp"])
        if not 0 <= age <= STALE:
            raise ValueError(channel + " stale or future exchange timestamp")
        events = msg["events"]
        if not events:
            raise ValueError("empty events")
        for event in events:
            if channel == "heartbeats":
                count = int(event["heartbeat_counter"])
                if self.counter is not None and count != self.counter + 1:
                    raise ValueError("heartbeat discontinuity")
                self.counter = count
                continue
            kind = event["type"]
            if kind != ("update" if channel in self.initialized else "snapshot"):
                raise ValueError(channel + " missing or unexpected snapshot")
            if channel == "level2":
                if event["product_id"] != PRODUCT:
                    raise ValueError("wrong product")
                for row in event["updates"]:
                    levels = self.book[row["side"]]
                    price = number(row["price_level"])
                    qty = number(row["new_quantity"], True)
                    if qty:
                        levels[price] = qty
                    else:
                        levels.pop(price, None)
                bids, asks = self.book.values()
                if not bids or not asks or max(bids) >= min(asks):
                    raise ValueError("empty or crossed book")
            else:
                key = "tickers" if channel == "ticker" else "trades"
                if not event[key]:
                    raise ValueError("empty " + key)
                for row in event[key]:
                    if row["product_id"] != PRODUCT:
                        raise ValueError("wrong product")
                    if key == "tickers":
                        self.prices.append((now, number(row["price"])))
                        continue
                    trade_id = row["trade_id"]
                    if trade_id in self.ids:
                        raise ValueError("duplicate trade")
                    self.ids.add(trade_id)
                    if kind == "update":
                        if not 0 <= now - seconds(row["time"]) <= STALE:
                            raise ValueError("stale trade")
                        qty = number(row["size"])
                        self.flow.append((now, {"SELL": qty, "BUY": -qty}[row["side"]]))
            self.initialized.add(channel)
        self.start.setdefault(channel, now)
        self.last[channel] = now

    def observe(self, record):
        values = dict.fromkeys(FIELDS)
        status = []
        try:
            now = seconds(record["received"])
            if self.now is not None and now < self.now:
                raise ValueError("clock regression")
            self.now = now
            if self.fault is None:
                for channel, previous in self.last.items():
                    if now - previous > STALE:
                        raise ValueError(channel + " stale")
                kind = record["kind"]
                if kind == "frame":
                    self.message(json.loads(record["raw"]), now)
                elif kind != "tick":
                    raise ValueError(kind)
        except (ValueError, KeyError, TypeError, InvalidOperation, AttributeError) as exc:
            self.fault = self.fault or str(exc)
        if self.fault:
            status.append(self.fault)
        else:
            status.extend("missing " + ch + (" heartbeat" if ch == "heartbeats" else " snapshot")
                          for ch in CHANNELS if ch not in self.last)
            if "heartbeats" in self.last:
                self.measure(self.now, values)
        return {"received": record["received"], "status": status, **{
            k: str(v) if v is not None else None for k, v in values.items()}}

    def measure(self, now, values):
        if "level2" in self.last:
            bids, asks = self.book.values()
            bid, ask = max(bids), min(asks)
            mid = (bid + ask) / 2
            low, high = mid * D(".999"), mid * D("1.001")
            values.update(bid=bid, ask=ask, spread=ask-bid, depth_imbalance=ratio(
                sum(q for p, q in bids.items() if p >= low),
                sum(q for p, q in asks.items() if p <= high)))
        while len(self.prices) > 1 and self.prices[1][0] <= now - 300:
            self.prices.popleft()
        for window in (60, 300):
            if self.prices and self.prices[0][0] <= now - window:
                base = next(p for t, p in reversed(self.prices) if t <= now-window)
                values[f"move_{window}s_pct"] = 100 * (self.prices[-1][1] / base - 1)
        while self.flow and self.flow[0][0] <= now - 60:
            self.flow.popleft()
        if "market_trades" in self.start and now-self.start["market_trades"] >= 60:
            buys = sum(q for _, q in self.flow if q > 0)
            sells = -sum(q for _, q in self.flow if q < 0)
            values["flow_60s"] = ratio(buys, sells)


def write_line(file, obj):
    file.write(json.dumps(obj, separators=(",", ":")) + "\n")


async def capture(directory, duration):
    from websockets.asyncio.client import connect
    limit_scale = {900: 3, 1800: 5}.get(duration, 1)
    directory.mkdir(exist_ok=False)
    observer = Observer()
    last_display = None
    with ((directory / "raw.jsonl").open("x", encoding="utf8", newline="\n") as out,
          (directory / "derived.jsonl").open("x", encoding="utf8", newline="\n") as derived):
        def record(kind, raw=None):
            nonlocal last_display
            row = {"received": datetime.now(timezone.utc).isoformat(), "kind": kind, "raw": raw}
            write_line(out, row)
            out.flush()
            result = observer.observe(row)
            write_line(derived, result)
            display = (row["received"][:19], tuple(result["status"]))
            if display != last_display:
                print(json.dumps(result, separators=(",", ":")), flush=True)
            last_display = display
        try:
            async with asyncio.timeout(duration):
                async with connect("wss://advanced-trade-ws.coinbase.com", open_timeout=5,
                                   close_timeout=1, max_size=32*1024*1024, proxy=None) as ws:
                    for channel in CHANNELS:
                        await ws.send(json.dumps({"type": "subscribe", "channel": channel,
                                                  "product_ids": [PRODUCT]}))
                    for _ in range(20000 * limit_scale):
                        try:
                            raw = await asyncio.wait_for(ws.recv(), 1)
                        except TimeoutError:
                            record("tick")
                            continue
                        if not isinstance(raw, str):
                            raise ValueError("binary frame")
                        record("frame", raw)
                        if out.tell() >= limit_scale * 32*1024*1024:
                            break
        except TimeoutError:
            record("timeout")
        except BaseException:
            record("connection lost or interrupted")
            raise
        else:
            record("bounded stop")


def replay(source, target):
    observer = Observer()
    last = None
    with source.open(encoding="utf8") as src, target.open("x", encoding="utf8", newline="\n") as out:
        for line in src:
            row = json.loads(line)
            result = observer.observe(row)
            write_line(out, result)
            second = result["received"][:19]
            if second != last or row["kind"] not in ("frame", "tick"):
                print(json.dumps(result, separators=(",", ":")))
            last = second
        if last is None:
            raise ValueError("empty recording")
        if row["kind"] in ("frame", "tick"):
            write_line(out, observer.observe({"received": row["received"], "kind": "unexpected EOF"}))
            raise ValueError("recording missing terminal event")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    modes = cli.add_subparsers(dest="mode", required=True)
    cap = modes.add_parser("capture")
    cap.add_argument("directory", type=Path)
    cap.add_argument("--seconds", type=int, choices=(*range(1, 361), 900, 1800), default=330, metavar="1..360|900|1800")
    rep = modes.add_parser("replay")
    rep.add_argument("source", type=Path)
    rep.add_argument("target", type=Path)
    args = cli.parse_args()
    if args.mode == "capture":
        asyncio.run(capture(args.directory, args.seconds))
    else:
        replay(args.source, args.target)
