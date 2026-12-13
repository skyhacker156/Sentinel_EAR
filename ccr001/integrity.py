"""Offline C2 integrity stage. Caller supplies an independently recorded seal digest."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path

import acquire as acq


class Stop(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Stop(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def valid(row):
    if len(row) != 6 or not all(type(x) in (int, float) and math.isfinite(x) and x > 0
                                for x in row[1:]):
        return False
    _, low, high, op, close, _ = row
    return low <= min(op, close) and high >= max(op, close)


def candles(rows):
    seen, prices = {}, {}
    duplicates = invalid = outside = 0
    for row in rows:
        require(isinstance(row, list) and row and type(row[0]) is int
                and row[0] % acq.GRAN == 0, 'invalid timestamp')
        t = row[0]
        key = json.dumps(row, separators=(',', ':'))
        if t in seen:
            require(seen[t] == key, 'differing duplicates')
            duplicates += 1
            continue
        seen[t] = key
        if not acq.START <= t < acq.END:
            outside += 1
        elif valid(row):
            prices[t] = (row[3], row[4])
        else:
            invalid += 1
    expected = (acq.CONF_TO - acq.CONF_FROM) // acq.GRAN + 1
    missing = expected - sum(acq.CONF_FROM <= t <= acq.CONF_TO for t in prices)
    report = dict(duplicates_identical=duplicates, duplicates_differing=0,
                  invalid=invalid, outside=outside, missing_including_invalid=
                  (acq.END - acq.START) // acq.GRAN - len(prices),
                  coverage_expected=expected, coverage_missing=missing)
    return report, prices


def inspect_archive(folder, seal_sha256):
    """Return integrity first. No event logic. Fail closed on any malformed input."""
    folder = Path(folder)
    seal = (folder / 'SEAL.sha256').read_bytes()
    require(digest(seal) == seal_sha256, 'external seal mismatch')
    manifest = (folder / 'manifest.csv').read_bytes()
    summary = (folder / 'summary.json').read_bytes()
    lines = seal.decode().splitlines()
    require(len(lines) == 3 and lines[:2] == [digest(manifest)+'  manifest.csv',
                                               digest(summary)+'  summary.json'], 'metadata hash')
    s = json.loads(summary)
    plan = acq.windows()
    require(s['protocol'] == 'CCR-001-B-C2' and s['product'] == 'BTC-USD'
            and s['granularity_s'] == 900 and s['complete'] is True
            and s['integrity_flags'] == [] and s['duplicates_differing'] == 0
            and s['requests_planned'] == s['requests_made'] == len(plan), 'summary STOP')
    files = list(csv.DictReader(io.StringIO(manifest.decode())))
    require(len(files) == len(plan), 'manifest length')
    chain = hashlib.sha256()

    def records():
        for i, ((start, end), f) in enumerate(zip(plan, files)):
            name = '%04d_%d.json' % (i, start)
            require((f['index'], f['start'], f['end'], f['status'], f['file']) ==
                    (str(i), acq.iso(start), acq.iso(end), '200', name), 'manifest window')
            data = (folder / 'raw' / name).read_bytes()
            require(digest(data) == f['sha256'] and len(data) == int(f['bytes']), 'response hash')
            chain.update(bytes.fromhex(f['sha256']))
            rows = json.loads(data)
            require(isinstance(rows, list) and len(rows) == int(f['rows']), 'response rows')
            yield from rows

    report, prices = candles(records())
    require(lines[2] == chain.hexdigest()+'  raw-response-chain', 'response chain')
    require(report['duplicates_identical'] == s['duplicates_identical']
            and report['missing_including_invalid'] == s['missing_slots'] + report['invalid'],
            'inventory mismatch')
    report.update(seal=seal_sha256, manifest=digest(manifest), summary=digest(summary),
                  chain=chain.hexdigest(), protocol=s['protocol'])
    require(100 * report['coverage_missing'] <= report['coverage_expected'],
            f'coverage STOP {report}')
    return report, prices
