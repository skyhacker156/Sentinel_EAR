"""BB-002. From repo root: python -m bb002.stream --out NEW_DIRECTORY"""
import argparse
import asyncio
from collections import Counter
import csv
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
import time

from bb001.board import Public, number, utc

SECONDS, REFRESH, STALE = 180, 10, 5
MAX_FRAMES, MAX_BYTES, MAX_PRODUCTS = 500_000, 192 << 20, 2000
URL = 'wss://ws-feed.exchange.coinbase.com'


def timestamp(value):
    dt = datetime.fromisoformat(value)
    if dt.utcoffset() is None:
        raise ValueError
    return dt.timestamp()


def universe(products):
    if not isinstance(products, list):
        raise ValueError('inventory')
    rows = {}
    for p in products:
        symbol = p['id']
        if not isinstance(symbol, str) or not symbol or len(symbol) > 128:
            raise ValueError('invalid product')
        if p['quote_currency'] == 'USD':
            if symbol in rows or len(rows) >= MAX_PRODUCTS:
                raise ValueError('duplicate or inventory limit')
            disabled = p.get('trading_disabled')
            rows[symbol] = Product(str(p.get('status') or '')[:64],
                                   disabled if type(disabled) is bool else None)
    if not rows:
        raise ValueError('empty USD inventory')
    return rows


class Product:
    def __init__(self, status, disabled):
        self.status, self.disabled = status, disabled
        self.hb = self.base = self.last_id = self.price = self.trade_time = None
        self.count = self.volume = self.faults = 0
        self.ack = False

    def accept(self, msg, received):
        kind = msg['type']
        if kind not in ('heartbeat', 'match'):
            return  # last_match is historical
        try:
            t = timestamp(msg['time'])
            tid = msg['last_trade_id' if kind == 'heartbeat' else 'trade_id']
            if type(tid) is not int or tid < 0:
                raise ValueError
            if kind == 'match':
                price, size = number(msg['price']), number(msg['size'])
                if self.last_id is None:
                    return  # before first heartbeat
                if tid != self.last_id + 1 or t < self.hb[0] or (
                        self.trade_time is not None and t < self.trade_time):
                    self.faults += 1
                if tid <= self.last_id:
                    return
                self.last_id, self.price, self.trade_time = tid, price, t
                self.count += 1
                self.volume += Decimal(str(size))
                return
            if self.hb:
                if t <= self.hb[0] or tid < self.hb[1]:
                    self.faults += 1
                    return
                if t-self.hb[0] > STALE or tid != self.last_id or (
                        self.trade_time is not None and self.trade_time > t):
                    self.faults += 1
            if self.hb and tid != self.last_id:
                self.price = self.trade_time = None
            self.last_id = tid
            self.hb = (t, tid, received, self.count, self.volume, self.faults,
                       self.price, self.trade_time)
            if self.base is None:
                self.base = self.hb
        except (KeyError, ValueError, TypeError, OverflowError, OSError):
            self.faults += 1

    def read(self, symbol, now):
        row = dict(product=symbol, status=self.status, trading_disabled=self.disabled,
                   subscribed=self.ack, asof_utc=utc(now), state='unknown',
                   reason='no_heartbeat', start_utc=None, end_utc=None, received_utc=None,
                   start_id=None, end_id=None, matches_seen=None, trades=None,
                   base_volume=None, last_observed_price=None, trade_utc=None, move_pct=None)
        if not self.hb:
            return row
        a, z = self.base, self.hb
        # Rebase volumes at each boundary, keeping matches after the last heartbeat.
        self.volume -= z[4]
        self.hb = self.base = (*z[:4], 0, *z[5:])
        n = z[3]-a[3]
        row.update(start_utc=utc(a[0]), end_utc=utc(z[0]), received_utc=utc(z[2]),
                   start_id=a[1], end_id=z[1], matches_seen=n)
        if not self.ack:
            row['reason'] = 'unconfirmed'
        elif not 0 <= now-z[2] <= STALE or not -1 <= now-z[0] <= STALE:
            row['reason'] = 'stale_or_clock'
        elif a == z:
            row['reason'] = 'warming_or_no_progress'
        elif z[5] != a[5] or n != z[1]-a[1] or self.faults != z[5]:
            row['reason'] = 'gap_or_invalid'
            if z[1] > a[1]:
                row['state'] = 'active_partial'
        else:
            row.update(state='active' if n else 'inactive', reason='', trades=n,
                       base_volume=float(z[4]-a[4]) if n else 0)
            if n:
                row.update(last_observed_price=z[6], trade_utc=utc(z[7]))
                if a[6] and a[7] is not None and a[0]-STALE <= a[7] <= a[0] and z[0]-z[7] <= STALE:
                    row['move_pct'] = 100*(z[6]/a[6]-1)
        return row


def dispatch(rows, msg, received):
    kind = msg['type']
    if kind == 'error':
        raise ValueError('subscription error, see raw')
    if kind == 'subscriptions':
        channels = {c['name']: set(c.get('product_ids', [])) for c in msg['channels']}
        both = channels.get('matches', set()) & channels.get('heartbeat', set())
        for key, p in rows.items():
            p.ack = key in both
    elif msg.get('product_id') in rows:
        rows[msg['product_id']].accept(msg, received)


def publish(out, rows, now):
    data = [p.read(s, now) for s,p in rows.items()]
    tmp = out/'board.tmp'
    with tmp.open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    tmp.replace(out/'board.csv')
    counts = Counter(r['state'] for r in data)
    top = sorted((r for r in data if r['state']=='active'),
                 key=lambda r: -r['trades'])[:5]
    print(utc(now), dict(counts), 'observed trades',
          ' '.join(f"{r['product']}={r['trades']}" for r in top), flush=True)


async def watch(ws, out, rows, raw, used):
    ids = [s for s,p in rows.items() if p.status == 'online' and p.disabled is not True]
    if not ids:
        return 'no_online_products'
    await ws.send(json.dumps(dict(type='subscribe', product_ids=ids, channels=['matches','heartbeat'])))
    end = time.monotonic()+SECONDS
    tick = time.monotonic()+REFRESH
    frames = 0
    while frames < MAX_FRAMES:
        wait = min(tick, end)-time.monotonic()
        if wait <= 0:
            if time.monotonic() >= end and tick-end > REFRESH/2:
                return 'duration'
            publish(out, rows, time.time())
            if time.monotonic() >= end:
                return "duration"
            tick = time.monotonic()+REFRESH
            continue
        try:
            body = await asyncio.wait_for(ws.recv(), wait)
        except TimeoutError:
            continue
        now = time.time()
        line = (json.dumps(dict(received=utc(now), body=body))+'\n').encode()
        if used+len(line) > MAX_BYTES:
            return 'storage_limit'
        raw.write(line)
        used += len(line)
        frames += 1
        dispatch(rows, json.loads(body), now)
    return 'frame_limit'


async def capture(out):
    from websockets.asyncio.client import connect
    out.mkdir(exist_ok=False)
    with (out/'raw.jsonl').open('xb') as raw:
        api = Public(raw)
        api.end = time.monotonic()+20
        products, _, state = api.get('/products')
        stop = state
        try:
            if state != 'ok':
                return 2
            rows = universe(products)
            publish(out, rows, time.time())
            async with connect(URL, open_timeout=8, close_timeout=3, max_size=1<<20,
                               max_queue=32, proxy=None) as ws:
                async with asyncio.timeout(SECONDS+3):
                    stop = await watch(ws, out, rows, raw, api.used)
        except TimeoutError:
            stop = 'duration_or_connection_timeout'
        except Exception as exc:
            stop = type(exc).__name__ + ': ' + str(exc)[:200]
        finally:
            (out/'summary.txt').write_text(f'{utc()} stop={stop} bytes={raw.tell()}\n', encoding='utf8')
            print('stop', stop)
    return 0 if stop == "duration" else 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    raise SystemExit(asyncio.run(capture(parser.parse_args().out)))
