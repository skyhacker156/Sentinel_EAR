"""ORC-002 | one bounded BB-002 recording with matches, heartbeat and public ticker.

From repo root:  python -m orc002.collect --out NEW_DIRECTORY
Preflight on a recording:  python -m orc002.collect --check NEW_DIRECTORY/raw.jsonl

Reuses bb002.stream unchanged (inventory, continuity, board, raw format). Ticker
frames are kept verbatim in raw.jsonl and are ignored by the BB-002 board.
"""
import argparse
import asyncio
import json
from pathlib import Path
import time
from statistics import median

from bb001.board import Public, utc
from bb002 import stream as bb

SECONDS = 900
CHANNELS = ['matches', 'heartbeat', 'ticker']
MAX_FRAMES, MAX_BYTES = bb.MAX_FRAMES, bb.MAX_BYTES  # 500000 frames, 192 MiB
TICKER_FIELDS = ('product_id', 'best_bid', 'best_bid_size', 'best_ask', 'best_ask_size')


def acknowledged(msg):
    """Per-channel product sets from a subscriptions frame."""
    return {c['name']: set(c.get('product_ids', [])) for c in msg['channels']}


def sample(stats, name, seconds):
    item = stats.setdefault(name, dict(count=0, sum_s=0., max_s=seconds))
    item['count'] += 1
    item['sum_s'] += seconds
    item['max_s'] = max(item['max_s'], seconds)


def overloaded(stats, ages, requested):
    # Require a majority reporting, with three stale and worsening interval medians.
    trend = stats.setdefault('stale_medians_s', [])
    if len(ages) * 2 <= requested:
        trend.clear()
        return False
    age = median(ages.values())
    if age <= bb.STALE or (trend and age <= trend[-1]):
        trend.clear()
    if age > bb.STALE:
        trend.append(age)
        del trend[:-3]
    return len(trend) == 3 and trend[-1] - trend[0] >= bb.STALE


async def watch(ws, out, rows, raw, used, acks, stats=None):
    stats = {} if stats is None else stats
    loop = asyncio.get_running_loop()

    def probe(due):
        nonlocal timer
        now = loop.time()
        sample(stats, 'scheduler_drift', max(0., now - due))
        timer = loop.call_at(now + .25, probe, now + .25)

    timer = loop.call_at(loop.time() + .25, probe, loop.time() + .25)
    try:
        return await receive(ws, out, rows, raw, used, acks, stats)
    finally:
        timer.cancel()


async def receive(ws, out, rows, raw, used, acks, stats):
    ids = [s for s, p in rows.items() if p.status == 'online' and p.disabled is not True]
    if not ids:
        return 'no_online_products'
    acks['requested'] = len(ids)
    await ws.send(json.dumps(dict(type='subscribe', product_ids=ids, channels=CHANNELS)))
    end = time.monotonic() + SECONDS
    tick = time.monotonic() + bb.REFRESH
    requested = set(ids)
    ages = {}
    resume = time.monotonic() + .005
    frames = 0
    while frames < MAX_FRAMES:
        if time.monotonic() >= resume:
            await asyncio.sleep(0)
            resume = time.monotonic() + .005
        wait = min(tick, end) - time.monotonic()
        if wait <= 0:
            if overloaded(stats, ages, len(ids)):
                return 'persistent_overload'
            ages.clear()
            if time.monotonic() >= end and tick - end > bb.REFRESH / 2:
                return 'duration'
            before = time.monotonic()
            bb.publish(out, rows, time.time())
            sample(stats, 'publication', time.monotonic() - before)
            if time.monotonic() >= end:
                return 'duration'
            tick = time.monotonic() + bb.REFRESH
            continue
        try:
            body = await asyncio.wait_for(ws.recv(), wait)
        except TimeoutError:
            continue
        now = time.time()
        line = (json.dumps(dict(received=utc(now), body=body)) + '\n').encode()
        if used + len(line) > MAX_BYTES:
            return 'storage_limit'
        before = time.monotonic()
        raw.write(line)
        sample(stats, 'raw_write', time.monotonic() - before)
        used += len(line)
        frames += 1
        msg = json.loads(body)
        if msg.get('type') == 'subscriptions':
            sets = acknowledged(msg)
            for name in CHANNELS:
                acks[name] = len(sets.get(name, set()))
            acks['all_three'] = len(set.intersection(*(sets.get(n, set()) for n in CHANNELS)))
        bb.dispatch(rows, msg, now)
        symbol = msg.get('product_id')
        if msg.get('type') == 'heartbeat' and symbol in requested:
            hb = rows[symbol].hb
            if hb and hb[2] == now:
                ages[symbol] = now - hb[0]
                sample(stats, 'heartbeat_age', ages[symbol])
    return 'frame_limit'


async def capture(out):
    from websockets.asyncio.client import connect
    out.mkdir(exist_ok=False)
    acks, stats = {}, {}
    with (out / 'raw.jsonl').open('xb') as raw:
        api = Public(raw)
        api.end = time.monotonic() + 20
        products, _, state = api.get('/products')
        stop = state
        try:
            if state != 'ok':
                return 2
            rows = bb.universe(products)
            bb.publish(out, rows, time.time())
            async with connect(bb.URL, open_timeout=8, close_timeout=3, max_size=1 << 20,
                               max_queue=32, proxy=None) as ws:
                async with asyncio.timeout(SECONDS + 3):
                    stop = await watch(ws, out, rows, raw, api.used, acks, stats)
        except TimeoutError:
            stop = 'duration_or_connection_timeout'
        except Exception as exc:
            stop = type(exc).__name__ + ': ' + str(exc)[:200]
        finally:
            (out / 'summary.txt').write_text(
                f'{utc()} stop={stop} bytes={raw.tell()} seconds={SECONDS} '
                f'channels={",".join(CHANNELS)} acks={json.dumps(acks, sort_keys=True)}\n'
                f'diagnostics={json.dumps(stats, sort_keys=True)}\n',
                encoding='utf8')
            print('stop', stop, 'acks', acks)
    return 0 if stop == 'duration' else 2


def check(raw_path):
    """Prospective ORC-002-P2 C3 field presence only. Never use snapshots as quotes."""
    total = complete = snapshots = 0
    products = set()
    missing = {}
    with open(raw_path, 'rb') as f:
        for line in f:
            try:
                msg = json.loads(json.loads(line)['body'])
            except (ValueError, KeyError, TypeError):
                continue
            if not isinstance(msg, dict) or msg.get('type') != 'ticker':
                continue
            if 'time' not in msg:
                snapshots += 1
                if isinstance(msg.get('product_id'), str):
                    products.add(msg['product_id'])
                continue
            total += 1
            absent = [k for k in TICKER_FIELDS if k not in msg]
            for k in absent:
                missing[k] = missing.get(k, 0) + 1
            complete += not absent
    return dict(timed_quotes=total, complete=complete, missing=missing,
                untimed_snapshots=snapshots, snapshot_products=sorted(products))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--out', type=Path)
    group.add_argument('--check', type=Path)
    args = parser.parse_args()
    if args.check:
        result = check(args.check)
        print(json.dumps(result, sort_keys=True))
        raise SystemExit(0 if result['timed_quotes'] and result['complete'] == result['timed_quotes'] else 2)
    raise SystemExit(asyncio.run(capture(args.out)))
