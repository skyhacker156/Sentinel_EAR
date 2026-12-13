"""Synthetic-fixture tests for prop001/replay.py. Generated data only; no OP01 records.
Run from repo root: python prop001/test_replay.py"""
import json
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay as P
M = P.M
NS = M.NS
T0 = M.utc_ns(2026, 12, 12, 18, 40, 45)
DUR = 900


def build(path, mutate=None, eth_lag=0, follow=True):
    rnd = random.Random(11)
    ev = [(T0, dict(type='subscriptions', channels=[]))]
    tid = {p: 1000 * (i + 1) for i, p in enumerate(P.PRODUCTS)}
    for j, p in enumerate(P.PRODUCTS):
        ev.append((T0 + j * 10 + 1, dict(type='last_match', product_id=p, trade_id=tid[p], side='buy',
                                         price='100', size='1', time=M.iso(T0))))
        ev.append((T0 + j * 10 + 2, dict(type='ticker', product_id=p, trade_id=tid[p], best_bid='99',
                                         best_ask='101', best_bid_size='1', best_ask_size='1', time=M.iso(T0))))
    trades = []
    bursts = sorted(rnd.sample(range(30, DUR - 30), 45))
    for s in range(DUR):
        for p, rate in (('BTC-USD', 6), ('ETH-USD', 1), ('SOL-USD', 1)):
            for _ in range(rnd.randint(0, rate)):
                trades.append((T0 + s * NS + rnd.randint(1, NS - 1000), p, 0.1))
    for b in bursts:
        for _ in range(40):
            trades.append((T0 + b * NS + rnd.randint(1, NS // 2), 'BTC-USD', 1.0))
        if follow:
            for _ in range(15):
                trades.append((T0 + (b + 2) * NS + rnd.randint(1, NS // 2), 'ETH-USD', 1.0))
    for t, p, size in sorted(trades):
        tid[p] += 1
        evt = t - NS // 20
        ev.append((t + (eth_lag * NS if p == 'ETH-USD' else 0), dict(
            type='match', product_id=p, trade_id=tid[p], side='buy', price='100.00',
            size='%.4f' % size, time=M.iso(evt))))
        ev.append((t + 500 + (eth_lag * NS if p == 'ETH-USD' else 0), dict(
            type='ticker', product_id=p, trade_id=tid[p], best_bid='99.99', best_ask='100.01',
            best_bid_size='1', best_ask_size='1', time=M.iso(evt))))
    for s in range(DUR + 2):
        for j, p in enumerate(P.PRODUCTS):
            t = T0 + s * NS + j * 1000
            ev.append((t, dict(type='heartbeat', product_id=p, last_trade_id=0, sequence=1,
                               time=M.iso(t - NS // 100))))
    ev.sort(key=lambda e: e[0])
    lines = [dict(received=M.iso(T0 - NS), body=json.dumps([{'id': 'BTC-USD'}]))]
    lines += [dict(received=M.iso(r), body=json.dumps(m)) for r, m in ev]
    if mutate:
        mutate(lines)
    with open(path, 'w') as f:
        for l in lines:
            f.write(json.dumps(l) + '\n')
    return lines


def frozen_for(path, lines):
    c = dict(inventory=0, subscriptions=0, heartbeat=0, last_match=0, match=0, ticker=0)
    btc = dict(heartbeat=0, last_match=0, match=0, ticker=0)
    for l in lines:
        m = json.loads(l['body'])
        k = m['type'] if isinstance(m, dict) else 'inventory'
        c[k] += 1
        if isinstance(m, dict) and m.get('product_id') == 'BTC-USD':
            btc[k] += 1
    c['total'] = len(lines)
    btc['total'] = sum(btc.values())

    class F(M.Frozen):
        sha256 = M.sha256(path)
        counts_all = c
        counts_btc = btc
    return F


def stop(fn, text):
    try:
        fn()
    except (P.Stop, M.Stop) as e:
        assert text in str(e), e
        return
    raise AssertionError('expected STOP: ' + text)


def main():
    d = Path(tempfile.mkdtemp())
    ok = 0
    # 1 planted BTC->ETH +2 s propagation is recovered; SOL is not; integrity reported first.
    p = d / 'a.jsonl'
    L = build(p)
    integ, beh = P.run(p, d / 'o1', frozen_for(p, L))
    assert integ['status'] == 'INTEGRITY_PASS' and integ['M1_median_lag_spread_s'] < 0.01
    rows = list(__import__('csv').DictReader(open(d / 'o1' / 'profiles.csv')))
    eth = {int(r['offset_s']): r for r in rows if r['source'] == 'BTC-USD' and r['responder'] == 'ETH-USD'}
    sol = {int(r['offset_s']): r for r in rows if r['source'] == 'BTC-USD' and r['responder'] == 'SOL-USD'}
    assert eth[2]['rank_from_top'] == '1' and int(eth[2]['n_shifts']) == len(P.SHIFTS) == 482
    assert int(sol[2]['rank_from_top']) > 1
    dirs = {(x['source'], x['responder']): x for x in beh['directions']}
    assert dirs[('BTC-USD', 'ETH-USD')]['status'] == 'REPORTED'
    assert set(json.loads((d / 'o1' / 'integrity.json').read_text())) >= {'BTC-USD', 'ETH-USD', 'SOL-USD'}
    ok += 1
    # 2 hash mismatch STOP (identity, via MRS-001C checks).
    class G(frozen_for(p, L)):
        sha256 = '0' * 64
    stop(lambda: P.run(p, d / 'o2', G), 'hash mismatch'); ok += 1
    # 3 ETH trade-ID gap STOP (M3), no outputs written.
    def gap(ls):
        for l in ls[1:]:
            m = json.loads(l['body'])
            if m.get('product_id') == 'ETH-USD' and m['type'] in ('match', 'ticker') and m['trade_id'] == 2100:
                m['trade_id'] = 2999999
                l['body'] = json.dumps(m)
    p3 = d / 'gap.jsonl'
    L3 = build(p3, gap)
    stop(lambda: P.run(p3, d / 'o3', frozen_for(p3, L3)), 'M3')
    assert not (d / 'o3').exists(); ok += 1
    # 4 differing receipt lag across products STOP (M1).
    p4 = d / 'lag.jsonl'
    L4 = build(p4, eth_lag=2)
    stop(lambda: P.run(p4, d / 'o4', frozen_for(p4, L4)), 'M1'); ok += 1
    # 5 chained merge: a continuous 30 s burst yields one onset.
    x = [0.0] * 200
    for t in range(50, 80):
        x[t] = 10.0
    thr, on = P.onsets(x)
    assert on == [50], on; ok += 1
    # 6 coverage STOP below 20 onsets.
    row, rows = P.direction('A', 'B', x, [1.0] * 200)
    assert row['status'] == 'STOP_COVERAGE' and rows == []; ok += 1
    # 7 circular shift identity: shift 0 equals aligned profile; shift n equals shift 0.
    y = [float(i % 7) for i in range(100)]
    assert P.profile([10, 40], y, 0) == P.profile([10, 40], y, 100); ok += 1
    # 8 fixed constants.
    assert list(P.OFFSETS) == list(range(-5, 6)) and P.TOP == 0.95 and P.MERGE == 10 and P.MIN_ONSETS == 20
    assert M.Frozen.sha256.startswith('d5076ef34e28'); ok += 1
    print('PASS %d/8 (synthetic fixture only; no OP01 data)' % ok)


if __name__ == '__main__':
    main()
