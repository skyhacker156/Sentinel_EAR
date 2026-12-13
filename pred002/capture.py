"""PRED-002-I capture. Capture-only sibling of ORC-002-C1. NOT AUTHORIZED TO RUN without a
separate founder release file (see pred002/admission.py and the protocol, section 7).

  python -m pred002.capture --out NEW_DIRECTORY --authorization AUTHORIZATION.json

Limits are taken only from the authorization, which must match this candidate's code digest
and the fixed limits of its purpose (sizing or evaluation). Checked before any connection.

One public Coinbase Exchange socket, fixed BTC-USD, ETH-USD, SOL-USD, channels matches,
heartbeat, level2_batch. No ticker, no REST, no reconnect. Every delivered frame is archived
verbatim with receipt stamps taken immediately after recv, before parsing:
  {"ord": n, "session": id, "utc_ns": int, "mono_ns": int, "body": "<verbatim>"}
Reuses ORC-002-C1 overload detection (orc002.collect.overloaded/sample) unchanged.
"""
import argparse
import asyncio
from collections import Counter
import json
from pathlib import Path
import hashlib
import time
import uuid

from orc002.collect import overloaded, sample
from pred002.admission import AdmissionError, candidate_digest, check_authorization
from pred002.replay import ACK_ALIASES

URL = 'wss://ws-feed.exchange.coinbase.com'
PRODUCTS = ('BTC-USD', 'ETH-USD', 'SOL-USD')
CHANNELS = ('matches', 'heartbeat', 'level2_batch')
TICK, ACK_WAIT = 10.0, 10.0
RESERVE, MAX_MESSAGE, MAX_QUEUE = 16 << 20, 16 << 20, 32


def acks_complete(msg):
    sets = {}
    for c in msg.get('channels', []):
        sets.setdefault(ACK_ALIASES.get(c['name'], c['name']), set()).update(c.get('product_ids', []))
    pairs = {(c, p) for c in CHANNELS for p in PRODUCTS if p in sets.get(c, set())}
    return len(pairs), pairs


def venue_ns(value):
    from datetime import datetime
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    return int(dt.timestamp() * 1e9)


async def receive(ws, raw, limits, stats, session):
    """Returns a stop reason. Byte accounting counts the encoded line before writing."""
    seconds, max_frames, max_bytes = limits
    await ws.send(json.dumps(dict(type='subscribe', product_ids=list(PRODUCTS), channels=list(CHANNELS))))
    start = time.monotonic()
    end, ack_by, tick = start + seconds, start + ACK_WAIT, start + TICK
    used = frames = 0
    acked = False
    ages = {}
    resume = start + .005
    per = stats.setdefault('per_stream', {})
    burst = Counter()
    while True:
        now_m = time.monotonic()
        if now_m >= resume:
            await asyncio.sleep(0)  # ORC cooperative yield
            resume = time.monotonic() + .005
        if not acked and now_m >= ack_by:
            return 'no_complete_ack'
        if now_m >= end:
            return 'duration'
        if now_m >= tick:
            if overloaded(stats, ages, len(PRODUCTS)):
                return 'persistent_overload'
            ages.clear()
            tick = now_m + TICK
        if frames >= max_frames:  # C3: capacity is checked before the next receive, never after
            return 'frame_limit'
        wait = min(tick, end, ack_by if not acked else end) - time.monotonic()
        try:
            body = await asyncio.wait_for(ws.recv(), max(wait, 0))
        except TimeoutError:
            continue
        utc_ns, mono_ns = time.time_ns(), time.monotonic_ns()  # immediately after recv
        line = (json.dumps(dict(ord=frames, session=session, utc_ns=utc_ns, mono_ns=mono_ns,
                                body=body), separators=(',', ':')) + '\n').encode()
        if len(body) > MAX_MESSAGE:
            return 'oversized_message'
        if used + len(line) > max_bytes - RESERVE:
            return 'storage_limit'
        before = time.monotonic()
        raw.write(line)
        sample(stats, 'raw_write', time.monotonic() - before)
        used += len(line)
        frames += 1
        burst[mono_ns // 1_000_000_000] += 1
        stats['frames'], stats['bytes'], stats['max_frames_per_s'] = frames, used, max(burst.values())
        try:
            msg = json.loads(body)
        except ValueError:
            stats['unparseable'] = stats.get('unparseable', 0) + 1
            continue
        kind = msg.get('type') if isinstance(msg, dict) else None
        key = f"{msg.get('product_id', '-') if isinstance(msg, dict) else '-'}|{kind}"
        item = per.setdefault(key, [0, 0, 0])  # frames, bytes, largest
        item[0] += 1
        item[1] += len(line)
        item[2] = max(item[2], len(line))
        if kind == 'error':
            return 'venue_error'
        if kind == 'subscriptions':
            n, pairs = acks_complete(msg)
            stats['acks'] = sorted(f'{c}:{p}' for c, p in pairs)
            if n != len(CHANNELS) * len(PRODUCTS):
                return 'incomplete_ack'  # no silent universe narrowing
            acked = True
        elif kind == 'heartbeat' and msg.get('product_id') in PRODUCTS:
            try:
                ages[msg['product_id']] = (utc_ns - venue_ns(msg['time'])) / 1e9
                sample(stats, 'heartbeat_age', ages[msg['product_id']])
            except (KeyError, ValueError, TypeError, AttributeError):
                stats['bad_heartbeat'] = stats.get('bad_heartbeat', 0) + 1


def admit(auth_path, out):
    """All checks that must pass before a connection is opened. Returns (auth, auth_bytes)."""
    auth_bytes = Path(auth_path).read_bytes()
    auth = check_authorization(auth_bytes, time.time_ns())
    if out.exists():
        raise AdmissionError('output directory already exists')
    return auth, auth_bytes


async def capture(out, auth_path):
    try:
        auth, auth_bytes = admit(auth_path, out)
    except (AdmissionError, OSError) as exc:
        raise SystemExit(f'refused: {exc}')
    from websockets.asyncio.client import connect
    out.mkdir(exist_ok=False)
    session = uuid.uuid4().hex
    (out / 'authorization.json').write_bytes(auth_bytes)
    (out / 'session.json').write_text(json.dumps(dict(
        session=session, release_id=auth['release_id'], purpose=auth['purpose'],
        campaign_index=auth['campaign_index'], candidate_digest=candidate_digest(),
        authorization_sha256=hashlib.sha256(auth_bytes).hexdigest(), start_utc_ns=time.time_ns()),
        sort_keys=True, indent=1), encoding='utf8')
    seconds, max_frames, max_bytes = auth['seconds'], auth['frames'], auth['bytes']
    stats = {}
    stop = 'not_started'
    with (out / 'raw.jsonl').open('xb') as raw:
        try:
            async with connect(URL, open_timeout=8, close_timeout=3, max_size=MAX_MESSAGE,
                               max_queue=MAX_QUEUE, proxy=None) as ws:
                async with asyncio.timeout(seconds + ACK_WAIT + 3):
                    stop = await receive(ws, raw, (seconds, max_frames, max_bytes), stats, session)
        except TimeoutError:
            stop = 'duration_or_connection_timeout'
        except Exception as exc:  # disconnect, oversized frame, disk failure: fail closed
            stop = type(exc).__name__ + ': ' + str(exc)[:200]
        finally:
            raw.flush()
            summary = dict(stop=stop, session=session, release_id=auth['release_id'],
                           purpose=auth['purpose'], end_utc_ns=time.time_ns(),
                           limits=dict(seconds=seconds, frames=max_frames, bytes=max_bytes),
                           raw_bytes=raw.tell(), stats=stats)
            (out / 'summary.json').write_text(json.dumps(summary, sort_keys=True, indent=1), encoding='utf8')
            print('stop', stop)
    return 0 if stop == 'duration' else 2


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--authorization', type=Path, required=True)
    a = p.parse_args()
    raise SystemExit(asyncio.run(capture(a.out, a.authorization)))
