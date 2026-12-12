"""PRED-001A-V independent verifier (Claude). Stdlib only. Written without reusing pred001_feasibility.py code.
Usage: python pred001a_v_verify.py 'raw(10).jsonl' pred001_feasibility.json
Checks: archive hash, trade-ID coverage vs heartbeats, maker/taker convention, clock lags,
independent row rebuild vs published rows, per-cell hit rates, BTC depth exact tests, 12-cell multiplicity.
Descriptive only. No parameters were changed or searched."""
import json, sys, hashlib, math, bisect, collections
from datetime import datetime

EXPECTED = 'd5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f'
S = ('BTC-USD', 'ETH-USD', 'SOL-USD')
P = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp()
sg = lambda x, b=0: (x > b) - (x < -b)

def binom2(h, n):  # exact two-sided binomial test at p=0.5
    if n == 0: return float('nan')
    pk = [math.comb(n, k) / 2 ** n for k in range(n + 1)]
    return min(1.0, sum(p for p in pk if p <= pk[h] * (1 + 1e-9)))

def fisher_greater(a, b, c, d):  # P(X >= a), margins fixed
    r1, c1, n = a + b, a + c, a + b + c + d
    return sum(math.comb(c1, k) * math.comb(n - c1, r1 - k) for k in range(a, min(r1, c1) + 1)) / math.comb(n, r1)

def main(raw, pubjson):
    h = hashlib.sha256(open(raw, 'rb').read()).hexdigest()
    print('sha256', h, 'MATCH' if h == EXPECTED else 'MISMATCH')
    T = {s: [] for s in S}; M = {s: {} for s in S}; HB = {s: [] for s in S}; recv = []; minlag = 1e9
    for line in open(raw, encoding='utf-8'):
        r = json.loads(line); b = r['body']; b = json.loads(b) if isinstance(b, str) else b
        if not isinstance(b, dict): continue
        ty = b.get('type')
        if ty in ('match', 'ticker', 'heartbeat', 'last_match'): recv.append(P(r['received']))
        s = b.get('product_id')
        if s not in S: continue
        rt = P(r['received'])
        if ty == 'heartbeat': HB[s].append(int(b['last_trade_id']))
        elif ty == 'match':
            tid = int(b['trade_id'])
            if tid not in M[s]:
                M[s][tid] = (rt, b['side'], float(b['price']) * float(b['size'])); minlag = min(minlag, rt - P(b['time']))
        elif ty == 'ticker':
            T[s].append((rt, P(b['time']), float(b['best_bid']), float(b['best_ask']),
                         float(b['best_bid_size']), float(b['best_ask_size']), b.get('side'), int(b.get('trade_id', -1))))
            minlag = min(minlag, rt - P(b['time']))
    t0, t1 = min(recv), max(recv)
    print('min receive-minus-exchange lag %.3f s (negative would indicate clock/causality problem)' % minlag)
    for s in S:
        ids = sorted(M[s]); opp = sum(1 for x in T[s] if x[7] in M[s] and x[6] != M[s][x[7]][1])
        print(s, 'matches', len(ids), 'internal_gaps', ids[-1] - ids[0] + 1 - len(ids),
              'first_id-1==min_hb', ids[0] - 1 == min(HB[s]), 'max_hb<=last_id', max(HB[s]) <= ids[-1],
              'ticker.side opposite match.side', opp, '/', sum(1 for x in T[s] if x[7] in M[s]))
    first = math.ceil(t0 / 60) * 60 + 30; rows = []
    for s in S:
        q = sorted((x[0], x[1], (x[2] + x[3]) / 2, (x[4] - x[5]) / (x[4] + x[5])) for x in T[s]); qt = [x[0] for x in q]
        fl = sorted((v[0], (1 if v[1] == 'sell' else -1) * v[2]) for v in M[s].values()); ft = [x[0] for x in fl]
        def snap(t):
            i = bisect.bisect_right(qt, t) - 1
            if i < 0: return None
            x = q[i]; return x if (t - x[0] <= 5 and t - x[1] <= 5) else None
        for t in range(int(first), int(t1 - 60) + 1, 60):
            a, b, c = snap(t - 30), snap(t), snap(t + 60)
            w = [v for _, v in fl[bisect.bisect_right(ft, t - 30):bisect.bisect_right(ft, t)]]
            if a and b and c and w:
                ret = 1e4 * (c[2] / b[2] - 1)
                rows.append(dict(symbol=s, flow=sum(w) / sum(map(abs, w)), depth=b[3], mom=1e4 * (b[2] / a[2] - 1),
                                 ret=ret, out=sg(ret, 1)))
    pub = json.load(open(pubjson))['rows']
    same = len(rows) == len(pub) and all(abs(r['depth'] - p['depth']) < 1e-12 and abs(r['ret'] - p['future_bp']) < 1e-9
                                         and abs(r['flow'] - p['flow']) < 1e-12 for r, p in zip(rows, pub))
    print('independent rows', len(rows), 'published', len(pub), 'identical:', same)
    feat = {'flow': lambda r: sg(r['flow']), 'depth': lambda r: sg(r['depth']), 'mom': lambda r: sg(r['mom'], 1),
            'agree': lambda r: sg(r['flow']) if sg(r['flow']) == sg(r['depth']) else 0}
    ps = []
    for s in S:
        rr = [r for r in rows if r['symbol'] == s]
        for k, f in feat.items():
            nn = [r for r in rr if f(r) != 0 and r['out'] != 0]; hh = sum(f(r) == r['out'] for r in nn)
            p = binom2(hh, len(nn)); ps.append(p); print(f'{s} {k:6s} hits {hh}/{len(nn)} non-neutral  binom p={p:.3f}')
    btc = [r for r in rows if r['symbol'] == 'BTC-USD' and r['out'] != 0]
    tab = collections.Counter((sg(r['depth']), r['out']) for r in btc)
    a, b, c, d = tab[(1, 1)], tab[(1, -1)], tab[(-1, 1)], tab[(-1, -1)]
    pf = fisher_greater(a, b, c, d)
    print('BTC depth 2x2 (+,up)(+,dn)(-,up)(-,dn):', a, b, c, d, ' always-up hits', a + c, '/', len(btc))
    print('BTC depth Fisher one-sided p=%.4f  Bonferroni x12=%.3f' % (pf, min(1, 12 * pf)))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
