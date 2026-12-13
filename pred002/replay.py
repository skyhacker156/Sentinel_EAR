"""PRED-002-I offline replay. Deterministic: same raw.jsonl -> byte-identical outputs.

  python -m pred002.replay RAW.jsonl OUTDIR      -> OUTDIR/rows.csv, OUTDIR/summary.json

Information set = receipt order (utc_ns stamped at application dequeue). Venue times are used
for alignment checks and batch/match attribution only. No future backfill: a grid snapshot at
time t reflects exactly the frames with utc_ns <= t.

Liquidity accounting per level2_batch (prices/sizes exact Decimal, absolute sizes, zero deletes):
  * net visible ADDITION / DEPLETION = change of batch-end size at a fixed (side, price), summed
    over levels inside +/-BAND_BP of the PRE-batch mid. Depletion includes executions. Within-batch
    add+cancel churn is invisible (net only).
  * MIGRATION = depth change caused only by the band moving with the mid (reported separately).
  * Classification of in-band depletion, finalized only when the product's NEXT batch arrives:
      exec_attributed  - matched by observed executions at that maker side/price whose venue time
                         lies strictly inside (previous batch time, batch time)
      cancel_inferred  - depletion left after attributed executions, in a batch whose interval is
                         unambiguous and trade-continuous. INFERRED, not observed: batch data carry
                         no order IDs, and silent loss cannot be ruled out.
      depl_ambiguous   - whole batch unattributable (boundary ties, late matches, trade-ID faults)
                         or executions at the level exceed its visible depletion (masked by refill)
"""
import bisect
import csv
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import json
import math
from pathlib import Path
import sys

PRODUCTS = ('BTC-USD', 'ETH-USD', 'SOL-USD')
# C4: Coinbase acknowledges the requested level2_batch subscription under the name level2_50
# (founder sizing trial SZ-1). This single exact alias is the only normalization applied.
ACK_ALIASES = {'level2_50': 'level2_batch'}
SEC = 1_000_000_000
STALE_NS, LAG_MAX_NS, SKEW_NS, CLOCK_JUMP_NS = 5 * SEC, 5 * SEC, 1 * SEC, SEC // 4
BAND = Decimal('0.001')  # 10 bp of mid
SNAP_NS, DECISION_NS, LOOKBACK_NS = 10 * SEC, 30 * SEC, 30 * SEC
HORIZONS = (10, 30, 60)  # seconds; 30 is primary (PRED-002-I_PROTOCOL.md)
REFILL_NS, REFILL_ACTIVE_MAX = 10 * SEC, 20_000
CUM = ('bid_add', 'bid_depl', 'ask_add', 'ask_depl', 'bid_migr', 'ask_migr', 'buy_usd', 'sell_usd',
       'trades', 'exec_attributed', 'cancel_inferred', 'depl_ambiguous', 'exec_masked',
       'invalidations', 'trade_faults')


def vns(s):
    dt = datetime.fromisoformat(s.replace('Z', '+00:00'))
    if dt.utcoffset() is None:
        raise ValueError('naive time')
    return int(dt.timestamp()) * SEC + dt.microsecond * 1000


def dec(s, zero_ok):
    if not isinstance(s, str):
        raise ValueError('non-string number')
    d = Decimal(s)
    if not d.is_finite() or d < 0 or (d == 0 and not zero_ok):
        raise ValueError('bad number')
    return d


class Product:
    def __init__(self):
        self.side = {'bid': {}, 'ask': {}}
        self.px = {'bid': [], 'ask': []}  # ascending prices
        self.state, self.reason, self.epoch = 'invalid', 'missing_init', 0
        self.last_hb = self.last_id = self.prev_batch_t = self.final_t = None
        self.prov = None  # provisional batch awaiting finalization
        self.pending = []  # matches (venue_ns, maker_side, price, size, recv_ns)
        self.cum = dict.fromkeys(CUM, Decimal(0))
        self.events, self.refills, self.refill_done = [], [], []
        self.refill_stats = dict(started=0, completed=0, expired=0, censored=0, overflow=0)
        self.lags, self.counts = [], {}
        self.tf = dict(skipped=0, repeated_or_reversed=0, hb_disagree=0, late_matches=0)

    # ---- book ----
    def mid(self):
        if not self.px['bid'] or not self.px['ask']:
            return None
        return (self.px['bid'][-1] + self.px['ask'][0]) / 2

    def set(self, side, price, size):
        book, px = self.side[side], self.px[side]
        if size == 0:
            if price in book:
                del book[price]
                px.pop(bisect.bisect_left(px, price))
        else:
            if price not in book:
                bisect.insort(px, price)
            book[price] = size

    def band_usd(self, side, m):
        px, book, total = self.px[side], self.side[side], Decimal(0)
        if side == 'bid':
            lo = m * (1 - BAND)
            for p in reversed(px[bisect.bisect_left(px, lo):]):
                total += p * book[p]
        else:
            hi = m * (1 + BAND)
            for p in px[:bisect.bisect_right(px, hi)]:
                total += p * book[p]
        return total

    def in_band(self, side, price, m):
        return price >= m * (1 - BAND) if side == 'bid' else price <= m * (1 + BAND)

    def ok(self):
        return bool(self.px['bid']) and bool(self.px['ask']) and self.px['bid'][-1] < self.px['ask'][0]

    # ---- validity ----
    def invalidate(self, reason, t):
        if self.state == 'invalid':
            return
        self.events.append(dict(reason=reason, utc_ns=t, last_valid_batch_venue_ns=self.prev_batch_t))
        self.state, self.reason = 'invalid', reason
        self.cum['invalidations'] += 1
        self.refill_stats['censored'] += len(self.refills)
        self.refills, self.prov, self.pending = [], None, []
        self.prev_batch_t = self.final_t = None


class Replay:
    def __init__(self):
        self.p = {s: Product() for s in PRODUCTS}
        self.snaps = {s: {} for s in PRODUCTS}
        self.next_snap = None
        self.prev = None  # (ord, session, utc_ns, mono_ns)
        self.global_events, self.acks, self.other = [], [], {}
        self.ack_ok = False

    def invalidate_all(self, reason, t):
        self.global_events.append(dict(reason=reason, utc_ns=t))
        for q in self.p.values():
            q.invalidate(reason, t)

    def snapshot_grid(self, upto):
        while self.next_snap is not None and self.next_snap <= upto:
            t = self.next_snap
            for s, q in self.p.items():
                if q.state == 'valid' and (q.last_hb is None or t - q.last_hb > STALE_NS):
                    q.invalidate('stale_heartbeat', t)
                m = q.mid() if q.state == 'valid' else None
                self.snaps[s][t] = dict(valid=q.state == 'valid', epoch=q.epoch, mid=m,
                                        bid=q.band_usd('bid', m) if m else None,
                                        ask=q.band_usd('ask', m) if m else None, cum=dict(q.cum))
            self.next_snap += SNAP_NS

    def feed(self, line):
        r = json.loads(line)
        t, mono = r['utc_ns'], r['mono_ns']
        if self.next_snap is None:
            self.next_snap = -(-t // SNAP_NS) * SNAP_NS
        self.snapshot_grid(t)  # everything received strictly before this frame is already applied
        if self.prev:
            o, sess, t0, m0 = self.prev
            if r['ord'] != o + 1 or r['session'] != sess:
                self.invalidate_all('ordinal_or_session_break', t)
            if mono < m0 or abs((t - mono) - (t0 - m0)) > CLOCK_JUMP_NS:
                self.invalidate_all('clock_discontinuity', t)
        self.prev = (r['ord'], r['session'], t, mono)
        try:
            msg = json.loads(r['body'])
        except ValueError:
            self.other['unparseable'] = self.other.get('unparseable', 0) + 1
            return
        kind = msg.get('type') if isinstance(msg, dict) else None
        if kind == 'subscriptions':
            got = {f"{ACK_ALIASES.get(c['name'], c['name'])}:{x}" for c in msg.get('channels', []) for x in c.get('product_ids', [])}
            self.acks.append(sorted(got))
            self.ack_ok = all(f'{c}:{x}' in got for c in ('matches', 'heartbeat', 'level2_batch') for x in PRODUCTS)
            return
        q = self.p.get(msg.get('product_id')) if isinstance(msg, dict) else None
        if q is None:
            self.other[str(kind)] = self.other.get(str(kind), 0) + 1
            return
        q.counts[kind] = q.counts.get(kind, 0) + 1
        try:
            if kind == 'snapshot':
                self.on_snapshot(q, msg, t)
            elif kind == 'l2update':
                self.on_update(q, msg, t)
            elif kind == 'match':
                self.on_match(q, msg, t)
            elif kind == 'heartbeat':
                self.on_heartbeat(q, msg, t)
            # last_match is historical and never used for flow
        except (KeyError, ValueError, TypeError, InvalidOperation, IndexError, AttributeError):
            q.invalidate('malformed_' + str(kind), t)

    def lag(self, q, msg, t):
        v = vns(msg['time'])
        q.lags.append(t - v)
        if t - v > LAG_MAX_NS:
            q.invalidate('late_frame', t)
        elif v - t > SKEW_NS:
            q.invalidate('clock_skew', t)
        return v

    def on_snapshot(self, q, msg, t):
        q.state = 'snapshot_pending'  # a failed snapshot is always recorded, even from invalid
        side = {'bid': {}, 'ask': {}}
        for name, key in (('bids', 'bid'), ('asks', 'ask')):
            for price, size in msg[name]:
                pr = dec(price, False)
                if pr in side[key]:
                    raise ValueError('duplicate level')
                side[key][pr] = dec(size, False)
        q.side = side  # replace, never merge epochs
        q.px = {k: sorted(v) for k, v in side.items()}
        q.epoch += 1
        q.refill_stats['censored'] += len(q.refills)
        q.refills, q.prov, q.pending, q.prev_batch_t, q.final_t = [], None, [], None, None
        if not q.ok():
            q.invalidate('empty_or_crossed_snapshot', t)
            return
        q.state, q.reason = 'awaiting_heartbeat', ''

    def on_update(self, q, msg, t):
        if q.state == 'invalid':
            return  # book unknown until a fresh snapshot
        v = self.lag(q, msg, t)
        if q.state == 'invalid':
            return
        changes = []
        for side, price, size in msg['changes']:
            if side not in ('buy', 'sell'):
                raise ValueError('side')
            changes.append(('bid' if side == 'buy' else 'ask', dec(price, False), dec(size, True)))
        m0 = q.mid()
        before = {}
        for side, price, size in changes:  # supplied order, absolute sizes
            before.setdefault((side, price), q.side[side].get(price, Decimal(0)))
            q.set(side, price, size)
        if not q.ok():
            q.invalidate('empty_or_crossed_book', t)
            return
        if q.state != 'valid' or m0 is None:
            return  # awaiting heartbeat: book maintained, nothing measured
        m1 = q.mid()
        depl = {}
        for (side, price), old in before.items():
            new = q.side[side].get(price, Decimal(0))
            if new == old or not q.in_band(side, price, m0):
                continue
            if new > old:
                q.cum[side + '_add'] += (new - old) * price
            else:
                q.cum[side + '_depl'] += (old - new) * price
                depl[(side, price)] = (old, new)
        for side in ('bid', 'ask'):
            q.cum[side + '_migr'] += q.band_usd(side, m1) - q.band_usd(side, m0)
        self.refill_update(q, before, t)
        for (side, price), (old, new) in depl.items():
            if len(q.refills) >= REFILL_ACTIVE_MAX:
                q.refill_stats['overflow'] += 1
            else:
                q.refills.append([side, price, new, old, t, Decimal(0)])
                q.refill_stats['started'] += 1
        if q.prov is not None:
            self.finalize(q)
        q.prov = dict(t=v, prev=q.prev_batch_t, depl=depl, levels=set(before),
                      faults=q.cum['trade_faults'])
        q.prev_batch_t = v

    def refill_update(self, q, before, t):
        keep = []
        for e in q.refills:
            side, price, base, target, t0, best = e
            if (side, price) in before:
                size = q.side[side].get(price, Decimal(0))
                e[5] = best = max(best, min(Decimal(1), max(Decimal(0), (size - base) / (target - base))))
                if best >= 1:
                    q.refill_stats['completed'] += 1
                    q.refill_done.append(t - t0)
                    continue
            if t - t0 > REFILL_NS:
                q.refill_stats['expired'] += 1
                continue
            keep.append(e)
        q.refills = keep

    def finalize(self, q):
        b, q.prov = q.prov, None
        lo, hi = b['prev'], b['t']
        mine = [m for m in q.pending if m[0] <= hi]
        q.pending = [m for m in q.pending if m[0] > hi]
        # a late match (venue time inside an already finalized interval) always has m[0] <= lo
        ambiguous = (lo is None or q.cum['trade_faults'] != b['faults']
                     or any(m[0] == hi or m[0] <= lo for m in mine))
        q.final_t = hi
        for (side, price), (old, new) in b['depl'].items():
            dep = old - new
            if ambiguous:
                q.cum['depl_ambiguous'] += dep * price
                continue
            ex = sum((m[3] for m in mine if m[1] == side and m[2] == price), Decimal(0))
            if ex > dep:
                q.cum['depl_ambiguous'] += dep * price
                q.cum['exec_masked'] += (ex - dep) * price
            else:
                q.cum['exec_attributed'] += ex * price
                q.cum['cancel_inferred'] += (dep - ex) * price
        if not ambiguous:
            for m in mine:  # executions at in-band levels the batch shows no depletion for
                if (m[1], m[2]) in b['levels'] and (m[1], m[2]) not in b['depl']:
                    q.cum['exec_masked'] += m[3] * m[2]

    def on_match(self, q, msg, t):
        v = self.lag(q, msg, t)
        tid, side = msg['trade_id'], msg['side']
        if type(tid) is not int or side not in ('buy', 'sell'):
            raise ValueError('match fields')
        price, size = dec(msg['price'], False), dec(msg['size'], False)
        if q.last_id is not None:
            if tid <= q.last_id:
                q.tf['repeated_or_reversed'] += 1
                q.cum['trade_faults'] += 1
                return
            if tid != q.last_id + 1:
                q.tf['skipped'] += 1
                q.cum['trade_faults'] += 1
        q.last_id = tid
        q.cum['trades'] += 1
        # taker side = opposite of maker side; maker 'sell' -> taker buy
        q.cum['buy_usd' if side == 'sell' else 'sell_usd'] += price * size
        if q.state == 'invalid':
            return
        maker = 'bid' if side == 'buy' else 'ask'
        if q.final_t is not None and v <= q.final_t:
            q.tf['late_matches'] += 1
        q.pending.append((v, maker, price, size, t))

    def on_heartbeat(self, q, msg, t):
        self.lag(q, msg, t)
        tid = msg['last_trade_id']
        if type(tid) is not int:
            raise ValueError('heartbeat id')
        if q.last_id is not None and tid != q.last_id:
            q.tf['hb_disagree'] += 1
            q.cum['trade_faults'] += 1
        q.last_id = tid if q.last_id is None or tid > q.last_id else q.last_id
        if q.state == 'valid' and q.last_hb is not None and t - q.last_hb > STALE_NS:
            q.invalidate('stale_heartbeat', t)
        q.last_hb = t
        if q.state == 'awaiting_heartbeat':
            q.state = 'valid'

    def finish(self):
        for q in self.p.values():
            q.refill_stats['censored'] += len(q.refills)
            q.refills = []


def f(x):
    return None if x is None else float(x)


def ratio(a, b):
    return None if a + b == 0 else f((a - b) / (a + b))


def build_rows(rp):
    rows = []
    for s in PRODUCTS:
        snaps = rp.snaps[s]
        for t in sorted(snaps):
            if t % DECISION_NS:
                continue
            a, b = snaps.get(t - LOOKBACK_NS), snaps[t]
            row = dict(symbol=s, utc_ns=t, valid=False, reason='')
            ends = {h: snaps.get(t + h * SEC) for h in HORIZONS}
            if not rp.ack_ok:
                row['reason'] = 'no_complete_ack'
            elif a is None or not (a['valid'] and b['valid']):
                row['reason'] = 'book_invalid_lookback'
            elif a['epoch'] != b['epoch'] or a['cum']['invalidations'] != b['cum']['invalidations']:
                row['reason'] = 'invalidation_in_lookback'
            elif a['cum']['trade_faults'] != b['cum']['trade_faults']:
                row['reason'] = 'trade_discontinuity_in_lookback'
            if not row['reason']:
                d = {k: b['cum'][k] - a['cum'][k] for k in CUM}
                db = d['bid_add'] - d['bid_depl']
                da = d['ask_add'] - d['ask_depl']
                row.update(valid=True,
                           mom_bp=f(Decimal(10000) * (b['mid'] / a['mid']).ln()),
                           flow=ratio(d['buy_usd'], d['sell_usd']) if d['trades'] else 0.0,
                           trades=int(d['trades']),
                           nli=None if abs(db) + abs(da) == 0 else f((db - da) / (abs(db) + abs(da))),
                           depth_imb=ratio(b['bid'], b['ask']),
                           **{k: f(d[k]) for k in ('bid_add', 'bid_depl', 'ask_add', 'ask_depl', 'bid_migr',
                                                    'ask_migr', 'exec_attributed', 'cancel_inferred',
                                                    'depl_ambiguous', 'exec_masked')})
                for h, e in ends.items():
                    ok = (e is not None and e['valid'] and e['epoch'] == b['epoch']
                          and e['cum']['invalidations'] == b['cum']['invalidations'])
                    row[f'ret_{h}s_bp'] = f(Decimal(10000) * (e['mid'] / b['mid']).ln()) if ok else None
            rows.append(row)
    return rows


def pct(xs, q):
    return None if not xs else sorted(xs)[min(len(xs) - 1, int(q * len(xs)))]


def summarize(rp, rows):
    out = dict(acks_complete=rp.ack_ok, acks=rp.acks, global_events=rp.global_events, other_frames=rp.other, products={})
    for s, q in rp.p.items():
        rr = [r for r in rows if r['symbol'] == s]
        valid = [r for r in rr if r['valid']]
        prim = [r for r in valid if r['nli'] is not None and r['ret_30s_bp'] is not None]
        reasons = {}
        for r in rr:
            if not r['valid']:
                reasons[r['reason']] = reasons.get(r['reason'], 0) + 1
        dep = sum(q.cum[k] for k in ('exec_attributed', 'cancel_inferred', 'depl_ambiguous'))
        out['products'][s] = dict(
            frames=q.counts, final_state=q.state, invalidations=q.events, trade_continuity=q.tf,
            lag_ms=dict(p50=f(pct(q.lags, .5) and pct(q.lags, .5) / 1e6),
                        p99=f(pct(q.lags, .99) and pct(q.lags, .99) / 1e6),
                        max=f(max(q.lags) / 1e6) if q.lags else None),
            decision_rows=len(rr), valid_rows=len(valid), primary_eligible_rows=len(prim),
            excluded=reasons, totals_usd={k: f(q.cum[k]) for k in CUM},
            ambiguous_share_of_finalized_depletion=f(q.cum['depl_ambiguous'] / dep) if dep else None,
            refill=dict(q.refill_stats, median_ms_to_full=f(pct(q.refill_done, .5) and pct(q.refill_done, .5) / 1e6)))
    return out


def replay_file(raw):
    rp = Replay()
    with open(raw, 'rb') as fh:
        for line in fh:
            rp.feed(line)
    if rp.prev:
        rp.snapshot_grid(rp.prev[2])
    rp.finish()
    return rp


def run(raw, outdir):
    rp = replay_file(raw)
    rows = build_rows(rp)
    summary = summarize(rp, rows)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    cols = sorted({k for r in rows for k in r}, key=lambda k: (k not in ('symbol', 'utc_ns', 'valid', 'reason'), k))
    with (outdir / 'rows.csv').open('w', newline='', encoding='utf8') as fh:
        w = csv.DictWriter(fh, cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: ('' if r.get(k) is None else repr(r[k]) if isinstance(r.get(k), float) else r.get(k)) for k in cols})
    (outdir / 'summary.json').write_text(json.dumps(summary, sort_keys=True, indent=1, default=str) + '\n', encoding='utf8')
    return {n: hashlib.sha256((outdir / n).read_bytes()).hexdigest() for n in ('rows.csv', 'summary.json')}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=1))
