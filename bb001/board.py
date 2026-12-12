"""BB-001 | Coinbase Exchange public spot snapshot. Run with a new output directory.

Returns and relative strength use percentage points, acceleration compares
successive 5m returns. RV is unannualized root sum of squared log changes.
Activity compares last 5m base volume to mean 5m volume over preceding 60m.
Quiet activity ranks above-median activity with below/equal median absolute
5m net move among paired observations. All measurements remain in the CSV.
"""
import argparse
import csv
from datetime import datetime, UTC
from email.utils import parsedate_to_datetime
from http.client import HTTPSConnection
import json
import math
from pathlib import Path
from queue import Queue, Empty
from statistics import median
from threading import Thread
import time
from urllib.parse import quote, urlencode

MAX_REQUESTS, SECONDS, RAW_BYTES = 2400, 480, 64 << 20
HORIZONS = (1, 5, 15, 60)
FIELDS = """product status trading_disabled cutoff_utc candles_at candles_state bars rejected
close volume_1m volume_5m relative_volume acceleration_pp rv60_pct abs5_pct
ticker_at ticker_state last_trade_time bid ask spread_bps""".split()
for h in HORIZONS:
    FIELDS.extend([f'ret{h}_pct', f'vs_btc{h}_pp', f'vs_board{h}_pp'])


def utc(t=None):
    return datetime.fromtimestamp(time.time() if t is None else t, UTC).isoformat().replace('+00:00', 'Z')


def fetch(path, timeout, result):
    conn = HTTPSConnection('api.exchange.coinbase.com', timeout=timeout)
    status = retry = None
    body = bytearray()
    error = ''
    try:
        conn.request('GET', path, headers={'User-Agent': 'Sentinel-BB001/1'})
        response = conn.getresponse()
        status, retry = response.status, response.getheader('Retry-After')
        limit = 8 << 20 if path == '/products' else 128 << 10
        while chunk := response.read1(16384):
            body.extend(chunk)
            if len(body) > limit:
                error = 'truncated'
                break
        if response.length and not error:
            error = 'short_read'
    except Exception as exc:
        error = type(exc).__name__
    finally:
        result.put((status, retry, body.decode(errors='replace'), error))
        conn.close()


class Public:
    def __init__(self, raw, transport=fetch):
        self.raw, self.transport = raw, transport
        self.end = time.monotonic() + SECONDS
        self.next = self.count = self.used = self.throttled = 0
        self.stop = ''

    def get(self, path):
        for attempt in range(2):
            now = time.monotonic()
            if self.count >= MAX_REQUESTS:
                self.stop = 'request_limit'
            if max(now, self.next) >= self.end:
                self.stop = self.stop or 'duration_limit'
            if self.stop:
                return None, None, self.stop
            time.sleep(max(0, self.next - now))
            remaining = self.end - time.monotonic()
            if remaining <= 0:
                self.stop = 'duration_limit'
                return None, None, self.stop
            self.count += 1
            start, result = utc(), Queue()
            Thread(target=self.transport, args=(path, min(8, remaining), result), daemon=True).start()
            try:
                code, retry, body, error = result.get(timeout=min(10, remaining))
            except Empty:
                code, retry, body, error = None, None, '', 'timeout'
                self.stop = 'transport_timeout'
            at = utc()
            self.next = time.monotonic() + .125
            record = dict(path=path, start=start, received=at, http=code, retry_after=retry,
                          body=body, error=error)
            line = (json.dumps(record, separators=(',', ':')) + '\n').encode()
            if self.used + len(line) > RAW_BYTES:
                self.stop = 'raw_limit'
                return None, at, self.stop
            self.raw.write(line)
            self.used += len(line)
            if code == 429:
                self.throttled += 1
                try:
                    delay = int(retry or 2)
                except ValueError:
                    try:
                        delay = parsedate_to_datetime(retry).timestamp() - time.time()
                    except (ValueError, TypeError, OverflowError, OSError):
                        delay = 2
                self.next += min(SECONDS, max(1, delay))
                if not attempt:
                    continue
                return None, at, 'http_429'
            if error or code != 200:
                return None, at, error or f'http_{code}'
            try:
                return json.loads(body), at, 'ok'
            except (ValueError, RecursionError):
                return None, at, 'invalid_json'


def number(value, zero=False):
    if isinstance(value, bool):
        raise ValueError
    n = float(value)
    if not (1e-100 <= n <= 1e100 or (zero and n == 0)):
        raise ValueError
    return n


# Radar _ret and midpoint spread conventions, without its trade filters.
def _ret(c, k):
    return c[-1] / c[-1 - k] - 1.0


def measure(row, data, cutoff):
    if not isinstance(data, list):
        row['candles_state'] = 'invalid_shape'
        return
    bars, seen, rejected = {}, set(), 0
    for item in data:
        try:
            if not isinstance(item, list):
                raise ValueError
            t, low, high, opening, close, volume = item
            if type(t) is not int or t % 60:
                raise ValueError
            if not cutoff - 3900 <= t < cutoff:
                continue
            if t in seen:
                bars.pop(t, None)
                raise ValueError
            seen.add(t)
            low, high, opening, close = map(number, (low, high, opening, close))
            if not low <= min(opening, close) <= max(opening, close) <= high:
                raise ValueError
            bars[t] = close, number(volume, True)
        except (TypeError, ValueError, OverflowError):
            rejected += 1
    row.update(bars=len(bars), rejected=rejected,
               candles_state='ok' if len(bars) == 65 and not rejected else 'partial')
    c, v = zip(*(bars.get(t, (None, None)) for t in range(cutoff-3900, cutoff, 60)))
    row.update(close=c[-1], volume_1m=v[-1])
    if c[-1] is None:
        return
    for h in HORIZONS:
        if c[-1-h] is not None:
            row[f'ret{h}_pct'] = 100 * _ret(c, h)
    if 'ret5_pct' in row:
        row['abs5_pct'] = abs(row['ret5_pct'])
        if c[-11] is not None:
            row['acceleration_pp'] = row['ret5_pct'] - 100 * _ret(c[:-5], 5)
    if None not in v[-5:]:
        row['volume_5m'] = sum(v[-5:])
    if None not in v and sum(v[:-5]):
        row['relative_volume'] = 12 * sum(v[-5:]) / sum(v[:-5])
    if None not in c[-61:]:
        row['rv60_pct'] = 100 * math.sqrt(sum(math.log(b/a)**2 for a,b in zip(c[-61:], c[-60:])))


def rank(rows):
    for h in HORIZONS:
        key = f'ret{h}_pct'
        values = {r['product']: r[key] for r in rows if key in r}
        if values:
            mid = median(values.values())
            for r in rows:
                if key in r:
                    r[f'vs_board{h}_pp'] = r[key] - mid
                    if 'BTC-USD' in values:
                        r[f'vs_btc{h}_pp'] = r[key] - values['BTC-USD']

    def ordered(key, pool=rows, reverse=True):
        return [r['product'] for r in sorted((r for r in pool if key in r),
                                             key=lambda r: r[key], reverse=reverse)]

    paired = [r for r in rows if 'relative_volume' in r and 'abs5_pct' in r]
    activity = median(r['relative_volume'] for r in paired) if paired else None
    move = median(r['abs5_pct'] for r in paired) if paired else None
    quiet = [r for r in paired if r['relative_volume'] > activity and r['abs5_pct'] <= move]
    return dict(relative_volume=ordered('relative_volume'), quiet_activity=ordered('relative_volume', quiet),
                gain5=ordered('ret5_pct'), decline5=ordered('ret5_pct', reverse=False),
                acceleration=ordered('acceleration_pp'), volatility=ordered('rv60_pct'),
                strength15=ordered('vs_board15_pp'))


def collect(out, transport=fetch):
    out.mkdir(exist_ok=False)
    cutoff = int(time.time() // 60) * 60
    query = urlencode(dict(start=utc(cutoff-3900), end=utc(cutoff), granularity=60))
    rows = {}
    with (out/'raw.jsonl').open('xb') as raw:
        api = Public(raw, transport)
        products, stamp, state = api.get('/products')
        if not isinstance(products, list) or not products:
            if state == 'ok':
                state = 'invalid_inventory'
            products = []
        # Bound derived files separately. Full source inventory stays in raw.
        id_bytes = 0
        for p in products:
            if not isinstance(p, dict) or not isinstance(p.get('id'), str) or not p['id']:
                state = 'partial_inventory'
                continue
            symbol = p['id']
            id_bytes += len(json.dumps(symbol))
            if id_bytes > 512 * 1024 or len(rows) >= 10000:
                state = 'inventory_limit'
                break
            if not p.get('quote_currency') or symbol in rows:
                state = 'partial_inventory'
            if p.get('quote_currency') == 'USD' or (not p.get('quote_currency') and symbol.endswith('-USD')):
                rows[symbol] = dict(product=symbol, status=str(p.get('status') or '')[:64],
                                    trading_disabled=p.get('trading_disabled') if type(p.get('trading_disabled')) is bool else None, cutoff_utc=utc(cutoff))
        for kind in ('candles', 'ticker'):
            for symbol in sorted(rows, key=lambda x: (x != 'BTC-USD', x)):
                row = rows[symbol]
                path = '/products/' + quote(symbol, safe='') + '/' + kind
                data, at, status = api.get(path + ('?' + query if kind == 'candles' else ''))
                row[kind+'_at'], row[kind+'_state'] = at, status
                if status != 'ok':
                    continue
                if kind == 'candles':
                    measure(row, data, cutoff)
                else:
                    try:
                        bid, ask = number(data['bid']), number(data['ask'])
                        if ask < bid:
                            raise ValueError
                        row.update(bid=bid, ask=ask, spread_bps=(ask-bid)/((ask+bid)/2)*10000,
                                   last_trade_time=str(data.get('time') or '')[:64])
                    except (KeyError, TypeError, ValueError, OverflowError):
                        row['ticker_state'] = 'invalid_quote'
    board = list(rows.values())
    ranks = rank(board)
    with (out/'board.csv').open('x', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(board)
    (out/'anomalies.json').write_text(json.dumps(ranks, indent=2), encoding='utf8')
    full = sum(r['candles_state']=='ok' for r in board)
    quotes = sum('spread_bps' in r for r in board)
    lines = [f'BB-001 cutoff={utc(cutoff)} inventory={state} at={stamp} products={len(products)}',
             f'USD={len(board)} complete65={full} later_quotes={quotes} requests={api.count} '
             f'429={api.throttled} stop={api.stop or "none"}',
             'Top 5 by category (volume ratios, returns and RV in %, differences in pp)']
    keys = ('relative_volume', 'relative_volume', 'ret5_pct', 'ret5_pct',
            'acceleration_pp', 'rv60_pct', 'vs_board15_pp')
    for (category, symbols), key in zip(ranks.items(), keys, strict=True):
        lines.append(category+' '+', '.join(f'{s}={rows[s][key]:.6g}' for s in symbols[:5]))
    summary = '\n'.join(lines)+'\n'
    (out/'summary.txt').write_text(summary, encoding='utf-8-sig')
    print(summary)
    return 0 if state == 'ok' and board and full == quotes == len(board) else 2


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    raise SystemExit(collect(parser.parse_args().out))
