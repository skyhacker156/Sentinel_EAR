"""CCR-001 acquisition only (protocol CCR-001-B-C1 §2, founder G2 authorization 2026-12-13).

Protocol pin: CCR-001-B-C2. Downloads Coinbase Exchange public BTC-USD 15-minute candles for
2016-12-01T00:00:00Z <= candle start < 2026-01-02T01:00:00Z and stores every
response body byte-for-byte, with a SHA-256 manifest. It reads candle start
times only, to report coverage and duplicates (§3, §11 step 1). It never reads
or computes prices, returns, volatility, events or outcomes.

Founder-local, stdlib only, Python >= 3.8, no keys:
    py -3 ccr001\\acquire.py --out "C:\\SentinelData\\CCR001-candles"
"""
import argparse
import calendar
import csv
import hashlib
import json
from pathlib import Path
import sys
import time
import urllib.error
import urllib.request

URL = 'https://api.exchange.coinbase.com/products/BTC-USD/candles'
GRAN = 900
PER = 300                                   # documented maximum candles per request
START = calendar.timegm((2016, 12, 1, 0, 0, 0))
END = calendar.timegm((2026, 1, 2, 1, 0, 0))   # exclusive bound on candle start
CONF_FROM = calendar.timegm((2021, 12, 1, 0, 0, 0))   # §3 coverage span start
CONF_TO = calendar.timegm((2026, 1, 2, 0, 45, 0))     # last exit candle start, inclusive
PAUSE, TRIES = 0.35, 5
UA = 'sentinel-labs-ccr-001/1.0 (research; public candles)'


def iso(t):
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))


def windows(start=START, end=END):
    """Non-overlapping inclusive [s, s+299*900] windows covering [start, end)."""
    out, s = [], start
    while s < end:
        e = min(s + (PER - 1) * GRAN, end - GRAN)
        out.append((s, e))
        s = e + GRAN
    return out


def fetch(s, e, opener=urllib.request.urlopen):
    q = '%s?granularity=%d&start=%s&end=%s' % (URL, GRAN, iso(s), iso(e))
    req = urllib.request.Request(q, headers={'User-Agent': UA, 'Accept': 'application/json'})
    log = []
    for k in range(TRIES):
        try:
            with opener(req, timeout=30) as r:
                body = r.read()
                log.append('200')
                return r.status, body, log
        except urllib.error.HTTPError as ex:
            log.append(str(ex.code))
            if ex.code != 429 and ex.code < 500:
                return ex.code, ex.read(), log
        except (urllib.error.URLError, TimeoutError, ConnectionError) as ex:
            log.append(type(ex).__name__)
        time.sleep(2 ** k)
    return None, b'', log


def run(out, opener=urllib.request.urlopen, ws=None, pause=PAUSE):
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.mkdir(exist_ok=False)               # exclusive: an existing folder is refused untouched
    raw = out / 'raw'
    raw.mkdir(exist_ok=False)
    ws = ws or windows()
    rows, starts = [], {}
    dup_same = dup_diff = 0
    for i, (s, e) in enumerate(ws):
        status, body, log = fetch(s, e, opener)
        name = '%04d_%d.json' % (i, s)
        with open(raw / name, 'xb') as f:
            f.write(body)
        n = ''
        if status == 200:
            data = json.loads(body)
            if not isinstance(data, list):
                raise SystemExit('STOP: non-list response in %s' % name)
            n = len(data)
            for c in data:
                t = int(c[0])
                key = json.dumps(c, separators=(',', ':'))
                if t in starts:
                    if starts[t] == key:
                        dup_same += 1
                    else:
                        dup_diff += 1
                else:
                    starts[t] = key
        rows.append(dict(index=i, start=iso(s), end=iso(e), status=status, attempts='|'.join(log),
                         bytes=len(body), rows=n, sha256=hashlib.sha256(body).hexdigest(), file=name))
        if status != 200:
            print('STOP: request %d (%s) failed: %s' % (i, iso(s), '|'.join(log)))
            break
        if i % 50 == 0:
            print('%d/%d %s rows=%s' % (i + 1, len(ws), iso(s), n), flush=True)
        time.sleep(pause)
    with open(out / 'manifest.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    lo, hi = ws[0][0], ws[-1][1]
    inrange = [t for t in starts if lo <= t <= hi]
    expected = (hi - lo) // GRAN + 1
    conf = [t for t in inrange if CONF_FROM <= t <= CONF_TO]
    conf_expected = (min(CONF_TO, hi) - CONF_FROM) // GRAN + 1 if hi >= CONF_FROM else 0
    complete = len(rows) == len(ws) and all(r['status'] == 200 for r in rows)
    summary = dict(study='CCR-001', protocol='CCR-001-B-C1', stage='acquisition-only',
                   product='BTC-USD', granularity_s=GRAN, span=[iso(lo), iso(hi)],
                   requests_planned=len(ws), requests_made=len(rows), complete=complete,
                   unique_candle_starts=len(inrange), expected_slots=expected,
                   missing_slots=expected - len(inrange),
                   out_of_range_starts=len(starts) - len(inrange),
                   duplicates_identical=dup_same, duplicates_differing=dup_diff,
                   coverage_span=[iso(CONF_FROM), iso(CONF_TO)],
                   coverage_expected=conf_expected, coverage_missing=conf_expected - len(conf),
                   coverage_missing_pct=round(100 * (conf_expected - len(conf)) / conf_expected, 4)
                   if conf_expected else None,
                   prices_read=False)
    summary['integrity_flags'] = [x for x, bad in (
        ('INCOMPLETE_ACQUISITION', not complete),
        ('DUPLICATE_DIFFERING_STOP', dup_diff > 0),
        ('COVERAGE_OVER_1PCT_STOP', (summary['coverage_missing_pct'] or 0) > 1.0)) if bad]
    (out / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf8')
    h = hashlib.sha256()
    for r in rows:
        h.update(bytes.fromhex(r['sha256']))
    lines = ['%s  manifest.csv' % hashlib.sha256((out / 'manifest.csv').read_bytes()).hexdigest(),
             '%s  summary.json' % hashlib.sha256((out / 'summary.json').read_bytes()).hexdigest(),
             '%s  raw-response-chain' % h.hexdigest()]
    (out / 'SEAL.sha256').write_text('\n'.join(lines) + '\n', encoding='utf8')
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True, help='new directory outside the git repository')
    a = ap.parse_args()
    s = run(a.out)
    print(json.dumps(s, indent=2))
    print('SEAL:\n' + (Path(a.out) / 'SEAL.sha256').read_text())
    return 0 if not s['integrity_flags'] else 2


if __name__ == '__main__':
    sys.exit(main())
