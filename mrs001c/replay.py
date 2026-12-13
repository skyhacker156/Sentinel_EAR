"""MRS-001C bounded offline descriptive replay under frozen MRS-001B
(9ce701fce1b0c791ab01f7ea555544e6cd842277).

Usage (founder-local, offline, stdlib only, Python >= 3.8):
    python mrs001c/replay.py --archive "PATH\\raw(10).jsonl" --out NEW_DIR --founder-reuse-permission MRS-001C

Every rule below is fixed by MRS-001B. There are no tunable parameters, no
alternative windows and no network access. The archive is never modified,
repaired, sorted or copied. Outputs are derived block rows only.
"""
import argparse
import calendar
import csv
from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import re
import sys
import time

getcontext().prec = 60
FREEZE = '9ce701fce1b0c791ab01f7ea555544e6cd842277'
NS = 1_000_000_000
LAG_MAX = 5 * NS
HB_GAP_MAX = 5 * NS
PRODUCT = 'BTC-USD'


class Frozen:
    """MRS-001B identity and structure. Only tests may substitute a fixture."""
    sha256 = 'd5076ef34e28b2ae092a45d00ec59c2fe27ab6b8101eec0e7aa195d5cd7f2c4f'
    counts_all = dict(inventory=1, subscriptions=1, heartbeat=30498, last_match=34,
                      match=14030, ticker=14064, total=58628)
    counts_btc = dict(heartbeat=897, last_match=1, match=8478, ticker=8479, total=17855)
    day = (2026, 12, 12)
    first_start = (18, 41)
    blocks = 14                      # fourteen-block maximum, single session


class Stop(Exception):
    pass


TS = re.compile(r'^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,9}))?(?:Z|\+00:00)$')


def ns(value):
    """Exact integer UTC nanoseconds; anything not explicit UTC is ambiguous."""
    m = TS.match(value) if isinstance(value, str) else None
    if not m:
        raise Stop('ambiguous UTC timestamp: %r' % (value,))
    y, mo, d, h, mi, s, frac = m.groups()
    whole = calendar.timegm((int(y), int(mo), int(d), int(h), int(mi), int(s), 0, 0, 0))
    return whole * NS + int((frac or '').ljust(9, '0') or 0)


def utc_ns(y, mo, d, h, mi, s=0):
    return calendar.timegm((y, mo, d, h, mi, s, 0, 0, 0)) * NS


def iso(t):
    s, f = divmod(t, NS)
    return time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(s)) + '.%09dZ' % f


def dec(x):
    d = Decimal(str(x))
    if not d.is_finite():
        raise ValueError
    return d


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


WS_TYPES = ('subscriptions', 'heartbeat', 'last_match', 'match', 'ticker')


def load(path, frozen):
    """Parse once in file order; global STOP on any identity/structure failure."""
    digest = sha256(path)
    if digest != frozen.sha256:
        raise Stop('archive hash mismatch: %s' % digest)
    recs, counts, btc = [], dict.fromkeys(frozen.counts_all, 0), dict.fromkeys(frozen.counts_btc, 0)
    prev_recv = None
    with open(path, 'rb') as f:
        for i, line in enumerate(f):
            counts['total'] += 1
            try:
                outer = json.loads(line)
                body = outer.get('body')
                msg = json.loads(body) if isinstance(body, str) else body
            except Exception:
                raise Stop('parse failure at line %d' % (i + 1))
            kind = msg.get('type') if isinstance(msg, dict) else None
            if kind not in WS_TYPES:
                counts['inventory'] += 1
                if 'received' in outer:
                    recv = ns(outer['received'])
                    if prev_recv is not None and recv < prev_recv:
                        raise Stop('decreasing receipt order at line %d' % (i + 1))
                    prev_recv = recv
                continue
            recv = ns(outer.get('received'))
            if prev_recv is not None and recv < prev_recv:
                raise Stop('decreasing receipt order at line %d' % (i + 1))
            prev_recv = recv
            counts[kind] += 1
            r = dict(i=i, kind=kind, recv=recv, msg=msg, product=msg.get('product_id'))
            if kind != 'subscriptions':
                r['time'] = ns(msg.get('time'))
            if r['product'] == PRODUCT:
                btc[kind] += 1
            recs.append(r)
    btc['total'] = sum(v for k, v in btc.items() if k != 'total')
    if counts != frozen.counts_all or btc != frozen.counts_btc:
        raise Stop('count mismatch: all=%s btc=%s' % (counts, btc))
    # Ticker keys must equal the disjoint union of match and initialization keys.
    key = lambda r: (r['product'], int(r['msg']['trade_id']))
    mk = [key(r) for r in recs if r['kind'] == 'match']
    ik = [key(r) for r in recs if r['kind'] == 'last_match']
    tk = [key(r) for r in recs if r['kind'] == 'ticker']
    if (len(set(mk)) != len(mk) or len(set(ik)) != len(ik) or len(set(tk)) != len(tk)
            or set(mk) & set(ik) or set(tk) != set(mk) | set(ik)):
        raise Stop('ticker key reconciliation mismatch')
    init = set(ik)
    last = None
    for r in recs:
        if r['product'] == PRODUCT and r['kind'] == 'match':
            tid = int(r['msg']['trade_id'])
            if last is not None and tid != last + 1:
                raise Stop('nonconsecutive BTC match IDs in file order: %s -> %s' % (last, tid))
            last = tid
        if r['kind'] == 'ticker':
            r['initial'] = key(r) in init
    return digest, counts, btc, [r for r in recs if r['product'] == PRODUCT]


def lag_ok(r):
    return 0 <= r['recv'] - r['time'] <= LAG_MAX


def sign(x):
    return (x > 0) - (x < 0)


def band(x, half):
    if x > half:
        return 'aligned'
    if x < -half:
        return 'contradictory'
    return None


def block(btc, S):
    C, E = S + 30 * NS, S + 60 * NS
    why = []
    hbs = [r for r in btc if r['kind'] == 'heartbeat']
    ids = [r for r in btc if r['kind'] in ('match', 'last_match')]
    # Window lag rule: BTC matches, tickers and heartbeats received in [S,E).
    for r in btc:
        if S <= r['recv'] < E and r['kind'] in ('match', 'ticker', 'heartbeat') and not lag_ok(r):
            why.append('lag %s line %d' % (r['kind'], r['i'] + 1))
    # Heartbeat bracketing and reconciliation.
    brackets = []
    for B in (S, C, E):
        before = [h for h in hbs if h['recv'] < B]
        after = [h for h in hbs if h['recv'] >= B]
        if not before or not after:
            why.append('heartbeat bracket missing at %s' % iso(B))
        else:
            brackets.append((before[-1], after[0]))
    if len(brackets) == 3:
        lo, hi = brackets[0][0], brackets[2][1]
        chain = [h for h in hbs if lo['i'] <= h['i'] <= hi['i']]
        for a, b in zip(chain, chain[1:]):
            if b['recv'] - a['recv'] > HB_GAP_MAX:
                why.append('heartbeat gap > 5 s before line %d' % (b['i'] + 1))
            if int(b['msg']['last_trade_id']) < int(a['msg']['last_trade_id']):
                why.append('heartbeat last_trade_id decreased at line %d' % (b['i'] + 1))
        for h in chain:
            if not lag_ok(h):
                why.append('lag supporting heartbeat line %d' % (h['i'] + 1))
            prior = [m for m in ids if m['i'] < h['i']]
            if not prior or int(h['msg']['last_trade_id']) != int(prior[-1]['msg']['trade_id']):
                why.append('heartbeat last_trade_id mismatch line %d' % (h['i'] + 1))
    # As-of quotes.
    q = {}
    for name, B in (('S', S), ('C', C), ('E', E)):
        cand = [t for t in btc if t['kind'] == 'ticker' and not t['initial'] and t['recv'] < B]
        if not cand:
            why.append('no quote before %s' % name)
            continue
        t = cand[-1]
        m = t['msg']
        try:
            bid, ask = dec(m['best_bid']), dec(m['best_ask'])
            bs, as_ = dec(m['best_bid_size']), dec(m['best_ask_size'])
        except Exception:
            why.append('quote %s invalid fields' % name)
            continue
        if not 0 <= B - t['time'] <= LAG_MAX:
            why.append('quote %s event age outside 0-5 s' % name)
        if not lag_ok(t):
            why.append('lag supporting quote %s' % name)
        if not (0 < bid < ask):
            why.append('quote %s not 0 < bid < ask' % name)
        if bs < 0 or as_ < 0 or bs + as_ <= 0:
            why.append('quote %s sizes invalid' % name)
        tid = int(m['trade_id'])
        pair = [r for r in btc if r['kind'] == 'match' and int(r['msg']['trade_id']) == tid and r['recv'] < B]
        if not pair:
            why.append('quote %s lacks matching BTC match before boundary' % name)
        elif not lag_ok(pair[0]):
            why.append('lag supporting match for quote %s' % name)
        q[name] = dict(tid=tid, time=t['time'], bid=bid, ask=ask, bs=bs, as_=as_,
                       mid=(ask + bid) / 2, spread=ask - bid)
    if len(q) == 3:
        if not q['S']['tid'] < q['C']['tid'] < q['E']['tid']:
            why.append('quote trade IDs not distinct increasing')
        if not q['C']['time'] > S:
            why.append('C quote event not after S')
        if not q['E']['time'] > C:
            why.append('E quote event not after C')
    # Pressure over [S,C).
    num = den = Decimal(0)
    n = 0
    for r in btc:
        if r['kind'] == 'match' and S <= r['recv'] < C:
            m = r['msg']
            try:
                p, s = dec(m['price']), dec(m['size'])
            except Exception:
                why.append('match invalid price/size line %d' % (r['i'] + 1))
                continue
            if p <= 0 or s <= 0:
                why.append('match nonpositive price/size line %d' % (r['i'] + 1))
                continue
            side = {'sell': 1, 'buy': -1}.get(m.get('side'))
            if side is None:
                why.append('match unknown side line %d' % (r['i'] + 1))
                continue
            num += side * p * s
            den += p * s
            n += 1
    if den <= 0:
        why.append('zero gross turnover')
    row = dict(start=iso(S), accepted=not why, reasons='; '.join(why), matches=n, turnover_usd=den)
    if why:
        return row
    P = num / den
    mS, mC, mE = q['S']['mid'], q['C']['mid'], q['E']['mid']
    dS, dC = q['S']['spread'], q['C']['spread']
    R = 10000 * (mE / mC - 1)
    M = 10000 * (mC / mS - 1)
    sp = sign(P)
    simul = delayed = 'unclassified'
    if sp:
        simul = band(sp * (mC - mS), dS / 2) or 'compatible_with_absorption'
        delayed = band(sp * (mE - mC), dC / 2) or 'muted'
    sm, sr = sign(M), sign(R)
    row.update(P=P, R_bp=R, M_bp=M, mid_S=mS, mid_C=mC, mid_E=mE, spread_S=dS, spread_C=dC,
               bid_size_S=q['S']['bs'], ask_size_S=q['S']['as_'],
               size_imbalance_S=(q['S']['bs'] - q['S']['as_']) / (q['S']['bs'] + q['S']['as_']),
               simultaneous=simul, delayed=delayed,
               momentum_vs_R='neutral' if sm == 0 or sr == 0 else ('agree' if sm == sr else 'disagree'),
               quote_tids='%d/%d/%d' % (q['S']['tid'], q['C']['tid'], q['E']['tid']))
    return row


def score(rows):
    acc = [r for r in rows if r['accepted']]
    pos = sum(1 for r in acc if r['P'] > 0)
    neg = sum(1 for r in acc if r['P'] < 0)
    out = dict(accepted=len(acc), excluded=len(rows) - len(acc), P_pos=pos, P_neg=neg,
               P_zero=len(acc) - pos - neg)
    if not acc:
        out['status'] = 'STOP_COVERAGE'
        return out
    mp = sum(r['P'] for r in acc) / len(acc)
    sxx = sum((r['P'] - mp) ** 2 for r in acc)
    if pos < 2 or neg < 2 or sxx == 0:
        out['status'] = 'STOP_COVERAGE'
        return out
    mr = sum(r['R_bp'] for r in acc) / len(acc)
    slope = sum((r['P'] - mp) * (r['R_bp'] - mr) for r in acc) / sxx
    out.update(status='SCORED', mean_R_bp=mr, mean_P=mp, slope_bp_per_unit_P=slope,
               intercept_bp=mr - slope * mp,
               slope_sign={1: 'positive', -1: 'negative', 0: 'zero'}[sign(slope)])
    for k in ('simultaneous', 'delayed', 'momentum_vs_R'):
        tally = {}
        for r in acc:
            tally[r[k]] = tally.get(r[k], 0) + 1
        out[k + '_counts'] = tally
    return out


def run(archive, out, frozen=Frozen):
    digest, counts, btcc, btc = load(archive, frozen)
    y, mo, d = frozen.day
    h, mi = frozen.first_start
    assert frozen.blocks <= 14
    starts = [utc_ns(y, mo, d, h, mi) + k * 60 * NS for k in range(frozen.blocks)]
    rows = [block(btc, S) for S in starts]
    summary = score(rows)
    stopped = summary['status'] == 'STOP_COVERAGE'
    out.mkdir(parents=True, exist_ok=False)
    cov = ['start', 'accepted', 'reasons', 'matches', 'turnover_usd']
    full = cov + ['P', 'R_bp', 'M_bp', 'momentum_vs_R', 'simultaneous', 'delayed', 'mid_S', 'mid_C',
                  'mid_E', 'spread_S', 'spread_C', 'bid_size_S', 'ask_size_S', 'size_imbalance_S',
                  'quote_tids']
    with (out / 'blocks.csv').open('w', newline='', encoding='utf8') as f:
        w = csv.DictWriter(f, cov if stopped else full, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, '') for k in (cov if stopped else full)})
    result = dict(study='MRS-001C', freeze=FREEZE, archive_sha256=digest, counts_all=counts,
                  counts_btc=btcc, product=PRODUCT, blocks=len(rows), activation='NONE',
                  scope='one serially dependent session, at most one cluster; descriptive only; '
                        'no significance, prediction, causality or trading conclusion', **summary)
    (out / 'results.json').write_text(json.dumps(result, indent=2, default=str), encoding='utf8')
    sums = ''.join('%s  %s\n' % (sha256(out / n), n) for n in ('blocks.csv', 'results.json'))
    sums += '%s  %s\n' % (sha256(Path(__file__)), 'replay.py')
    (out / 'SHA256SUMS.txt').write_text(sums, encoding='utf8')
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--archive', required=True, type=Path)
    ap.add_argument('--out', required=True, type=Path)
    ap.add_argument('--founder-reuse-permission', required=True,
                    help='must equal MRS-001C: founder confirms permitted offline reuse of OP01')
    a = ap.parse_args()
    if a.founder_reuse_permission != 'MRS-001C':
        print('STOP: founder reuse permission not confirmed')
        return 3
    try:
        r = run(a.archive, a.out)
    except Stop as e:
        print('STOP:', e)
        return 2
    print(json.dumps({k: r[k] for k in r if k not in ('scope',)}, indent=2, default=str))
    return 0


if __name__ == '__main__':
    sys.exit(main())
