"""Synthetic-fixture tests for replay.py. Fixture is generated, not OP01; no market data.
Run: python mrs001c/test_replay.py"""
import json
from pathlib import Path
import random
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).parent))
import replay as R

NS = R.NS
T0 = R.utc_ns(2026, 12, 12, 18, 40, 50)


def ts(t):
    return R.iso(t)


def build(path, mutate=None, all_sell=False):
    rnd = random.Random(7)
    lines = [dict(received=ts(T0 - NS), body=json.dumps([{'id': 'BTC-USD'}]))]
    ev = [(T0, dict(type='subscriptions', channels=[]))]
    tid, price = 1000, 100000.0
    ev.append((T0 + 1000, dict(type='last_match', product_id='BTC-USD', trade_id=tid, side='buy',
                                price='%.2f' % price, size='0.1', time=ts(T0))))
    ev.append((T0 + 2000, dict(type='ticker', product_id='BTC-USD', trade_id=tid, best_bid='99999.99',
                                best_ask='100000.01', best_bid_size='1', best_ask_size='1', time=ts(T0))))
    t = T0 + NS // 10
    end = R.utc_ns(2026, 12, 12, 18, 55, 10)
    nexthb = T0 + NS // 2
    while t < end:
        while nexthb <= t:
            ev.append((nexthb, dict(type='heartbeat', product_id='BTC-USD', last_trade_id=tid,
                                    sequence=1, time=ts(nexthb - NS // 100))))
            nexthb += NS
        tid += 1
        minute = (t - T0) // (60 * NS)
        bias = 0.8 if all_sell or minute % 2 == 0 else 0.2
        side = 'sell' if rnd.random() < bias else 'buy'
        price += (1 if side == 'sell' else -1) * rnd.random() * 2
        evt = t - NS // 50
        ev.append((t, dict(type='match', product_id='BTC-USD', trade_id=tid, side=side,
                           price='%.2f' % price, size='%.4f' % (0.01 + rnd.random()), time=ts(evt))))
        ev.append((t + 1000, dict(type='ticker', product_id='BTC-USD', trade_id=tid,
                                  best_bid='%.2f' % (price - 0.01), best_ask='%.2f' % (price + 0.01),
                                  best_bid_size='%.3f' % rnd.random(), best_ask_size='%.3f' % (0.1 + rnd.random()),
                                  time=ts(evt))))
        t += NS * 3 // 10
    for recv, msg in ev:
        lines.append(dict(received=ts(recv), body=json.dumps(msg)))
    if mutate:
        mutate(lines)
    with open(path, 'w') as f:
        for l in lines:
            f.write(json.dumps(l) + '\n')
    return lines


def frozen_for(path, lines):
    kinds = [json.loads(l['body']) for l in lines]
    c = dict(inventory=0, subscriptions=0, heartbeat=0, last_match=0, match=0, ticker=0)
    for k in kinds:
        c[k['type'] if isinstance(k, dict) else 'inventory'] += 1
    btc = {k: v for k, v in c.items() if k not in ('inventory', 'subscriptions')}
    btc['total'] = sum(btc.values())
    c['total'] = len(lines)

    class F(R.Frozen):
        sha256 = R.sha256(path)
        counts_all = c
        counts_btc = btc
    return F


def expect_stop(fn, text):
    try:
        fn()
    except R.Stop as e:
        assert text in str(e), e
        return
    raise AssertionError('no STOP: ' + text)


def main():
    d = Path(tempfile.mkdtemp())
    ok = 0
    # 1 clean fixture: 14 accepted, scored, independent recomputation.
    p = d / 'clean.jsonl'
    lines = build(p)
    F = frozen_for(p, lines)
    res = R.run(p, d / 'o1', F)
    assert res['blocks'] == 14 and res['accepted'] == 14 and res['status'] == 'SCORED', res
    rows = list(__import__('csv').DictReader(open(d / 'o1' / 'blocks.csv')))
    S = R.utc_ns(2026, 12, 12, 18, 43)
    num = den = 0.0
    last = {}
    for l in lines[1:]:
        m = json.loads(l['body'])
        rv = R.ns(l['received'])
        if m['type'] == 'match' and S <= rv < S + 30 * NS:
            w = float(m['price']) * float(m['size'])
            num += (1 if m['side'] == 'sell' else -1) * w
            den += w
        if m['type'] == 'ticker' and m['trade_id'] != 1000:
            for name, B in (('S', S), ('C', S + 30 * NS), ('E', S + 60 * NS)):
                if rv < B:
                    last[name] = (float(m['best_bid']) + float(m['best_ask'])) / 2
    assert abs(float(rows[2]['P']) - num / den) < 1e-12
    assert abs(float(rows[2]['R_bp']) - 1e4 * (last['E'] / last['C'] - 1)) < 1e-9
    P = [float(r['P']) for r in rows]
    Rb = [float(r['R_bp']) for r in rows]
    mp, mr = sum(P) / 14, sum(Rb) / 14
    slope = sum((a - mp) * (b - mr) for a, b in zip(P, Rb)) / sum((a - mp) ** 2 for a in P)
    assert abs(float(res['slope_bp_per_unit_P']) - slope) < 1e-9
    assert res['P_pos'] >= 2 and res['P_neg'] >= 2
    ok += 1
    # 2 hash mismatch STOP.
    class G(F):
        sha256 = '0' * 64
    expect_stop(lambda: R.run(p, d / 'o2', G), 'hash mismatch'); ok += 1
    # 3 count mismatch STOP.
    class H(F):
        counts_btc = dict(F.counts_btc, match=F.counts_btc['match'] + 1)
    expect_stop(lambda: R.run(p, d / 'o3', H), 'count mismatch'); ok += 1
    # 4 local lag failure excludes only that block, reason logged.
    def lag(ls):
        for l in ls[1:]:
            m = json.loads(l['body'])
            if m['type'] == 'match' and R.utc_ns(2026, 12, 12, 18, 45, 10) <= R.ns(l['received']):
                m['time'] = ts(R.ns(l['received']) - 6 * NS)
                l['body'] = json.dumps(m)
                break
    p4 = d / 'lag.jsonl'
    l4 = build(p4, lag)
    r4 = R.run(p4, d / 'o4', frozen_for(p4, l4))
    rows4 = list(__import__('csv').DictReader(open(d / 'o4' / 'blocks.csv')))
    bad = [r for r in rows4 if r['accepted'] == 'False']
    assert len(bad) == 1 and bad[0]['start'].startswith('2026-12-12T18:45') and 'lag match' in bad[0]['reasons']
    assert r4['accepted'] == 13
    ok += 1
    # 5 nonconsecutive BTC match id STOP.
    def gap(ls):
        for l in ls[1:]:
            m = json.loads(l['body'])
            if m['type'] in ('match', 'ticker') and m['trade_id'] == 1500:
                m['trade_id'] = 99999
                l['body'] = json.dumps(m)
    p5 = d / 'gap.jsonl'
    l5 = build(p5, gap)
    expect_stop(lambda: R.run(p5, d / 'o5', frozen_for(p5, l5)), 'nonconsecutive BTC match'); ok += 1
    # 6 decreasing receipt STOP.
    def swap(ls):
        ls[100], ls[101] = ls[101], ls[100]
    p6 = d / 'order.jsonl'
    l6 = build(p6, swap)
    expect_stop(lambda: R.run(p6, d / 'o6', frozen_for(p6, l6)), 'decreasing receipt'); ok += 1
    # 7 ambiguous timestamp STOP.
    def naive(ls):
        ls[50]['received'] = ls[50]['received'].rstrip('Z')
    p7 = d / 'naive.jsonl'
    l7 = build(p7, naive)
    expect_stop(lambda: R.run(p7, d / 'o7', frozen_for(p7, l7)), 'ambiguous UTC'); ok += 1
    # 8 coverage STOP: one pressure sign only -> no P/R columns published.
    p8 = d / 'sell.jsonl'
    l8 = build(p8, all_sell=True)
    r8 = R.run(p8, d / 'o8', frozen_for(p8, l8))
    hdr = open(d / 'o8' / 'blocks.csv').readline()
    assert r8['status'] == 'STOP_COVERAGE' and 'R_bp' not in hdr and 'slope_bp_per_unit_P' not in r8
    ok += 1
    # 9 heartbeat last_trade_id mismatch excludes the block.
    def hb(ls):
        for l in ls[1:]:
            m = json.loads(l['body'])
            if m['type'] == 'heartbeat' and R.utc_ns(2026, 12, 12, 18, 50, 20) <= R.ns(l['received']):
                m['last_trade_id'] -= 1
                l['body'] = json.dumps(m)
                break
    p9 = d / 'hb.jsonl'
    l9 = build(p9, hb)
    R.run(p9, d / 'o9', frozen_for(p9, l9))
    rows9 = list(__import__('csv').DictReader(open(d / 'o9' / 'blocks.csv')))
    bad = [r for r in rows9 if r['accepted'] == 'False']
    assert len(bad) == 1 and bad[0]['start'].startswith('2026-12-12T18:50') and 'mismatch' in bad[0]['reasons']
    ok += 1
    # 10 production Frozen constants unchanged.
    assert R.Frozen.sha256.startswith('d5076ef34e28') and R.Frozen.blocks == 14
    assert R.Frozen.counts_all['total'] == 58628 and R.Frozen.counts_btc['total'] == 17855
    ok += 1
    print('PASS %d/10 (synthetic fixture only; no OP01 data)' % ok)


if __name__ == '__main__':
    main()
