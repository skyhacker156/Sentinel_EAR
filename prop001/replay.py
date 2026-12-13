"""PROP-001 bounded exploratory replay: OP01 only, BTC-USD with ETH-USD and SOL-USD,
1 s exchange-time bins. Plan: ../PROP-001.md as amended by ../PROP-001A.md.
Integrity findings are written before, and separately from, behavioral findings.

Usage (founder-local, offline, stdlib only, Python >= 3.8, run from repo root):
    py -3 prop001\\replay.py --archive "PATH\\raw(10).jsonl" --out prop001\\results --founder-reuse-permission PROP-001

Descriptive only: no causality, identity, AI involvement, prediction or profitability.
"""
import argparse
import csv
import json
from pathlib import Path
import importlib.util
import statistics as st
import sys

_spec = importlib.util.spec_from_file_location(
    'mrs001c_replay', Path(__file__).resolve().parent.parent / 'mrs001c' / 'replay.py')
M = importlib.util.module_from_spec(_spec)   # MRS-001C identity checks (hash, counts, keys, order, UTC)
_spec.loader.exec_module(M)

NS = M.NS
LEADER = 'BTC-USD'
FOLLOWERS = ('ETH-USD', 'SOL-USD')
PRODUCTS = (LEADER,) + FOLLOWERS
OFFSETS = range(-5, 6)              # response offsets, seconds
SHIFTS = [k for k in range(-300, 301) if abs(k) >= 60]   # circular-shift baseline
TOP = 0.95                          # disturbance = bins at or above 95th percentile
MERGE = 10                          # onsets < 10 s after previous onset are dropped
MIN_ONSETS = 20
OFFSET_SPREAD_MAX = 1 * NS          # M1 STOP: median lag difference across products
GAP_FLAG = 2 * NS                   # M3 reporting threshold


class Stop(Exception):
    pass


def records(path):
    """Second pass (after MRS identity checks): noninitial matches and heartbeats of the 3 products."""
    out = {p: dict(match=[], heartbeat=[]) for p in PRODUCTS}
    allrecv = []
    with open(path, 'rb') as f:
        for i, line in enumerate(f):
            o = json.loads(line)
            b = o.get('body')
            m = json.loads(b) if isinstance(b, str) else b
            if not isinstance(m, dict) or m.get('type') not in M.WS_TYPES:
                continue
            recv = M.ns(o['received'])
            allrecv.append(recv)
            p, k = m.get('product_id'), m['type']
            if p in out and k in ('match', 'heartbeat'):
                r = dict(i=i, recv=recv, time=M.ns(m['time']))
                if k == 'match':
                    r.update(tid=int(m['trade_id']), usd=float(M.dec(m['price']) * M.dec(m['size'])))
                    if r['usd'] <= 0:
                        raise Stop('nonpositive match notional %s line %d' % (p, i + 1))
                out[p][k].append(r)
    return out, allrecv


def q(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(p * (len(xs) - 1) + 0.5))]


def integrity(rec, allrecv):
    res = {}
    for p in PRODUCTS:
        ms, hb = rec[p]['match'], rec[p]['heartbeat']
        ids = [r['tid'] for r in ms]
        if any(b != a + 1 for a, b in zip(ids, ids[1:])):
            raise Stop('M3: nonconsecutive trade IDs in file order for ' + p)
        lag = [(r['recv'] - r['time']) / NS for r in ms]
        same = sum(1 for a, b in zip(ms, ms[1:]) if a['time'] == b['time'])
        hgap = [(b['recv'] - a['recv']) for a, b in zip(hb, hb[1:])]
        res[p] = dict(matches=len(ms), heartbeats=len(hb),
                      lag_s=dict(median=st.median(lag), p05=q(lag, .05), p95=q(lag, .95),
                                 min=min(lag), max=max(lag)),
                      lag_outside_0_5s=sum(1 for x in lag if not 0 <= x <= 5),
                      consecutive_same_exchange_time=same,
                      heartbeat_receipt_gaps_over_2s=sum(1 for g in hgap if g > GAP_FLAG),
                      max_heartbeat_receipt_gap_s=max(hgap) / NS if hgap else None)
    meds = [res[p]['lag_s']['median'] for p in PRODUCTS]
    res['M1_median_lag_spread_s'] = max(meds) - min(meds)
    if res['M1_median_lag_spread_s'] * NS > OFFSET_SPREAD_MAX:
        raise Stop('M1: median receipt-exchange lag differs across products by > 1 s')
    lt = set(r['time'] for r in rec[LEADER]['match'])
    res['M2_cross_product_identical_exchange_time'] = {
        f: sum(1 for r in rec[f]['match'] if r['time'] in lt) for f in FOLLOWERS}
    gaps = [b - a for a, b in zip(allrecv, allrecv[1:])]
    res['M3_all_record_receipt_gaps_over_2s'] = sum(1 for g in gaps if g > GAP_FLAG)
    res['M3_max_all_record_receipt_gap_s'] = max(gaps) / NS
    return res


def window(rec):
    w0 = max(rec[p]['heartbeat'][0]['time'] for p in PRODUCTS)
    w1 = min(rec[p]['heartbeat'][-1]['time'] for p in PRODUCTS)
    a, b = -(-w0 // NS), w1 // NS          # whole exchange seconds [a, b)
    if b - a < 2 * max(SHIFTS) + 60:
        raise Stop('window too short for the circular-shift baseline')
    return a, b


def bins(ms, a, b):
    x = [0.0] * (b - a)
    for r in ms:
        s = r['time'] // NS
        if a <= s < b:
            x[s - a] += r['usd']
    return x


def onsets(x):
    thr = q(x, TOP)
    if thr <= 0:
        thr = min(v for v in x if v > 0)
    out, prev = [], None                    # prev = last exceedance (chained merge)
    for t, v in enumerate(x):
        if v < thr:
            continue
        if (prev is None or t - prev >= MERGE) and t + min(OFFSETS) >= 0 and t + max(OFFSETS) < len(x):
            out.append(t)
        prev = t
    return thr, out


def profile(on, y, shift=0):
    n = len(y)
    return [sum(y[(t + k - shift) % n] for t in on) / len(on) for k in OFFSETS]


def direction(src, dst, x, y):
    thr, on = onsets(x)
    row = dict(source=src, responder=dst, threshold_usd=thr, onsets=len(on))
    if len(on) < MIN_ONSETS:
        row['status'] = 'STOP_COVERAGE'
        return row, []
    base = sum(y) / len(y)
    al = profile(on, y)
    sh = [profile(on, y, s) for s in SHIFTS]
    rows = []
    for j, k in enumerate(OFFSETS):
        null = sorted(p[j] for p in sh)
        rows.append(dict(source=src, responder=dst, offset_s=k, aligned_mean_usd=al[j],
                         aligned_over_session_mean=al[j] / base if base else '',
                         shifted_min=null[0], shifted_median=st.median(null), shifted_max=null[-1],
                         rank_from_top=1 + sum(1 for v in null if v > al[j]),
                         ties=sum(1 for v in null if v == al[j]), n_shifts=len(null)))
    row['status'] = 'REPORTED'
    return row, rows


def run(archive, out, frozen=M.Frozen):
    digest, _, _, _ = M.load(archive, frozen)          # identity STOPs
    rec, allrecv = records(archive)
    integ = integrity(rec, allrecv)
    a, b = window(rec)
    x = {p: bins(rec[p]['match'], a, b) for p in PRODUCTS}
    out.mkdir(parents=True, exist_ok=False)
    integ.update(study='PROP-001', archive_sha256=digest, window_start=M.iso(a * NS),
                 window_end=M.iso(b * NS), window_seconds=b - a, status='INTEGRITY_PASS')
    (out / 'integrity.json').write_text(json.dumps(integ, indent=2), encoding='utf8')
    summary, prof = [], []
    for f in FOLLOWERS:
        for s, d in ((LEADER, f), (f, LEADER)):            # B2/B3 and B4 reverse
            row, rows = direction(s, d, x[s], x[d])
            summary.append(row)
            prof += rows
    with (out / 'profiles.csv').open('w', newline='', encoding='utf8') as fh:
        cols = ['source', 'responder', 'offset_s', 'aligned_mean_usd', 'aligned_over_session_mean',
                'shifted_min', 'shifted_median', 'shifted_max', 'rank_from_top', 'ties', 'n_shifts']
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(prof)
    beh = dict(study='PROP-001', bin_s=1, clock='exchange', offsets=list(OFFSETS),
               shifts='all integers 60<=|k|<=300', directions=summary, activation='NONE',
               scope='one reused 15-minute session, one cluster; descriptive synchronization only; '
                     'offset 0 cannot separate propagation from common shocks or batching; '
                     'no causality, identity, AI involvement, prediction or profitability')
    (out / 'behavior.json').write_text(json.dumps(beh, indent=2), encoding='utf8')
    names = ['integrity.json', 'behavior.json', 'profiles.csv']
    sums = ''.join('%s  %s\n' % (M.sha256(out / n), n) for n in names)
    sums += '%s  ../replay.py\n' % M.sha256(Path(__file__))
    (out / 'SHA256SUMS.txt').write_text(sums, encoding='utf8')
    return integ, beh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--founder-reuse-permission', required=True)
    a = ap.parse_args()
    if a.founder_reuse_permission != 'PROP-001':
        print('STOP: founder reuse permission not confirmed')
        return 3
    try:
        integ, beh = run(a.archive, a.out)
    except (Stop, M.Stop) as e:
        print('STOP:', e)
        return 2
    print('integrity: PASS; median lag spread %.3f s' % integ['M1_median_lag_spread_s'])
    for d in beh['directions']:
        print(d['source'], '->', d['responder'], d['status'], 'onsets', d['onsets'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
