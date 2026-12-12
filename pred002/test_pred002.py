"""PRED-002-I offline tests. Every frame here is SYNTHETIC, not recorded Coinbase evidence.
Run from repo root:  python -m unittest pred002.test_pred002 -v"""
import asyncio
from decimal import Decimal as D
import io
import json
from pathlib import Path
import tempfile
import unittest

from pred002 import admission as adm
from pred002 import capture as cap
from pred002 import evaluate as ev
from pred002 import replay as rp

SEC = rp.SEC
T0 = 1_800_000_000 * SEC  # on the 30 s decision grid
ACK = dict(type='subscriptions', channels=[dict(name=c, product_ids=list(rp.PRODUCTS))
                                           for c in ('matches', 'heartbeat', 'level2_batch')])


def iso(ns):
    from datetime import datetime, timezone
    s, rem = divmod(ns, SEC)
    return datetime.fromtimestamp(s, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S') + f'.{rem // 1000:06d}Z'


class Tape:
    """Synthetic raw.jsonl builder. Receipt time = venue time + lag."""
    def __init__(self, lag_ms=50):
        self.lines, self.lag = [], lag_ms * 1_000_000

    def add(self, t_ns, body, venue=True, mono_shift=0, recv=None):
        body = dict(body)
        if venue:
            body.setdefault('time', iso(t_ns))
        utc = recv if recv is not None else t_ns + (self.lag if venue else 0)
        self.lines.append(json.dumps(dict(ord=len(self.lines), session='s', utc_ns=utc,
                                          mono_ns=utc - 10 * SEC + mono_shift, body=json.dumps(body))).encode())
        return self

    def ack(self, t):
        return self.add(t, ACK, venue=False)

    def snap(self, t, bids, asks, sym='BTC-USD'):
        return self.add(t, dict(type='snapshot', product_id=sym, bids=bids, asks=asks), venue=False)

    def upd(self, t, changes, sym='BTC-USD'):
        return self.add(t, dict(type='l2update', product_id=sym, changes=changes))

    def hb(self, t, tid, sym='BTC-USD'):
        return self.add(t, dict(type='heartbeat', product_id=sym, last_trade_id=tid))

    def match(self, t, tid, side, price, size, sym='BTC-USD', recv=None):
        return self.add(t, dict(type='match', product_id=sym, trade_id=tid, side=side, price=price, size=size), recv=recv)

    def replay(self):
        r = rp.Replay()
        for line in self.lines:
            r.feed(line)
        if r.prev:
            r.snapshot_grid(r.prev[2])
        r.finish()
        return r


BOOK = ([['99.99', '3'], ['99.98', '5']], [['100.01', '2'], ['100.02', '4']])


def base(t=T0 - 3 * SEC):
    return Tape().ack(t).snap(t + SEC, *BOOK).hb(t + 2 * SEC, 10)


class Book(unittest.TestCase):
    def test_absolute_sizes_zero_deletes_and_valid_after_heartbeat_only(self):
        tape = Tape().ack(T0).snap(T0 + SEC, *BOOK)
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.state, 'awaiting_heartbeat')
        tape.hb(T0 + 2 * SEC, 10).upd(T0 + 3 * SEC, [['buy', '99.99', '7'], ['sell', '100.01', '0'], ['buy', '99.97', '1']])
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.state, 'valid')
        self.assertEqual(q.side['bid'], {D('99.99'): D('7'), D('99.98'): D('5'), D('99.97'): D('1')})
        self.assertEqual(q.px['ask'], [D('100.02')])

    def test_update_before_snapshot_is_missing_init(self):
        q = Tape().ack(T0).upd(T0 + SEC, [['buy', '99.99', '1']]).replay().p['BTC-USD']
        self.assertEqual((q.state, q.reason), ('invalid', 'missing_init'))

    def test_validate_after_whole_batch_not_per_change(self):
        q = base().upd(T0, [['buy', '100.05', '1'], ['buy', '100.05', '0']]).replay().p['BTC-USD']
        self.assertEqual(q.state, 'valid')  # transiently crossed inside batch only

    def test_crossed_book_invalidates_and_needs_snapshot_then_heartbeat(self):
        tape = base().upd(T0, [['buy', '100.05', '1']])
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'empty_or_crossed_book')
        tape.upd(T0 + SEC, [['buy', '100.05', '0']])  # ignored: book unknown
        self.assertEqual(tape.replay().p['BTC-USD'].state, 'invalid')
        tape.snap(T0 + 2 * SEC, *BOOK)
        self.assertEqual(tape.replay().p['BTC-USD'].state, 'awaiting_heartbeat')
        tape.hb(T0 + 3 * SEC, 10)
        q = tape.replay().p['BTC-USD']
        self.assertEqual((q.state, q.epoch), ('valid', 2))

    def test_malformed_updates_invalidate(self):
        for bad in ([['buy', '99.99', '-1']], [['hold', '99.99', '1']], [['buy', 'nan', '1']], [['buy', 99.99, '1']]):
            q = base().upd(T0, bad).replay().p['BTC-USD']
            self.assertEqual(q.events[-1]['reason'], 'malformed_l2update', bad)

    def test_snapshot_replaces_never_merges(self):
        q = base().snap(T0, [['50', '1']], [['51', '1']]).replay().p['BTC-USD']
        self.assertEqual((q.px['bid'], q.px['ask'], q.epoch), ([D('50')], [D('51')], 2))

    def test_duplicate_level_snapshot_rejected(self):
        q = Tape().ack(T0).snap(T0, [['1', '1'], ['1', '2']], [['2', '1']]).replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'malformed_snapshot')


class Liquidity(unittest.TestCase):
    def test_executions_vs_inferred_cancellation(self):
        # bid 99.99: 3 -> 1. One unit traded (maker buy), so 1 attributed, 1 inferred cancel.
        tape = (base().upd(T0, [['buy', '99.98', '6']])
                .match(T0 + SEC // 2, 11, 'buy', '99.99', '1')
                .upd(T0 + SEC, [['buy', '99.99', '1']])
                .upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))  # finalizes previous batch
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual(c['exec_attributed'], D('99.99'))
        self.assertEqual(c['cancel_inferred'], D('99.99'))
        self.assertEqual(c['bid_depl'], D('199.98'))  # net depletion includes the execution
        self.assertEqual(c['bid_add'], D('99.98'))
        self.assertEqual(c['depl_ambiguous'], 0)

    def test_classification_waits_for_next_batch(self):
        tape = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC // 2, 11, 'buy', '99.99', '1')
                .upd(T0 + SEC, [['buy', '99.99', '1']]))
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual((c['exec_attributed'], c['cancel_inferred']), (0, 0))

    def test_boundary_tie_and_late_match_are_ambiguous(self):
        tie = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC, 11, 'buy', '99.99', '1')
               .upd(T0 + SEC, [['buy', '99.99', '1']]).upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))
        c = tie.replay().p['BTC-USD'].cum
        self.assertEqual((c['depl_ambiguous'], c['exec_attributed'], c['cancel_inferred']), (D('199.98'), 0, 0))
        late = (base().upd(T0, [['buy', '99.98', '6']]).upd(T0 + SEC, [['buy', '99.99', '1']])
                .upd(T0 + 2 * SEC, [['buy', '99.98', '5']])
                .match(T0 + SEC // 2, 11, 'buy', '99.99', '1', recv=T0 + 2 * SEC + SEC // 2)  # venue time in finalized batch
                .upd(T0 + 3 * SEC, [['sell', '100.03', '2']]).upd(T0 + 4 * SEC, [['sell', '100.03', '3']]))
        q = late.replay().p['BTC-USD']
        self.assertEqual(q.tf['late_matches'], 1)
        self.assertEqual(q.cum['cancel_inferred'], D('199.98'))  # finalized before the late frame (no backfill)
        self.assertEqual(q.cum['depl_ambiguous'], D('99.98'))  # next finalized batch flagged ambiguous

    def test_execution_exceeding_depletion_is_masked(self):
        tape = (base().upd(T0, [['buy', '99.98', '6']]).match(T0 + SEC // 2, 11, 'buy', '99.99', '2')
                .upd(T0 + SEC, [['buy', '99.99', '2']]).upd(T0 + 2 * SEC, [['sell', '100.03', '1']]))
        c = tape.replay().p['BTC-USD'].cum
        self.assertEqual(c['depl_ambiguous'], D('99.99'))
        self.assertEqual(c['exec_masked'], D('99.99'))
        self.assertEqual(c['cancel_inferred'], 0)

    def test_migration_separated_from_size_change(self):
        tape = base().upd(T0, [['sell', '100.01', '0']])  # mid moves up by 0.005
        r = tape.replay()
        q = r.p['BTC-USD']
        m0 = (D('99.99') + D('100.01')) / 2
        m1 = q.mid()
        ask_before = D('100.01') * 2 + D('100.02') * 4
        self.assertEqual(q.cum['ask_depl'], D('100.01') * 2)
        self.assertEqual(q.cum['ask_add'] - q.cum['ask_depl'] + q.cum['ask_migr'], q.band_usd('ask', m1) - ask_before)
        self.assertNotEqual(m0, m1)

    def test_band_membership_uses_pre_batch_mid(self):
        tape = (Tape().ack(T0 - 3 * SEC).snap(T0 - 2 * SEC, [['99.99', '1'], ['99.90', '1']], [['100.01', '1']])
                .hb(T0 - SEC, 10)
                .upd(T0, [['sell', '100.01', '0'], ['sell', '100.05', '1'], ['buy', '99.90', '3']]))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.cum['bid_add'], D('199.80'))  # 99.90 is inside the band of the pre-batch mid 100.00
        self.assertFalse(q.in_band('bid', D('99.90'), q.mid()))  # but outside the post-batch band

    def test_out_of_band_changes_not_counted(self):
        c = base().upd(T0, [['buy', '90', '100']]).replay().p['BTC-USD'].cum
        self.assertEqual(c['bid_add'], 0)

    def test_refill_completion_and_censoring(self):
        tape = (base().upd(T0, [['buy', '99.99', '1']]).upd(T0 + SEC, [['buy', '99.99', '2']])
                .upd(T0 + 2 * SEC, [['buy', '99.99', '3']]))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.refill_stats['completed'], 1)
        self.assertEqual(q.refill_done, [2 * SEC])
        tape2 = base().upd(T0, [['buy', '99.99', '1']]).snap(T0 + SEC, *BOOK)
        self.assertEqual(tape2.replay().p['BTC-USD'].refill_stats['censored'], 1)


class Continuity(unittest.TestCase):
    def test_trade_id_faults_flow_sign_and_last_match_ignored(self):
        tape = (base().match(T0, 11, 'sell', '100.01', '1').match(T0 + 1, 11, 'sell', '100.01', '1')
                .match(T0 + 2, 13, 'buy', '99.99', '2').match(T0 + 3, 12, 'buy', '99.99', '1')
                .add(T0 + 4, dict(type='last_match', product_id='BTC-USD', trade_id=99, side='buy', price='1', size='9'))
                .hb(T0 + SEC, 20))
        q = tape.replay().p['BTC-USD']
        self.assertEqual(q.tf, dict(skipped=1, repeated_or_reversed=2, hb_disagree=1, late_matches=0))
        self.assertEqual(q.cum['buy_usd'], D('100.01'))  # maker sell -> taker buy
        self.assertEqual(q.cum['sell_usd'], D('199.98'))
        self.assertEqual(q.cum['trades'], 2)

    def test_stale_heartbeat_late_frame_clock_and_ordinal_breaks(self):
        q = base().hb(T0 + 10 * SEC, 10).replay().p['BTC-USD']
        self.assertEqual(q.events[-1]['reason'], 'stale_heartbeat')
        t = Tape(lag_ms=6000).ack(T0).snap(T0, *BOOK).hb(T0 + SEC, 10)
        self.assertEqual(t.replay().p['BTC-USD'].events[-1]['reason'], 'late_frame')
        t = base().hb(T0, 10)
        t.add(T0 + SEC, dict(type='heartbeat', product_id='BTC-USD', last_trade_id=10), mono_shift=SEC)
        r = t.replay()
        self.assertEqual(r.global_events[-1]['reason'], 'clock_discontinuity')
        t = base().hb(T0, 10)
        t.lines.pop(-2)
        self.assertEqual(t.replay().global_events[-1]['reason'], 'ordinal_or_session_break')

    def test_incomplete_ack_invalidates_all_rows(self):
        t = Tape().add(T0 - 40 * SEC, dict(type='subscriptions', channels=[dict(name='matches', product_ids=['BTC-USD'])]), venue=False)
        t.snap(T0 - 39 * SEC, *BOOK).hb(T0 - 38 * SEC, 10)
        for k in range(1, 12):
            t.hb(T0 - 38 * SEC + k * 4 * SEC, 10)
        rows = rp.build_rows(t.replay())
        self.assertTrue(rows and all(r['reason'] == 'no_complete_ack' for r in rows))


def session(tail_variant=0, resnap_at=None):
    """~2 minutes of synthetic BTC activity with heartbeats every 2 s."""
    t = Tape().ack(T0 - 40 * SEC).snap(T0 - 39 * SEC, *BOOK).hb(T0 - 38 * SEC, 10)
    tid, k = 10, 0
    for s in range(-36, 120, 2):
        now = T0 + s * SEC
        k += 1
        if resnap_at is not None and s == resnap_at:
            t.snap(now - SEC // 4, *BOOK)
        size = str(3 + (k % 3)) if (s < 31 or not tail_variant) else str(9 - (k % 2))
        t.upd(now, [['buy', '99.99', size], ['sell', '100.01', str(2 + (k % 2))]])
        if k % 3 == 0:
            tid += 1
            t.match(now + SEC // 2, tid, 'sell' if k % 2 else 'buy', '100.01' if k % 2 else '99.99', '0.5')
        t.hb(now + SEC, tid)
    return t


class Causality(unittest.TestCase):
    def test_features_at_t_ignore_frames_received_after_t(self):
        a, b = rp.build_rows(session(0).replay()), rp.build_rows(session(1).replay())
        feats = ('mom_bp', 'flow', 'nli', 'depth_imb', 'bid_add', 'bid_depl', 'trades', 'valid')
        ra = {r['utc_ns']: r for r in a if r['symbol'] == 'BTC-USD'}
        rb = {r['utc_ns']: r for r in b if r['symbol'] == 'BTC-USD'}
        self.assertTrue(ra[T0]['valid'] and ra[T0 + 30 * SEC]['valid'])
        for k in feats:  # tape differs only from T0+31 s: features at T0 and T0+30 s must match
            self.assertEqual(ra[T0][k], rb[T0][k], k)
            self.assertEqual(ra[T0 + 30 * SEC][k], rb[T0 + 30 * SEC][k], k)
        self.assertNotEqual(ra[T0 + 60 * SEC]['bid_add'], rb[T0 + 60 * SEC]['bid_add'])

    def test_outcome_requires_same_epoch(self):
        t = session(0, resnap_at=44)  # epoch change inside T0+30 s outcome window
        rows = {r['utc_ns']: r for r in rp.build_rows(t.replay()) if r['symbol'] == 'BTC-USD'}
        self.assertIsNone(rows[T0 + 30 * SEC]['ret_30s_bp'])

    def test_deterministic_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d) / 'raw.jsonl'
            raw.write_bytes(b'\n'.join(session(0).lines) + b'\n')
            h1, h2 = rp.run(raw, Path(d) / 'a'), rp.run(raw, Path(d) / 'b')
            self.assertEqual(h1, h2)
            summary = json.loads((Path(d) / 'a' / 'summary.json').read_text())
            self.assertTrue(summary['acks_complete'])
            self.assertGreater(summary['products']['BTC-USD']['primary_eligible_rows'], 0)

    def test_ratio_zero_denominator(self):
        self.assertIsNone(rp.ratio(D(0), D(0)))


def synthetic_sessions(effect, seed, n_sessions=adm.N_EVAL, per=250):
    import random
    rnd = random.Random(seed)
    out = []
    for k in range(n_sessions):
        rows = []
        for i in range(per):
            for s in ev.SYMS:
                mom, flow, nli = rnd.gauss(0, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)
                ret = 0.2 * mom + effect * nli + rnd.gauss(0, 1)
                rows.append(dict(symbol=s, utc_ns=str(T0 + (k * per + i) * 30 * SEC), valid='True',
                                 mom_bp=repr(mom), flow=repr(flow), nli=repr(nli), ret_30s_bp=repr(ret)))
        out.append(rows)
    return out


class Evaluate(unittest.TestCase):
    def test_accepts_planted_effect_rejects_null(self):
        self.assertTrue(ev.evaluate(synthetic_sessions(0.5, 1))['accepted'])
        null = ev.evaluate(synthetic_sessions(0.0, 2))
        self.assertFalse(null['accepted'])
        self.assertTrue(null['checks']['sample']['pass_'])

    def test_wrong_sign_and_small_sample_fail(self):
        r = ev.evaluate(synthetic_sessions(-0.5, 3))
        self.assertFalse(r['checks']['A1_sign']['pass_'])
        self.assertFalse(r['accepted'])
        small = ev.evaluate(synthetic_sessions(0.5, 4, per=100))  # 900 rows per half < 1500
        self.assertFalse(small['checks']['sample']['pass_'])
        self.assertFalse(small['accepted'])

    def test_low_coverage_fails(self):
        ss = synthetic_sessions(0.5, 5)
        for sess in ss[:3]:  # SOL coverage -> 50%
            for r in sess:
                if r['symbol'] == 'SOL-USD':
                    r['valid'] = 'False'
        r = ev.evaluate(ss)  # SOL has no training rows: not evaluable, not accepted, no crash
        self.assertFalse(r['checks']['coverage']['pass_'])
        self.assertFalse(r['accepted'])

    def test_solver(self):
        self.assertEqual([round(x, 9) for x in ev.solve([[2.0, 1.0], [1.0, 3.0]], [3.0, 5.0])], [0.8, 1.4])


FREEZE = adm.utc_ns(adm.EVAL_NOT_BEFORE)
HOUR = 3600 * SEC


def iso_z(ns):
    return iso(ns)


def authorization(purpose='sizing', index=None, start=None, now=False, **over):
    import time
    lo = (time.time_ns() - HOUR) if now else (start if start is not None else FREEZE + HOUR)
    a = dict(release_id=f'R-{purpose}-{index}', purpose=purpose, candidate_digest=adm.candidate_digest(),
             not_before_utc=iso_z(lo), not_after_utc=iso_z(lo + 2 * HOUR), campaign_index=index,
             sizing_release_id=None, sizing_raw_sha256=None, **adm.LIMITS[purpose])
    if purpose == 'evaluation':
        a.update(sizing_release_id='R-size', sizing_raw_sha256='a' * 64)
    a.update(over)
    return a


def make_session(root, index, start, purpose='evaluation', name=None, **over):
    import hashlib
    d = Path(root) / (name or f's{index}')
    d.mkdir()
    auth = json.dumps(authorization(purpose, index if purpose == 'evaluation' else None,
                                    start=start - HOUR // 2, **over)).encode()
    sid = f'sess{index}{name or ""}'
    (d / 'authorization.json').write_bytes(auth)
    (d / 'session.json').write_text(json.dumps(dict(
        session=sid, release_id=json.loads(auth)['release_id'], purpose=purpose,
        campaign_index=json.loads(auth)['campaign_index'], candidate_digest=adm.candidate_digest(),
        authorization_sha256=hashlib.sha256(auth).hexdigest(), start_utc_ns=start)))
    lines = [json.dumps(dict(ord=k, session=sid, utc_ns=start + k * SEC, mono_ns=k * SEC,
                             body=json.dumps(dict(type='heartbeat', product_id='BTC-USD', last_trade_id=1,
                                                  time=iso(start + k * SEC))))) for k in range(3)]
    (d / 'raw.jsonl').write_text('\n'.join(lines) + '\n')
    return d


class Admission(unittest.TestCase):
    def test_authorization_rules(self):
        now = FREEZE + 2 * HOUR
        ok = lambda **o: adm.check_authorization(json.dumps(authorization(start=FREEZE + HOUR, **o)).encode(), now)
        self.assertEqual(ok()['purpose'], 'sizing')
        e = authorization('evaluation', 1, start=FREEZE + HOUR)
        self.assertEqual(adm.check_authorization(json.dumps(e).encode(), now)['campaign_index'], 1)
        bad = [dict(seconds=1000), dict(frames=1), dict(bytes=1 << 31), dict(candidate_digest='0' * 64),
               dict(campaign_index=1), dict(release_id='bad id'), dict(purpose='live')]
        for o in bad:
            with self.assertRaises((adm.AdmissionError, KeyError), msg=o):
                ok(**o)
        extra = dict(authorization(start=FREEZE + HOUR), note='x')
        for body, at in ((extra, now), (authorization(start=FREEZE + HOUR), now + 3 * HOUR),
                         (dict(e, campaign_index=7), now), (dict(e, sizing_raw_sha256='xyz'), now),
                         (dict(e, sizing_release_id=e['release_id']), now),
                         (dict(e, seconds=900, frames=500_000, bytes=1 << 30), now),
                         (authorization('evaluation', 1, start=FREEZE - 3 * HOUR), FREEZE - 2 * HOUR),
                         (dict(e, not_after_utc=iso(FREEZE + 30 * HOUR)), now)):
            with self.assertRaises(adm.AdmissionError, msg=body):
                adm.check_authorization(json.dumps(body).encode(), at)

    def campaign(self, root, changes=None):
        changes = changes or {}
        return [make_session(root, i, FREEZE + HOUR + i * 10 * HOUR, **changes.get(i, {}))
                for i in range(1, adm.N_EVAL + 1)]

    def test_valid_campaign_is_admitted_and_replayed(self):
        with tempfile.TemporaryDirectory() as d:
            out = ev.admit(self.campaign(d))
            self.assertEqual(len(out), adm.N_EVAL)

    def test_rejections(self):
        cases = {
            'too few': lambda ds: ds[:-1],
            'misordered': lambda ds: [ds[1], ds[0]] + ds[2:],
            'duplicate directory': lambda ds: ds[:-1] + [ds[0]],
        }
        for name, f in cases.items():
            with tempfile.TemporaryDirectory() as d, self.subTest(name):
                with self.assertRaises(adm.AdmissionError):
                    ev.admit(f(self.campaign(d)))

    def test_index_order_must_match_time_order(self):
        with tempfile.TemporaryDirectory() as d:  # chronological, but indices 2 then 1
            ds = [make_session(d, 2, FREEZE + 2 * HOUR), make_session(d, 1, FREEZE + 12 * HOUR)]
            ds += [make_session(d, i, FREEZE + i * 10 * HOUR) for i in range(3, adm.N_EVAL + 1)]
            with self.assertRaisesRegex(adm.AdmissionError, 'campaign_index'):
                ev.admit(ds)

    def test_duplicate_copy_overlap_sizing_and_gate(self):
        import shutil
        with tempfile.TemporaryDirectory() as d:
            ds = self.campaign(d)
            copy = Path(d) / 'copy'
            shutil.copytree(ds[0], copy)
            meta = json.loads((copy / 'session.json').read_text())
            auth = json.loads((copy / 'authorization.json').read_text())
            auth['campaign_index'] = meta['campaign_index'] = 2
            (copy / 'authorization.json').write_text(json.dumps(auth))
            meta['authorization_sha256'] = __import__('hashlib').sha256((copy / 'authorization.json').read_bytes()).hexdigest()
            meta['release_id'] = auth['release_id']
            (copy / 'session.json').write_text(json.dumps(meta))
            with self.assertRaisesRegex(adm.AdmissionError, 'duplicate|overlaps'):
                ev.admit([ds[0], copy] + ds[2:])
        with tempfile.TemporaryDirectory() as d:  # session 2 starts inside session 1
            ds = [make_session(d, 1, FREEZE + 2 * HOUR), make_session(d, 2, FREEZE + 2 * HOUR + SEC)]
            ds += [make_session(d, i, FREEZE + i * 10 * HOUR) for i in range(3, adm.N_EVAL + 1)]
            with self.assertRaisesRegex(adm.AdmissionError, 'overlaps'):
                ev.admit(ds)
        with tempfile.TemporaryDirectory() as d:
            ds = self.campaign(d)
            sz = make_session(d, 9, FREEZE + 70 * HOUR, purpose='sizing', name='sz')
            with self.assertRaisesRegex(adm.AdmissionError, 'sizing'):
                ev.admit(ds[:-1] + [sz])
        with tempfile.TemporaryDirectory() as d:
            ds = self.campaign(d, {3: dict(sizing_raw_sha256='b' * 64)})
            with self.assertRaisesRegex(adm.AdmissionError, 'sizing gates'):
                ev.admit(ds)
        with tempfile.TemporaryDirectory() as d:
            ds = self.campaign(d)
            (ds[2] / 'authorization.json').write_text((ds[2] / 'authorization.json').read_text() + ' ')
            with self.assertRaisesRegex(adm.AdmissionError, 'does not match'):
                ev.admit(ds)


class Socket:
    def __init__(self, frames):
        self.frames = list(frames)

    async def send(self, body):
        self.sent = json.loads(body)

    async def recv(self):
        if self.frames:
            return self.frames.pop(0)
        await asyncio.sleep(3600)


class Capture(unittest.TestCase):
    def run_receive(self, frames, limits=(1, 100, 1 << 30)):
        ws, raw, stats = Socket(frames), io.BytesIO(), {}
        stop = asyncio.run(cap.receive(ws, raw, limits, stats, 'sess'))
        return stop, ws, raw.getvalue().splitlines(), stats

    def test_subscription_and_raw_format(self):
        hb = json.dumps(dict(type='heartbeat', product_id='BTC-USD', last_trade_id=1, time=iso(T0)))
        stop, ws, lines, stats = self.run_receive([json.dumps(ACK), hb])
        self.assertEqual(stop, 'duration')
        self.assertEqual(ws.sent, dict(type='subscribe', product_ids=list(cap.PRODUCTS), channels=list(cap.CHANNELS)))
        rec = json.loads(lines[1])
        self.assertEqual(set(rec), {'ord', 'session', 'utc_ns', 'mono_ns', 'body'})
        self.assertEqual((rec['ord'], rec['body']), (1, hb))  # verbatim
        self.assertEqual(len(stats['acks']), 9)

    def test_incomplete_ack_error_and_limits(self):
        partial = dict(type='subscriptions', channels=[dict(name='matches', product_ids=list(cap.PRODUCTS))])
        self.assertEqual(self.run_receive([json.dumps(partial)])[0], 'incomplete_ack')
        self.assertEqual(self.run_receive([json.dumps(dict(type='error', message='x'))])[0], 'venue_error')
        self.assertEqual(self.run_receive([json.dumps(ACK)] * 5, (5, 2, 1 << 30))[0], 'frame_limit')
        self.assertEqual(self.run_receive([json.dumps(ACK)] * 5, (5, 100, cap.RESERVE + 400))[0], 'storage_limit')

    def test_refusals_before_any_network(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / 'auth.json'
            for body in (b'', b'{}', json.dumps(dict(authorization(), seconds=1000)).encode()):
                bad.write_bytes(body)
                with self.assertRaises(SystemExit):
                    asyncio.run(cap.capture(Path(d) / 'x', bad))
            self.assertFalse((Path(d) / 'x').exists())
            good = Path(d) / 'good.json'
            good.write_text(json.dumps(authorization(now=True)))
            (Path(d) / 'exists').mkdir()
            with self.assertRaises(SystemExit):
                asyncio.run(cap.capture(Path(d) / 'exists', good))
            self.assertEqual(cap.admit(good, Path(d) / 'new')[0]['purpose'], 'sizing')

    def test_capture_output_replays(self):
        frames = [json.dumps(ACK)] + [json.dumps(dict(type='snapshot', product_id='BTC-USD', bids=BOOK[0], asks=BOOK[1]))]
        stop, _, lines, _ = self.run_receive(frames, (0.3, 100, 1 << 30))
        r = rp.Replay()
        for line in lines:
            r.feed(line)
        self.assertTrue(r.ack_ok)
        self.assertEqual(r.p['BTC-USD'].state, 'awaiting_heartbeat')


if __name__ == '__main__':
    unittest.main()
